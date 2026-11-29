"""5-Step Neuro-Symbolic Multi-Agent Consensus Orchestrator with SSE streaming."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any, AsyncGenerator, Optional

from app.config import settings
from app.llm_clients import (
    COUNCIL_AGENTS,
    AgentSpec,
    analyze_image_with_gemini,
    call_agent_json,
    generate_styled_look_image,
)
from app.pricing_tool import fetch_local_price_evidence
from app.schemas import (
    AgentReasoningAudit,
    ColorSwatch,
    ConsensusItem,
    ConsensusLookbook,
    OutfitItem,
    OutfitProposal,
    PeerReviewEntry,
    PriceEvidence,
    RubricScores,
    SimulationRequest,
    SimulationResponse,
    VisionProfile,
)
from app.symbolic import (
    CulturalRuleSet,
    resolve_cultural_ruleset,
    validate_proposal_symbolically,
)


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(str(val).replace(",", "").strip())
    except Exception:
        return default


def _parse_item(raw: Any, category: str, fallback_price: float) -> OutfitItem:
    # Models occasionally return a bare string (or null) instead of an object;
    # never let that raise AttributeError and abort the whole run.
    data: dict[str, Any] = raw if isinstance(raw, dict) else {}
    price = _safe_float(data.get("estimated_price"), 0.0)
    # `0` is the template placeholder, not a real price: fall back to the
    # budget-share estimate so a look can't come back cost-free.
    if price <= 0:
        price = fallback_price
    return OutfitItem(
        category=category,  # type: ignore[arg-type]
        name=str(data.get("name") or f"Curated {category.replace('_', ' ').title()}"),
        description=str(data.get("description") or "Tailored piece aligned with event aesthetics."),
        fabric_or_material=str(data.get("fabric_or_material") or "Artisanal silk / fine wool blend"),
        estimated_price=max(0.0, round(price, 2)),
        local_brand_or_store=str(data.get("local_brand_or_store") or "Local Atelier"),
        rationale=str(data.get("rationale") or ""),
    )


def _parse_swatches(raw_list: Any) -> list[ColorSwatch]:
    swatches: list[ColorSwatch] = []
    if isinstance(raw_list, list):
        for s in raw_list[:5]:
            if isinstance(s, dict):
                hex_val = str(s.get("hex") or "#D4AF37").strip()
                if not hex_val.startswith("#"):
                    hex_val = f"#{hex_val}"
                swatches.append(
                    ColorSwatch(
                        name=str(s.get("name") or "Champagne Gold"),
                        hex=hex_val[:7],
                        rgb=str(s.get("rgb") or "212, 175, 55"),
                    )
                )
    if not swatches:
        swatches = [
            ColorSwatch(name="Obsidian Velvet", hex="#18181B", rgb="24, 24, 27"),
            ColorSwatch(name="Champagne Gold", hex="#D4AF37", rgb="212, 175, 55"),
            ColorSwatch(name="Ivory Silk", hex="#F5F0E6", rgb="245, 240, 230"),
        ]
    return swatches


def _build_proposal_from_json(
    data: dict[str, Any],
    agent: AgentSpec,
    model_used: str,
    fallback_used: bool,
    req: SimulationRequest,
) -> OutfitProposal:
    main_g = _parse_item(data.get("main_garment"), "main_garment", req.budget * 0.60)
    bottoms = _parse_item(data.get("bottoms_footwear"), "bottoms_footwear", req.budget * 0.22)
    jewelry = _parse_item(data.get("jewelry_accessories"), "jewelry_accessories", req.budget * 0.13)
    total = round(main_g.estimated_price + bottoms.estimated_price + jewelry.estimated_price, 2)

    return OutfitProposal(
        agent_id=agent.agent_id,
        agent_name=agent.agent_name,
        model_used=model_used,
        fallback_used=fallback_used,
        title=str(data.get("title") or f"{agent.agent_name} Signature Ensemble"),
        main_garment=main_g,
        bottoms_footwear=bottoms,
        jewelry_accessories=jewelry,
        color_palette=_parse_swatches(data.get("color_palette")),
        total_estimated_cost=total,
        currency=req.currency.upper(),
        styling_notes=str(
            data.get("styling_notes")
            or "Balanced silhouette and palette tailored to the occasion."
        ),
    )


async def _step1_intake(req: SimulationRequest) -> VisionProfile:
    if req.image_base64:
        vision_data, ok = await analyze_image_with_gemini(
            req.image_base64, req.image_mime_type or "image/jpeg"
        )
        return VisionProfile(
            source="gemini_vision" if ok else "vision_fallback",
            skin_undertone=str(vision_data.get("skin_undertone", "neutral")),
            silhouette_build=str(vision_data.get("silhouette_build", "balanced proportions")),
            general_aesthetics=str(vision_data.get("general_aesthetics", "refined modern")),
            raw_summary=str(vision_data.get("raw_summary", "")),
        )

    prompt_text = req.prompt.strip() or f"Stylish guest attending {req.event_type}"
    return VisionProfile(
        source="text_inferred",
        skin_undertone="warm-neutral (inferred from regional palette)",
        silhouette_build="versatile tailored proportions",
        general_aesthetics=prompt_text,
        raw_summary=f"Text intake profile: {prompt_text}",
    )


async def _step2_generate_for_agent(
    agent: AgentSpec,
    req: SimulationRequest,
    vision: VisionProfile,
    ruleset: CulturalRuleSet,
) -> OutfitProposal:
    system_prompt = (
        f"You are {agent.agent_name} ({agent.role}), an elite fashion stylist on a 4-agent council. "
        "You must propose a culturally authentic, location-grounded outfit strictly in JSON."
    )
    user_prompt = f"""
Client Profile:
- Event: {req.event_type}
- Location: {req.location} (Cultural Region: {ruleset.region_name})
- Strict Local Currency: {req.currency.upper()}
- Maximum Total Budget: {req.budget:,.0f} {req.currency.upper()}
- User Prompt: {req.prompt or "Not provided; rely on visual intake"}
- Skin Undertone: {vision.skin_undertone}
- Silhouette & Build: {vision.silhouette_build}
- General Aesthetics: {vision.general_aesthetics}

Symbolic Cultural Guidelines:
- Recommended Local Garments: {', '.join(ruleset.allowed_garments)}
- Recommended Local Footwear: {', '.join(ruleset.allowed_footwear)}
- Popular Local Stores/Brands: {', '.join(ruleset.popular_local_brands)}

Return ONLY valid JSON with this exact schema (the numbers are illustrative samples —
replace every one of them with a realistic {req.currency.upper()} price, never 0):
{{
  "title": "Editorial name of the look",
  "main_garment": {{
    "name": "Specific garment name",
    "description": "Cut, embroidery, drape, and styling detail",
    "fabric_or_material": "Exact fabric",
    "estimated_price": 12500,
    "local_brand_or_store": "Real local store/brand in {req.location}",
    "rationale": "Why this piece fits"
  }},
  "bottoms_footwear": {{
    "name": "Bottoms & footwear pairing",
    "description": "Specific trouser/skirt + shoe style",
    "fabric_or_material": "Material",
    "estimated_price": 4500,
    "local_brand_or_store": "Real local store/brand in {req.location}",
    "rationale": "Why it pairs well"
  }},
  "jewelry_accessories": {{
    "name": "Jewelry, watch, clutch, or pocket square/stole",
    "description": "Metal tone & accessory details",
    "fabric_or_material": "Metal/material",
    "estimated_price": 3000,
    "local_brand_or_store": "Real local store/brand in {req.location}",
    "rationale": "Why it elevates the look"
  }},
  "color_palette": [
    {{"name": "Color Name", "hex": "#XXXXXX", "rgb": "R, G, B"}}
  ],
  "styling_notes": "2-sentence styling & fit guidance"
}}
Ensure the sum of the 3 estimated_price values is <= {req.budget:,.0f} {req.currency.upper()}.
"""
    data, model_used, fallback_used = await call_agent_json(agent, system_prompt, user_prompt)
    return _build_proposal_from_json(data, agent, model_used, fallback_used, req)


def _clamp_to_evidence(value: float, ev: PriceEvidence) -> float:
    """Keep a self-audited price inside the market range it claims to be based on."""
    low, high = ev.estimated_range_min, ev.estimated_range_max
    if high <= 0 or low > high:
        return value
    return round(min(max(value, low), high), 2)


def _first_store(ev: PriceEvidence, fallback: str) -> str:
    return ev.suggested_stores[0] if ev.suggested_stores else fallback


async def _step3_reason_and_price_audit(
    agent: AgentSpec,
    proposal: OutfitProposal,
    req: SimulationRequest,
    vision: VisionProfile,
    ruleset: CulturalRuleSet,
) -> AgentReasoningAudit:
    # 1. Deterministic Symbolic Validation (pre-adjustment, used in the prompt)
    sym_result = validate_proposal_symbolically(proposal, ruleset, req.currency, req.budget)

    # 2. Real-Time Local Pricing Tool calls in parallel
    ev_main, ev_shoes, ev_acc = await asyncio.gather(
        fetch_local_price_evidence(
            proposal.main_garment.name,
            "main_garment",
            req.location,
            req.currency,
            ruleset,
            req.budget * 0.60,
        ),
        fetch_local_price_evidence(
            proposal.bottoms_footwear.name,
            "bottoms_footwear",
            req.location,
            req.currency,
            ruleset,
            req.budget * 0.22,
        ),
        fetch_local_price_evidence(
            proposal.jewelry_accessories.name,
            "jewelry_accessories",
            req.location,
            req.currency,
            ruleset,
            req.budget * 0.13,
        ),
    )
    evidence_list: list[PriceEvidence] = [ev_main, ev_shoes, ev_acc]

    # 3. Tool-Grounded Self-Audit Reasoning Call
    sym_summary = "\n".join(f"- [{c.status.upper()}] {c.rule_name}: {c.detail}" for c in sym_result.checks)
    price_summary = "\n".join(
        f"- {ev.query} -> Range {ev.estimated_range_min:,.0f}-{ev.estimated_range_max:,.0f} {ev.currency} | Stores: {', '.join(ev.suggested_stores)} | Snippets: {' ; '.join(ev.snippets[:2])}"
        for ev in evidence_list
    )

    system_prompt = (
        f"You are {agent.agent_name} performing a Neuro-Symbolic Self-Audit. "
        "Refine your outfit prices and stores using ONLY the real-time market evidence provided, "
        "and fix any symbolic cultural or budget warnings."
    )
    user_prompt = f"""
Original Proposal:
{proposal.model_dump_json(indent=2)}

Symbolic Constraint Checks:
{sym_summary}

Real-Time Local Pricing & Store Evidence ({req.location}, {req.currency.upper()}):
{price_summary}

Client Undertone: {vision.skin_undertone} | Silhouette: {vision.silhouette_build}
Strict Budget Ceiling: {req.budget:,.0f} {req.currency.upper()}

Return ONLY valid JSON:
{{
  "self_audit_log": "Detailed 3-4 sentence explanation of why this works for the user's undertone, body silhouette, and how it strictly stays within verified local market rates.",
  "adjusted_main_price": {proposal.main_garment.estimated_price},
  "adjusted_main_store": "{proposal.main_garment.local_brand_or_store}",
  "adjusted_bottoms_price": {proposal.bottoms_footwear.estimated_price},
  "adjusted_bottoms_store": "{proposal.bottoms_footwear.local_brand_or_store}",
  "adjusted_accessories_price": {proposal.jewelry_accessories.estimated_price},
  "adjusted_accessories_store": "{proposal.jewelry_accessories.local_brand_or_store}"
}}
"""
    try:
        audit_json, _, _ = await call_agent_json(agent, system_prompt, user_prompt)
    except Exception:
        audit_json = {}

    adjusted = proposal.model_copy(deep=True)

    def _adjusted_price(key: str, original: float, ev: PriceEvidence) -> float:
        value = _safe_float(audit_json.get(key), 0.0)
        if value <= 0:
            value = original
        return max(0.0, _clamp_to_evidence(value, ev))

    adjusted.main_garment.estimated_price = _adjusted_price(
        "adjusted_main_price", proposal.main_garment.estimated_price, ev_main
    )
    adjusted.main_garment.local_brand_or_store = str(
        audit_json.get("adjusted_main_store")
        or _first_store(ev_main, proposal.main_garment.local_brand_or_store)
    )
    adjusted.bottoms_footwear.estimated_price = _adjusted_price(
        "adjusted_bottoms_price", proposal.bottoms_footwear.estimated_price, ev_shoes
    )
    adjusted.bottoms_footwear.local_brand_or_store = str(
        audit_json.get("adjusted_bottoms_store")
        or _first_store(ev_shoes, proposal.bottoms_footwear.local_brand_or_store)
    )
    adjusted.jewelry_accessories.estimated_price = _adjusted_price(
        "adjusted_accessories_price", proposal.jewelry_accessories.estimated_price, ev_acc
    )
    adjusted.jewelry_accessories.local_brand_or_store = str(
        audit_json.get("adjusted_accessories_store")
        or _first_store(ev_acc, proposal.jewelry_accessories.local_brand_or_store)
    )

    revised_total = round(
        adjusted.main_garment.estimated_price
        + adjusted.bottoms_footwear.estimated_price
        + adjusted.jewelry_accessories.estimated_price,
        2,
    )
    # Enforce hard budget cap if still slightly over
    if revised_total > req.budget and revised_total > 0:
        scale = (req.budget * 0.96) / revised_total
        adjusted.main_garment.estimated_price = round(adjusted.main_garment.estimated_price * scale, 2)
        adjusted.bottoms_footwear.estimated_price = round(
            adjusted.bottoms_footwear.estimated_price * scale, 2
        )
        adjusted.jewelry_accessories.estimated_price = round(
            adjusted.jewelry_accessories.estimated_price * scale, 2
        )
        revised_total = round(
            adjusted.main_garment.estimated_price
            + adjusted.bottoms_footwear.estimated_price
            + adjusted.jewelry_accessories.estimated_price,
            2,
        )

    adjusted.total_estimated_cost = revised_total

    # Re-validate the proposal we are actually shipping, so the checks rendered
    # next to the adjusted prices describe those prices.
    final_sym_result = validate_proposal_symbolically(
        adjusted, ruleset, req.currency, req.budget
    )

    self_audit_log = str(
        audit_json.get("self_audit_log")
        or (
            f"Verified against {ruleset.region_name} cultural norms and {req.location} market baselines. "
            f"Color palette harmonizes with {vision.skin_undertone} undertone while tailoring flatters "
            f"{vision.silhouette_build}. Total cost {revised_total:,.0f} {req.currency.upper()} stays within budget."
        )
    )

    return AgentReasoningAudit(
        agent_id=agent.agent_id,
        agent_name=agent.agent_name,
        symbolic_validation=final_sym_result,
        price_evidence=evidence_list,
        revised_total_cost=revised_total,
        self_audit_log=self_audit_log,
        adjusted_proposal=adjusted,
    )


def _as_str_list(value: Any, default: list[str], limit: int) -> list[str]:
    """Coerce model output into a list of strings (never a list of characters)."""
    if isinstance(value, str):
        items = [value.strip()] if value.strip() else []
    elif isinstance(value, list):
        items = [str(v).strip() for v in value if str(v).strip()]
    else:
        items = []
    return (items or default)[:limit]


async def _step4_single_peer_review(
    reviewer: AgentSpec,
    target_audit: AgentReasoningAudit,
    req: SimulationRequest,
    vision: VisionProfile,
    sem: asyncio.Semaphore,
) -> PeerReviewEntry:
    target = target_audit.adjusted_proposal
    system_prompt = (
        f"You are {reviewer.agent_name} ({reviewer.role}) conducting a rigorous peer review "
        f"of {target.agent_name}'s outfit proposal. Be constructive, specific, and objective."
    )
    user_prompt = f"""
Evaluate this outfit for a client in {req.location} attending {req.event_type} (Budget: {req.budget:,.0f} {req.currency.upper()}).
Client Undertone: {vision.skin_undertone} | Silhouette: {vision.silhouette_build}

Target Proposal ({target.agent_name} - "{target.title}"):
- Main Garment: {target.main_garment.name} ({target.main_garment.fabric_or_material}) @ {target.main_garment.estimated_price:,.0f} {req.currency} from {target.main_garment.local_brand_or_store}
- Bottoms & Footwear: {target.bottoms_footwear.name} @ {target.bottoms_footwear.estimated_price:,.0f} {req.currency} from {target.bottoms_footwear.local_brand_or_store}
- Jewelry & Accessories: {target.jewelry_accessories.name} @ {target.jewelry_accessories.estimated_price:,.0f} {req.currency} from {target.jewelry_accessories.local_brand_or_store}
- Total: {target.total_estimated_cost:,.0f} {req.currency}
- Self-Audit: {target_audit.self_audit_log}

Score 1 to 10 on:
1. cultural_authenticity (Cultural Authenticity & Event Appropriateness)
2. silhouette_undertone (Silhouette & Undertone Flattery)
3. price_feasibility (Local Market Price Feasibility & Availability)

Return ONLY valid JSON:
{{
  "cultural_authenticity": 8.5,
  "silhouette_undertone": 8.0,
  "price_feasibility": 9.0,
  "critique_quote": "1-2 sentence sharp editorial critique referencing specific garments/prices",
  "strengths": ["strength 1", "strength 2"],
  "improvements": ["improvement 1"]
}}
"""
    async with sem:
        try:
            data, _, _ = await call_agent_json(reviewer, system_prompt, user_prompt)
        except Exception:
            data = {}

    def _clamp_score(v: Any, default: float = 8.0) -> float:
        val = _safe_float(v, default)
        return round(min(10.0, max(1.0, val)), 1)

    scores = RubricScores(
        cultural_authenticity=_clamp_score(data.get("cultural_authenticity"), 8.2),
        silhouette_undertone=_clamp_score(data.get("silhouette_undertone"), 8.0),
        price_feasibility=_clamp_score(data.get("price_feasibility"), 8.4),
    )
    return PeerReviewEntry(
        reviewer_id=reviewer.agent_id,
        reviewer_name=reviewer.agent_name,
        target_id=target.agent_id,
        target_name=target.agent_name,
        scores=scores,
        overall_score=scores.average,
        critique_quote=str(
            data.get("critique_quote")
            or f"Strong cultural alignment for {req.event_type} with realistic {req.location} sourcing."
        ),
        strengths=_as_str_list(data.get("strengths"), ["Cohesive local styling"], 3),
        improvements=_as_str_list(data.get("improvements"), ["Fine-tune accessory contrast"], 2),
    )


async def _step5_master_consensus(
    audits: list[AgentReasoningAudit],
    reviews: list[PeerReviewEntry],
    req: SimulationRequest,
    vision: VisionProfile,
) -> ConsensusLookbook:
    # Aggregate peer scores per target agent
    score_map: dict[str, list[float]] = {a.agent_id: [] for a in audits}
    for r in reviews:
        score_map.setdefault(r.target_id, []).append(r.overall_score)

    rankings = []
    for audit in audits:
        vals = score_map.get(audit.agent_id) or [8.0]
        avg = round(sum(vals) / len(vals), 2)
        rankings.append(
            {
                "agent_id": audit.agent_id,
                "agent_name": audit.agent_name,
                "average_peer_score": avg,
                "total_cost": audit.revised_total_cost,
                "title": audit.adjusted_proposal.title,
            }
        )
    rankings.sort(key=lambda x: x["average_peer_score"], reverse=True)

    top_rank = rankings[0]
    runner_rank = rankings[1] if len(rankings) > 1 else rankings[0]
    top_agent_id = top_rank["agent_id"]
    runner_up_id = runner_rank["agent_id"]
    audit_by_id = {a.agent_id: a for a in audits}
    top_prop = audit_by_id[top_agent_id].adjusted_proposal
    runner_prop = audit_by_id[runner_up_id].adjusted_proposal

    # Build consensus items (highest-voted main garment + best complementary footwear/accessories)
    consensus_items = [
        ConsensusItem(
            category="main_garment",
            name=top_prop.main_garment.name,
            description=top_prop.main_garment.description,
            fabric_or_material=top_prop.main_garment.fabric_or_material,
            estimated_price=top_prop.main_garment.estimated_price,
            local_brand_or_store=top_prop.main_garment.local_brand_or_store,
            selected_from_agent=top_prop.agent_name,
            vote_confidence=f"{top_rank['average_peer_score']}/10 Council Top Pick",
        ),
        ConsensusItem(
            category="bottoms_footwear",
            name=top_prop.bottoms_footwear.name,
            description=top_prop.bottoms_footwear.description,
            fabric_or_material=top_prop.bottoms_footwear.fabric_or_material,
            estimated_price=top_prop.bottoms_footwear.estimated_price,
            local_brand_or_store=top_prop.bottoms_footwear.local_brand_or_store,
            selected_from_agent=top_prop.agent_name,
            vote_confidence=f"{top_rank['average_peer_score']}/10 Paired Fit",
        ),
        ConsensusItem(
            category="jewelry_accessories",
            name=runner_prop.jewelry_accessories.name,
            description=runner_prop.jewelry_accessories.description,
            fabric_or_material=runner_prop.jewelry_accessories.fabric_or_material,
            estimated_price=runner_prop.jewelry_accessories.estimated_price,
            local_brand_or_store=runner_prop.jewelry_accessories.local_brand_or_store,
            selected_from_agent=runner_prop.agent_name,
            vote_confidence=f"{runner_rank['average_peer_score']}/10 Cross-Pollinated Accent",
        ),
    ]

    total_cost = round(sum(item.estimated_price for item in consensus_items), 2)
    if total_cost > req.budget and total_cost > 0:
        scale = (req.budget * 0.96) / total_cost
        for item in consensus_items:
            item.estimated_price = round(item.estimated_price * scale, 2)
        total_cost = round(sum(item.estimated_price for item in consensus_items), 2)

    utilization = round((total_cost / req.budget) * 100, 1) if req.budget > 0 else 100.0
    brands = list(dict.fromkeys(item.local_brand_or_store for item in consensus_items))

    # Synthesize editorial narrative via Gemini/OpenAI
    synth_prompt = f"""
You are the Master Stylist Moderator synthesizing a multi-agent consensus for {req.event_type} in {req.location}.
Top-voted look: {top_prop.title} by {top_prop.agent_name} ({top_rank['average_peer_score']}/10).
Runner-up accent: {runner_prop.jewelry_accessories.name} by {runner_prop.agent_name}.
Client Undertone: {vision.skin_undertone} | Silhouette: {vision.silhouette_build}.
Total Cost: {total_cost:,.0f} {req.currency.upper()} vs Budget {req.budget:,.0f} {req.currency.upper()}.

Return ONLY valid JSON:
{{
  "look_title": "Refined editorial name for the Master Signature Look",
  "why_this_look_works": "3-sentence editorial explanation tailored to undertone, silhouette, and cultural setting.",
  "consensus_rationale": "2-3 sentence summary of how the agents scored and why this combination won the all-to-all peer review."
}}
"""
    color_names = ", ".join(c.name for c in top_prop.color_palette[:3])

    # Deliberately rough, obviously synthetic concept render: generic flat
    # illustration with visibly imperfect anatomy, so it never passes for a
    # photograph of a real person.
    visual_prompt = (
        "Deliberately rough, generic, obviously AI-generated fashion concept illustration. "
        f"Full-body figure with {vision.skin_undertone} skin tone and {vision.silhouette_build} proportions, "
        f"wearing {consensus_items[0].name} — {consensus_items[0].description}, "
        f"paired with {consensus_items[1].name} and {consensus_items[2].name}. "
        f"Colour palette: {color_names}. Occasion: {req.event_type} in {req.location}. "
        "Flat even lighting, plain untextured background, low detail, coarse shading, clumsy stiff pose, "
        "sloppy amateur composition, visibly synthetic and obviously machine-made. "
        "Simplified imperfect anatomy: warped and mismatched hands, blocky uneven feet, crooked nose, "
        "asymmetric ears, generic simplified face. "
        "Not photorealistic, not a photograph, no camera or film language, no realistic skin texture."
    )

    async def _safe_synth() -> dict[str, Any]:
        try:
            data, _, _ = await call_agent_json(
                COUNCIL_AGENTS[2],
                "You are the Master Consensus Synthesizer. Output concise editorial JSON.",
                synth_prompt,
            )
            return data
        except Exception:
            return {}

    synth_json, (look_image_b64, image_note) = await asyncio.gather(
        _safe_synth(),
        generate_styled_look_image(
            visual_prompt,
            user_image_base64=req.image_base64,
            mime_type=req.image_mime_type or "image/jpeg",
        ),
    )

    return ConsensusLookbook(
        look_title=str(synth_json.get("look_title") or f"Master Signature: {top_prop.title}"),
        consensus_score=top_rank["average_peer_score"],
        currency=req.currency.upper(),
        budget=req.budget,
        total_estimated_cost=total_cost,
        budget_utilization_pct=utilization,
        items=consensus_items,
        color_palette=top_prop.color_palette,
        local_brand_suggestions=brands,
        why_this_look_works=str(
            synth_json.get("why_this_look_works")
            or f"Curated to flatter a {vision.skin_undertone} undertone and {vision.silhouette_build}, "
            f"this ensemble honors {req.event_type} traditions in {req.location} while staying within {req.budget:,.0f} {req.currency.upper()}."
        ),
        consensus_rationale=str(
            synth_json.get("consensus_rationale")
            or f"Across {len(reviews)} all-to-all peer evaluations, {top_prop.agent_name} led with "
            f"{top_rank['average_peer_score']}/10 for cultural authenticity and local price realism, "
            f"elevated with {runner_prop.agent_name}'s accessory pairing."
        ),
        agent_rankings=rankings,
        generated_look_image=look_image_b64,
        image_generation_note=image_note,
    )


async def _generate_task(
    agent: AgentSpec,
    req: SimulationRequest,
    vision: VisionProfile,
    ruleset: CulturalRuleSet,
) -> tuple[AgentSpec, Optional[OutfitProposal], Optional[str]]:
    """Never raises: a single dead agent must not kill the council."""
    try:
        return agent, await _step2_generate_for_agent(agent, req, vision, ruleset), None
    except Exception as exc:
        return agent, None, f"{type(exc).__name__}: {exc}"[:300]


async def _audit_task(
    agent: AgentSpec,
    proposal: OutfitProposal,
    req: SimulationRequest,
    vision: VisionProfile,
    ruleset: CulturalRuleSet,
) -> tuple[AgentSpec, Optional[AgentReasoningAudit], Optional[str]]:
    """Never raises: a failed audit only drops that agent from the consensus."""
    try:
        return agent, await _step3_reason_and_price_audit(
            agent, proposal, req, vision, ruleset
        ), None
    except Exception as exc:
        return agent, None, f"{type(exc).__name__}: {exc}"[:300]


async def run_simulation_stream(
    req: SimulationRequest,
) -> AsyncGenerator[dict[str, Any], None]:
    """Execute the full 5-step pipeline, yielding real-time SSE event dicts."""
    run_id = str(uuid.uuid4())[:8]
    ruleset = resolve_cultural_ruleset(req.location, req.event_type, req.currency)

    yield {
        "event": "intake_started",
        "data": {"run_id": run_id, "cultural_region": ruleset.region_name},
    }

    # Step 1: Intake
    vision = await _step1_intake(req)
    yield {"event": "intake_completed", "data": vision.model_dump()}

    # Step 2: Parallel Initial Generation
    yield {
        "event": "generation_started",
        "data": {"agents": [a.agent_id for a in COUNCIL_AGENTS]},
    }

    proposals: dict[str, OutfitProposal] = {}
    gen_tasks = [
        asyncio.create_task(_generate_task(agent, req, vision, ruleset))
        for agent in COUNCIL_AGENTS
    ]
    try:
        for fut in asyncio.as_completed(gen_tasks):
            agent, prop, err = await fut
            if prop is None:
                yield {
                    "event": "agent_failed",
                    "data": {
                        "agent_id": agent.agent_id,
                        "agent_name": agent.agent_name,
                        "stage": "generation",
                        "message": err or "Unknown generation error",
                    },
                }
                continue
            proposals[agent.agent_id] = prop
            yield {"event": "agent_generated", "data": prop.model_dump()}
    finally:
        for task in gen_tasks:
            if not task.done():
                task.cancel()

    ordered_proposals = [proposals[a.agent_id] for a in COUNCIL_AGENTS if a.agent_id in proposals]
    if not ordered_proposals:
        raise RuntimeError(
            "All stylist agents failed to generate an outfit. "
            "Check the provider API keys, model availability, and rate limits."
        )

    # Step 3: Symbolic AI & Real-Time Local Pricing Reasoning Phase
    yield {"event": "symbolic_reasoning_started", "data": {"count": len(ordered_proposals)}}

    audits: dict[str, AgentReasoningAudit] = {}
    reason_tasks = [
        asyncio.create_task(_audit_task(agent, proposals[agent.agent_id], req, vision, ruleset))
        for agent in COUNCIL_AGENTS
        if agent.agent_id in proposals
    ]
    try:
        for fut in asyncio.as_completed(reason_tasks):
            agent, audit, err = await fut
            if audit is None:
                yield {
                    "event": "agent_failed",
                    "data": {
                        "agent_id": agent.agent_id,
                        "agent_name": agent.agent_name,
                        "stage": "audit",
                        "message": err or "Unknown audit error",
                    },
                }
                continue
            audits[agent.agent_id] = audit
            yield {"event": "agent_reasoned", "data": audit.model_dump()}
    finally:
        for task in reason_tasks:
            if not task.done():
                task.cancel()

    audited_agents = [a for a in COUNCIL_AGENTS if a.agent_id in audits]
    ordered_audits = [audits[a.agent_id] for a in audited_agents]
    if not ordered_audits:
        raise RuntimeError(
            "Every stylist proposal failed the symbolic/price audit stage. "
            "Check the pricing search availability and provider quotas."
        )

    # Step 4: Full-Mesh All-to-All Peer Review (n x (n-1) critiques)
    total_reviews = len(audited_agents) * (len(audited_agents) - 1)
    yield {"event": "peer_review_started", "data": {"total_reviews": total_reviews}}

    sem = asyncio.Semaphore(max(1, settings.PEER_REVIEW_CONCURRENCY))
    review_tasks = []
    for reviewer in audited_agents:
        for target_audit in ordered_audits:
            if reviewer.agent_id != target_audit.agent_id:
                review_tasks.append(
                    asyncio.create_task(
                        _step4_single_peer_review(reviewer, target_audit, req, vision, sem)
                    )
                )

    reviews: list[PeerReviewEntry] = []
    try:
        for fut in asyncio.as_completed(review_tasks):
            entry = await fut
            reviews.append(entry)
            yield {"event": "peer_review_entry", "data": entry.model_dump()}
    finally:
        for task in review_tasks:
            if not task.done():
                task.cancel()

    # Step 5: Master Consensus Synthesis
    yield {"event": "consensus_started", "data": {}}
    consensus = await _step5_master_consensus(ordered_audits, reviews, req, vision)
    yield {"event": "consensus_completed", "data": consensus.model_dump()}

    final_resp = SimulationResponse(
        run_id=run_id,
        vision_profile=vision,
        initial_proposals=ordered_proposals,
        reasoning_audits=ordered_audits,
        peer_reviews=reviews,
        consensus_lookbook=consensus,
    )
    final_data = final_resp.model_dump()
    # The preview image was already delivered with `consensus_completed`; don't
    # ship the same multi-hundred-KB data URL over the wire twice.
    final_data["consensus_lookbook"]["generated_look_image"] = None
    yield {"event": "simulation_done", "data": final_data}
