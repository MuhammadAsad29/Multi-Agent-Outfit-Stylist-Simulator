"""Pydantic schemas for the Multi-Agent Outfit Stylist Simulator."""

from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field

from app.config import settings

MAX_BUDGET = 100_000_000.0
# Single source of truth: settings.py, so the env var actually applies.
MAX_IMAGE_BASE64_CHARS = settings.MAX_IMAGE_BASE64_CHARS


class SimulationRequest(BaseModel):
    prompt: str = Field(
        default="",
        max_length=4000,
        description="User style prompt or occasion description (required if no image).",
    )
    event_type: str = Field(
        ..., min_length=1, max_length=200, description="Event type, e.g., Baraat, Gala, Black Tie."
    )
    location: str = Field(
        ..., min_length=1, max_length=200, description="User city/country, e.g., Karachi, Pakistan."
    )
    currency: str = Field(
        ..., min_length=3, max_length=3, description="Local currency code, e.g., PKR, USD, AED, GBP."
    )
    budget: float = Field(
        ..., gt=0, le=MAX_BUDGET, description="Total budget in local currency."
    )
    image_base64: Optional[str] = Field(
        default=None,
        max_length=MAX_IMAGE_BASE64_CHARS,
        description="Optional base64-encoded image (with or without data URL prefix).",
    )
    image_mime_type: Optional[str] = Field(default="image/jpeg", max_length=64)


class VisionProfile(BaseModel):
    source: Literal["gemini_vision", "text_inferred", "vision_fallback"] = "text_inferred"
    skin_undertone: str = Field(..., description="warm, cool, neutral, or olive")
    silhouette_build: str = Field(..., description="Inferred height/silhouette & proportions")
    general_aesthetics: str = Field(..., description="Overall style vibe and features")
    raw_summary: str = ""


class ColorSwatch(BaseModel):
    name: str
    hex: str
    rgb: str


class OutfitItem(BaseModel):
    category: Literal["main_garment", "bottoms_footwear", "jewelry_accessories"]
    name: str
    description: str
    fabric_or_material: str
    estimated_price: float
    local_brand_or_store: str
    rationale: str = ""


class OutfitProposal(BaseModel):
    agent_id: str
    agent_name: str
    model_used: str
    fallback_used: bool = False
    title: str
    main_garment: OutfitItem
    bottoms_footwear: OutfitItem
    jewelry_accessories: OutfitItem
    color_palette: list[ColorSwatch]
    total_estimated_cost: float
    currency: str
    styling_notes: str


class SymbolicConstraintCheck(BaseModel):
    rule_name: str
    status: Literal["pass", "warning", "adjusted"]
    detail: str


class SymbolicValidationResult(BaseModel):
    cultural_region: str
    enforced_currency: str
    allowed_archetypes: list[str]
    budget_compliant: bool
    checks: list[SymbolicConstraintCheck]


class PriceEvidence(BaseModel):
    query: str
    source_type: Literal["live_web_search", "market_baseline"]
    snippets: list[str]
    suggested_stores: list[str]
    estimated_range_min: float
    estimated_range_max: float
    currency: str


class AgentReasoningAudit(BaseModel):
    agent_id: str
    agent_name: str
    symbolic_validation: SymbolicValidationResult
    price_evidence: list[PriceEvidence]
    revised_total_cost: float
    self_audit_log: str
    adjusted_proposal: OutfitProposal


class RubricScores(BaseModel):
    cultural_authenticity: float = Field(..., ge=1, le=10)
    silhouette_undertone: float = Field(..., ge=1, le=10)
    price_feasibility: float = Field(..., ge=1, le=10)

    @property
    def average(self) -> float:
        return round(
            (self.cultural_authenticity + self.silhouette_undertone + self.price_feasibility) / 3.0,
            2,
        )


class PeerReviewEntry(BaseModel):
    reviewer_id: str
    reviewer_name: str
    target_id: str
    target_name: str
    scores: RubricScores
    overall_score: float
    critique_quote: str
    strengths: list[str]
    improvements: list[str]


class ConsensusItem(BaseModel):
    category: Literal["main_garment", "bottoms_footwear", "jewelry_accessories"]
    name: str
    description: str
    fabric_or_material: str
    estimated_price: float
    local_brand_or_store: str
    selected_from_agent: str
    vote_confidence: str


class ConsensusLookbook(BaseModel):
    look_title: str
    consensus_score: float
    currency: str
    budget: float
    total_estimated_cost: float
    budget_utilization_pct: float
    items: list[ConsensusItem]
    color_palette: list[ColorSwatch]
    local_brand_suggestions: list[str]
    why_this_look_works: str
    consensus_rationale: str
    agent_rankings: list[dict]
    generated_look_image: Optional[str] = None
    image_generation_note: Optional[str] = None


class SimulationResponse(BaseModel):
    run_id: str
    vision_profile: VisionProfile
    initial_proposals: list[OutfitProposal]
    reasoning_audits: list[AgentReasoningAudit]
    peer_reviews: list[PeerReviewEntry]
    consensus_lookbook: ConsensusLookbook
