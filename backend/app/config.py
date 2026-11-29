"""Application configuration loaded securely from the root .env file."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Resolve root directory (parent of backend/)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = ROOT_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=False)


def _csv_env(name: str, default: list[str]) -> list[str]:
    """Read a comma-separated env var into a list, falling back to `default`."""
    raw = os.getenv(name, "")
    values = [item.strip() for item in raw.split(",") if item.strip()]
    return values or default


class Settings:
    """Centralized settings for API keys, endpoints, and model identifiers."""

    OPENROUTER_API_KEY: str = os.getenv("OpenRouter_API_Key", "").strip()
    TOKENHARBOR_API_KEY: str = os.getenv("TokenHabor_API_Key", "").strip()
    GEMINI_API_KEY: str = os.getenv("Gemini_API_Key", "").strip()
    OPENAI_API_KEY: str = os.getenv("OpenAI_API_key", "").strip()
    GROQ_API_KEY: str = (
        os.getenv("Groq_API_key", "").strip() or os.getenv("GROQ_API_KEY", "").strip()
    )

    OPENROUTER_BASE_URL: str = os.getenv(
        "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    ).rstrip("/")
    TOKENHARBOR_BASE_URL: str = os.getenv(
        "TOKENHARBOR_BASE_URL", "https://tokenharbor.ai/v1"
    ).rstrip("/")
    GROQ_BASE_URL: str = os.getenv(
        "GROQ_BASE_URL", "https://api.groq.com/openai/v1"
    ).rstrip("/")

    # --- Designated Council Models (verified against each provider's /models) ---
    # Agent 1: OpenRouter  -> inclusionai/ling-3.2-flash (vendor-prefixed slug)
    AGENT_1_MODEL: str = os.getenv(
        "OPENROUTER_AGENT_1_MODEL", "inclusionai/ling-3.2-flash"
    )
    # Agent 2: TokenHarbor -> deepseek-v4.1-flash:free (bare slug, no vendor prefix)
    AGENT_2_MODEL: str = os.getenv(
        "TOKENHARBOR_AGENT_2_MODEL", "deepseek-v4.1-flash:free"
    )
    # Agent 3: Gemini SDK  -> gemini-3.8-flash (bare slug)
    AGENT_3_MODEL: str = os.getenv("GEMINI_AGENT_3_MODEL", "gemini-3.8-flash")
    # Agent 4: Groq        -> openai/gpt-oss-120b (vendor-prefixed slug)
    AGENT_4_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

    # Image preview model (Gemini image generation, bare slug)
    IMAGE_MODEL: str = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")

    # Request timeouts & retry settings
    LLM_TIMEOUT_SECONDS: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "18"))
    LLM_MAX_RETRIES: int = int(os.getenv("LLM_MAX_RETRIES", "1"))
    SEARCH_TIMEOUT_SECONDS: float = float(os.getenv("SEARCH_TIMEOUT_SECONDS", "8"))
    IMAGE_TIMEOUT_SECONDS: float = float(os.getenv("IMAGE_TIMEOUT_SECONDS", "30"))

    # Image preview budget: deliberately small/rough, and cheap to ship over SSE
    IMAGE_WIDTH: int = int(os.getenv("IMAGE_WIDTH", "512"))
    IMAGE_HEIGHT: int = int(os.getenv("IMAGE_HEIGHT", "640"))
    IMAGE_MAX_DIMENSION: int = int(os.getenv("IMAGE_MAX_DIMENSION", "640"))
    IMAGE_JPEG_QUALITY: int = int(os.getenv("IMAGE_JPEG_QUALITY", "72"))

    # Max simultaneous peer-review calls (4 agents x 3 targets = 12 total)
    PEER_REVIEW_CONCURRENCY: int = int(os.getenv("PEER_REVIEW_CONCURRENCY", "4"))

    # Hard request guardrails.
    # Vercel Functions reject request bodies above 4.5 MB, so the default stays
    # under that to fail fast with a clear 422 instead of a platform-level 413.
    # The frontend downscales uploads to 1024px JPEG, which lands around 200 KB.
    MAX_IMAGE_BASE64_CHARS: int = int(
        os.getenv("MAX_IMAGE_BASE64_CHARS", "4000000")
    )

    # CORS: local dev defaults, overridable by a comma-separated env var.
    # Vercel preview deployments get a random *.vercel.app hostname, so those
    # are matched by regex rather than enumerated one by one.
    CORS_ORIGINS: list[str] = _csv_env(
        "CORS_ORIGINS",
        [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
        ],
    )
    CORS_ORIGIN_REGEX: str = os.getenv(
        "CORS_ORIGIN_REGEX", r"https://[a-zA-Z0-9-]+\.vercel\.app"
    ).strip()


settings = Settings()
