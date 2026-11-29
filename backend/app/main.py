"""FastAPI entry point for the Multi-Agent Outfit Stylist Simulator."""

from __future__ import annotations

import json
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import settings
from app.llm_clients import COUNCIL_AGENTS
from app.orchestrator import run_simulation_stream
from app.schemas import SimulationRequest, SimulationResponse

app = FastAPI(
    title="Multi-Agent Outfit Stylist Simulator API",
    version="1.0.0",
    description="Neuro-Symbolic, Multi-Agent Consensus Architecture for culturally grounded styling.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    # Covers Vercel preview/production hosts without listing every random
    # deployment URL. Set CORS_ORIGIN_REGEX="" to disable.
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check() -> dict:
    return {
        "status": "ok",
        "providers_configured": {
            "openrouter": bool(settings.OPENROUTER_API_KEY),
            "tokenharbor": bool(settings.TOKENHARBOR_API_KEY),
            "gemini": bool(settings.GEMINI_API_KEY),
            "groq": bool(settings.GROQ_API_KEY),
            "openai": bool(settings.OPENAI_API_KEY),
        },
        "council_agents": [
            {
                "agent_id": a.agent_id,
                "agent_name": a.agent_name,
                "role": a.role,
                "primary_provider": a.primary_provider,
                "primary_model": a.primary_model,
            }
            for a in COUNCIL_AGENTS
        ],
    }


@app.get("/api/presets")
async def get_presets() -> dict:
    return {
        "locations": [
            {"label": "Karachi, Pakistan", "currency": "PKR", "default_budget": 85000, "max_budget": 500000},
            {"label": "Lahore, Pakistan", "currency": "PKR", "default_budget": 95000, "max_budget": 500000},
            {"label": "London, UK", "currency": "GBP", "default_budget": 950, "max_budget": 5000},
            {"label": "Dubai, UAE", "currency": "AED", "default_budget": 3800, "max_budget": 25000},
            {"label": "New York, USA", "currency": "USD", "default_budget": 1200, "max_budget": 8000},
            {"label": "Mumbai, India", "currency": "INR", "default_budget": 45000, "max_budget": 300000},
            {"label": "Riyadh, Saudi Arabia", "currency": "SAR", "default_budget": 3500, "max_budget": 20000},
        ],
        "events": [
            "Mehndi (Festive Pre-Wedding)",
            "Baraat (Grand Wedding Ceremony)",
            "Walima (Formal Reception)",
            "Black Tie Gala",
            "Cocktail Reception",
            "Eid / Cultural Celebration",
            "Executive Keynote / Luxury Dinner",
        ],
        "currencies": ["PKR", "USD", "AED", "GBP", "INR", "SAR", "EUR"],
    }


@app.post("/api/simulate/stream")
async def simulate_stream(req: SimulationRequest) -> StreamingResponse:
    if not req.image_base64 and not req.prompt.strip():
        raise HTTPException(
            status_code=422,
            detail="Either an uploaded image or a text style prompt is required.",
        )

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            async for ev in run_simulation_stream(req):
                payload = json.dumps(ev["data"])
                yield f"event: {ev['event']}\ndata: {payload}\n\n"
        except Exception as exc:
            # Truncate: provider error bodies can echo request/account details.
            err_payload = json.dumps({"message": str(exc)[:400]})
            yield f"event: error\ndata: {err_payload}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/simulate", response_model=SimulationResponse)
async def simulate_once(req: SimulationRequest) -> SimulationResponse:
    if not req.image_base64 and not req.prompt.strip():
        raise HTTPException(
            status_code=422,
            detail="Either an uploaded image or a text style prompt is required.",
        )

    final_data = None
    async for ev in run_simulation_stream(req):
        if ev["event"] == "simulation_done":
            final_data = ev["data"]

    if final_data is None:
        raise HTTPException(status_code=500, detail="Simulation did not produce a final result.")
    return SimulationResponse(**final_data)
