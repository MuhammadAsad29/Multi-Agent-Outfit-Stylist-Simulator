"""Robust async multi-provider LLM client with retries, timeouts, and fallbacks."""

from __future__ import annotations

import asyncio
import base64
import json
import random
import re
import urllib.parse
from dataclasses import dataclass
from io import BytesIO
from typing import Any, Optional

import httpx
from google import genai
from google.genai import types as genai_types
from openai import AsyncOpenAI

from app.blocking import run_blocking
from app.config import settings


@dataclass(frozen=True)
class AgentSpec:
    agent_id: str
    agent_name: str
    role: str
    primary_provider: str  # "openrouter" | "tokenharbor" | "gemini" | "groq" | "openai"
    primary_model: str
    fallback_models: tuple[tuple[str, str], ...]  # ((provider, model), ...)


# Every (provider, model) pair below was checked against the provider's own
# /models endpoint. OpenRouter and Groq expect vendor-prefixed slugs
# ("inclusionai/ling-3.2-flash"), TokenHarbor and Gemini expect bare slugs
# ("deepseek-v4.1-flash:free", "gemini-3.8-flash").
COUNCIL_AGENTS: list[AgentSpec] = [
    AgentSpec(
        agent_id="agent_1",
        agent_name="InclusionAI Stylist",
        role="Cultural Couture & Inclusive Fit Specialist",
        primary_provider="openrouter",
        primary_model=settings.AGENT_1_MODEL,  # inclusionai/ling-3.2-flash
        fallback_models=(
            ("openrouter", "inclusionai/ling-3.1-flash"),
            ("tokenharbor", "ling-3.1-flash"),
            ("groq", "openai/gpt-oss-120b"),
            ("openrouter", "openrouter/free"),
        ),
    ),
    AgentSpec(
        agent_id="agent_2",
        agent_name="DeepSeek Reasoner",
        role="Analytical Proportion & Market Optimizer",
        primary_provider="tokenharbor",
        primary_model=settings.AGENT_2_MODEL,  # deepseek-v4.1-flash:free
        fallback_models=(
            ("tokenharbor", "deepseek-v4-flash:free"),
            ("tokenharbor", "mimo-v2.6-flash:free"),
            ("openrouter", "deepseek/deepseek-v4.1-flash"),
            ("groq", "openai/gpt-oss-120b"),
        ),
    ),
    AgentSpec(
        agent_id="agent_3",
        agent_name="Gemini Multimodal Stylist",
        role="Color Theory & Editorial Silhouette Director",
        primary_provider="gemini",
        primary_model=settings.AGENT_3_MODEL,  # gemini-3.8-flash
        fallback_models=(
            ("gemini", "gemini-3.7-flash"),
            ("gemini", "gemini-3.5-flash"),
            ("openrouter", "google/gemini-3.8-flash"),
            ("groq", "openai/gpt-oss-120b"),
        ),
    ),
    AgentSpec(
        agent_id="agent_4",
        agent_name="Groq Pragmatist",
        role="Real-World Tailoring & Budget Strategist",
        primary_provider="groq",
        primary_model=settings.AGENT_4_MODEL,  # openai/gpt-oss-120b
        fallback_models=(
            ("groq", "openai/gpt-oss-20b"),
            ("groq", "qwen/qwen3.8-27b"),
            ("openrouter", "openrouter/free"),
        ),
    ),
]

VISION_FALLBACK: dict[str, Any] = {
    "skin_undertone": "neutral",
    "silhouette_build": "balanced tailored proportions",
    "general_aesthetics": "refined contemporary formal",
    "raw_summary": (
        "Vision intake unavailable; balanced proportions suitable for structured tailoring."
    ),
}


def extract_json_from_text(raw: str) -> dict[str, Any]:
    """Extract a JSON object from LLM output, handling markdown code fences."""
    text = raw.strip()
    # Remove  thinking...</think> reasoning blocks if present
    text = re.sub(r" thinking.*?</think>", "", text, flags=re.DOTALL).strip()

    # Try direct parse
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    # Try fenced block
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fenced:
        try:
            parsed = json.loads(fenced.group(1))
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    # Try outermost braces
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    raise ValueError(f"Could not parse valid JSON object from model output: {text[:240]}")


async def _call_openai_compatible(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    extra_headers: Optional[dict[str, str]] = None,
) -> str:
    if not api_key:
        raise RuntimeError("Missing API key for OpenAI-compatible provider")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if extra_headers:
        headers.update(extra_headers)

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.65,
        "max_tokens": 1800,
    }

    async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
        resp = await client.post(f"{base_url}/chat/completions", headers=headers, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        if not content or not content.strip():
            raise RuntimeError(f"Empty response content from {model}")
        return content


async def _call_openai_sdk(model: str, system_prompt: str, user_prompt: str) -> str:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("Missing OpenAI_API_key")

    client = AsyncOpenAI(
        api_key=settings.OPENAI_API_KEY,
        timeout=settings.LLM_TIMEOUT_SECONDS,
    )
    resp = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.65,
        max_tokens=1800,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content
    if not content:
        raise RuntimeError("Empty response from OpenAI")
    return content


async def _call_gemini_sdk(model: str, system_prompt: str, user_prompt: str) -> str:
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Missing Gemini_API_Key")

    def _sync_call() -> str:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=model,
            contents=user_prompt,
            config=genai_types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.65,
                response_mime_type="application/json",
            ),
        )
        text = response.text or ""
        if not text.strip():
            raise RuntimeError("Empty content from Gemini model")
        return text

    return await run_blocking(_sync_call, timeout=settings.LLM_TIMEOUT_SECONDS)


async def _dispatch_single_call(
    provider: str, model: str, system_prompt: str, user_prompt: str
) -> str:
    if provider == "openrouter":
        return await _call_openai_compatible(
            base_url=settings.OPENROUTER_BASE_URL,
            api_key=settings.OPENROUTER_API_KEY,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            extra_headers={
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "Multi-Agent Outfit Stylist Simulator",
            },
        )
    if provider == "tokenharbor":
        return await _call_openai_compatible(
            base_url=settings.TOKENHARBOR_BASE_URL,
            api_key=settings.TOKENHARBOR_API_KEY,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
    if provider == "gemini":
        return await _call_gemini_sdk(model, system_prompt, user_prompt)
    if provider == "groq":
        return await _call_openai_compatible(
            base_url=settings.GROQ_BASE_URL,
            api_key=settings.GROQ_API_KEY,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
    if provider == "openai":
        return await _call_openai_sdk(model, system_prompt, user_prompt)
    raise ValueError(f"Unknown provider: {provider}")


async def call_agent_json(
    agent: AgentSpec,
    system_prompt: str,
    user_prompt: str,
) -> tuple[dict[str, Any], str, bool]:
    """
    Call an agent with retries, rate-limit backoff, and provider/model fallbacks.
    Returns: (parsed_json, model_used_label, fallback_used)
    """
    candidates: list[tuple[str, str]] = []
    for candidate in [(agent.primary_provider, agent.primary_model), *agent.fallback_models]:
        # Skip duplicates so a repeated slug doesn't burn a full timeout
        if candidate not in candidates:
            candidates.append(candidate)
    last_err: Optional[Exception] = None

    for idx, (provider, model) in enumerate(candidates):
        is_fallback = idx > 0
        for attempt in range(settings.LLM_MAX_RETRIES):
            try:
                raw = await _dispatch_single_call(provider, model, system_prompt, user_prompt)
                # Strip thinking/reasoning tags before JSON parse
                raw = re.sub(r" thinking.*?</think>", "", raw, flags=re.DOTALL).strip()
                if not raw:
                    raise RuntimeError("Empty response content after stripping thinking tags")
                parsed = extract_json_from_text(raw)
                label = f"{provider}:{model}"
                return parsed, label, is_fallback
            except Exception as exc:
                last_err = exc
                err_str = str(exc).lower()
                # Empty content, rate-limit, or transient 5xx -> retry/next candidate
                if any(token in err_str for token in (
                    "429", "502", "503", "504", "timeout",
                    "empty response", "empty content", "empty output",
                    "model output must", "output text", "tool calls",
                )):
                    await asyncio.sleep(0.6 * (attempt + 1) + random.uniform(0.1, 0.4))
                else:
                    # Hard errors (404 wrong model, bad key, parse fail) -> next candidate
                    break

    raise RuntimeError(f"All candidates failed for {agent.agent_name}: {last_err}")


async def analyze_image_with_gemini(
    image_base64: str, mime_type: str = "image/jpeg"
) -> tuple[dict[str, Any], bool]:
    """Extract undertone/silhouette/aesthetics from a photo.

    Returns (profile, ok). `ok` is False whenever the canned fallback profile is
    returned, so callers can label the result honestly instead of claiming a
    successful Gemini Vision pass.
    """
    if not settings.GEMINI_API_KEY:
        return dict(VISION_FALLBACK), False

    try:
        # Strip data URL prefix if present
        clean_b64 = image_base64.split(",", 1)[-1].strip()
        img_bytes = base64.b64decode(clean_b64)
    except Exception:
        return dict(VISION_FALLBACK), False

    if not img_bytes:
        return dict(VISION_FALLBACK), False

    prompt = (
        "You are an expert luxury fashion stylist performing an intake assessment from a client photo. "
        "Analyze the image and return ONLY a JSON object with these exact keys:\n"
        '{"skin_undertone": "warm | cool | neutral | olive", '
        '"silhouette_build": "concise description of height impression, shoulder/frame, and proportions", '
        '"general_aesthetics": "concise description of hair/grooming/vibe and flattering style direction", '
        '"raw_summary": "2-sentence editorial summary of what flatters this client most"}'
    )

    def _sync_vision(model_name: str) -> str:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=model_name,
            contents=[
                genai_types.Part.from_bytes(data=img_bytes, mime_type=mime_type or "image/jpeg"),
                prompt,
            ],
            config=genai_types.GenerateContentConfig(
                temperature=0.3,
                response_mime_type="application/json",
            ),
        )
        return response.text or ""

    try:
        raw = await run_blocking(
            _sync_vision, settings.AGENT_3_MODEL, timeout=settings.LLM_TIMEOUT_SECONDS
        )
        return extract_json_from_text(raw), True
    except Exception:
        return dict(VISION_FALLBACK), False


def _optimize_image_bytes(raw: bytes, source_mime: str) -> tuple[bytes, str]:
    """Downscale + re-encode a generated preview to keep the SSE payload small.

    Pillow is optional: if it isn't installed the original bytes are returned.
    """
    if not raw:
        return raw, source_mime
    try:
        from PIL import Image  # imported lazily; optional dependency
    except Exception:
        return raw, source_mime
    try:
        with Image.open(BytesIO(raw)) as img:
            converted = img.convert("RGB")
            converted.thumbnail(
                (settings.IMAGE_MAX_DIMENSION, settings.IMAGE_MAX_DIMENSION)
            )
            buffer = BytesIO()
            converted.save(
                buffer,
                format="JPEG",
                quality=settings.IMAGE_JPEG_QUALITY,
                optimize=True,
            )
            return buffer.getvalue(), "image/jpeg"
    except Exception:
        return raw, source_mime


async def generate_styled_look_image(
    visual_prompt: str,
    user_image_base64: Optional[str] = None,
    mime_type: str = "image/jpeg",
) -> tuple[Optional[str], str]:
    """
    Generate a deliberately rough, obviously synthetic concept render of the
    consensus outfit. Tries Gemini Image (with the uploaded photo as a loose
    reference), then falls back to Pollinations.ai.
    """
    # 1. Gemini Image Generation
    if settings.GEMINI_API_KEY:

        def _sync_gemini_image() -> Optional[str]:
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            contents: list[Any] = [visual_prompt]
            if user_image_base64:
                try:
                    clean_b64 = user_image_base64.split(",", 1)[-1].strip()
                    img_bytes = base64.b64decode(clean_b64)
                    contents = [
                        genai_types.Part.from_bytes(
                            data=img_bytes, mime_type=mime_type or "image/jpeg"
                        ),
                        (
                            "Redraw this person as a rough, generic, obviously AI-generated "
                            "fashion sketch wearing the described outfit. Keep only their broad "
                            f"silhouette and colouring, then simplify everything: {visual_prompt}"
                        ),
                    ]
                except Exception:
                    contents = [visual_prompt]
            resp = client.models.generate_content(
                model=settings.IMAGE_MODEL,
                contents=contents,
                config=genai_types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            candidates = getattr(resp, "candidates", None) or []
            if not candidates:
                return None
            parts = getattr(candidates[0].content, "parts", None) or []
            for part in parts:
                inline = getattr(part, "inline_data", None)
                data = getattr(inline, "data", None) if inline else None
                if data:
                    optimized, out_mime = _optimize_image_bytes(
                        data, inline.mime_type or "image/png"
                    )
                    encoded = base64.b64encode(optimized).decode("ascii")
                    return f"data:{out_mime};base64,{encoded}"
            return None

        try:
            data_url = await run_blocking(
                _sync_gemini_image, timeout=settings.IMAGE_TIMEOUT_SECONDS
            )
            if data_url:
                return data_url, f"Rough concept render · {settings.IMAGE_MODEL}"
        except Exception:
            pass

    # 2. Free fallback: Pollinations.ai (no API key required)
    try:
        encoded = urllib.parse.quote(visual_prompt[:900])
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width={settings.IMAGE_WIDTH}&height={settings.IMAGE_HEIGHT}"
            f"&model=flux&nologo=true"
        )
        async with httpx.AsyncClient(
            timeout=settings.IMAGE_TIMEOUT_SECONDS, follow_redirects=True
        ) as client:
            resp = await client.get(url)
            if resp.status_code == 200 and resp.content:
                source_mime = resp.headers.get("content-type", "image/jpeg").split(";")[0]
                optimized, out_mime = _optimize_image_bytes(resp.content, source_mime)
                encoded = base64.b64encode(optimized).decode("ascii")
                return f"data:{out_mime};base64,{encoded}", "Rough concept render · Pollinations (flux)"
    except Exception:
        pass

    return None, "Image preview unavailable"
