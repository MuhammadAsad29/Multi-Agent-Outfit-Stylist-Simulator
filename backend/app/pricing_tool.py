"""Real-Time Local Market Pricing & Store Grounding Tool."""

from __future__ import annotations

import asyncio
import re
from typing import Iterable

from app.blocking import run_blocking
from app.config import settings
from app.schemas import PriceEvidence
from app.symbolic import CulturalRuleSet


def _extract_prices_from_text(texts: Iterable[str]) -> list[float]:
    """Extract plausible numeric price figures from search snippets."""
    prices: list[float] = []
    # Match numbers like 15,000 or 2500 or 450.00
    pattern = re.compile(r"(?<!\d)(\d{1,3}(?:,\d{3})+|\d{3,7})(?:\.\d{1,2})?(?!\d)")
    for text in texts:
        for match in pattern.findall(text):
            val = float(match.replace(",", ""))
            # Filter out obvious years like 2024, 2025, 2026
            if 1990 <= val <= 2030:
                continue
            if val >= 20:
                prices.append(val)
    return prices


def _sync_ddg_search(query: str, max_results: int = 4) -> list[dict]:
    """Execute synchronous DuckDuckGo text search safely."""
    try:
        from ddgs import DDGS  # type: ignore

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except Exception:
        return []


async def fetch_local_price_evidence(
    item_name: str,
    category: str,
    location: str,
    currency: str,
    ruleset: CulturalRuleSet,
    budget_share: float,
) -> PriceEvidence:
    """Query real-time web search for local market prices and stores."""
    clean_item = re.sub(r"[^a-zA-Z0-9\s\-]", "", item_name).strip()[:60]
    query = f"{clean_item} price in {location} {currency} store"

    try:
        results = await run_blocking(
            _sync_ddg_search,
            query,
            4,
            timeout=settings.SEARCH_TIMEOUT_SECONDS,
        )
    except (asyncio.TimeoutError, TimeoutError):
        results = []

    snippets: list[str] = []
    for r in results:
        title = r.get("title", "")
        body = r.get("body", "")
        if title or body:
            snippets.append(f"{title}: {body}"[:220])

    # Detect local stores mentioned in snippets or fallback to ruleset brands
    combined_snippets = " ".join(snippets).lower()
    detected_stores = [
        brand
        for brand in ruleset.popular_local_brands
        if brand.split("(")[0].strip().lower() in combined_snippets
    ]
    if not detected_stores:
        detected_stores = ruleset.popular_local_brands[:3]

    extracted = _extract_prices_from_text(snippets)
    # Keep extracted prices within a reasonable order of magnitude around budget_share
    plausible = [p for p in extracted if 0.1 * budget_share <= p <= 4.0 * budget_share]

    if snippets and plausible:
        return PriceEvidence(
            query=query,
            source_type="live_web_search",
            snippets=snippets[:3],
            suggested_stores=detected_stores[:4],
            estimated_range_min=round(min(plausible), 2),
            estimated_range_max=round(max(plausible), 2),
            currency=currency.upper(),
        )

    # Market baseline fallback if search returned no usable price numbers.
    # The ranges below are derived from the budget share, NOT from the snippets,
    # so they are labelled "market_baseline" even when snippets exist.
    baseline_min = round(budget_share * 0.65, 2)
    baseline_max = round(budget_share * 1.10, 2)
    fallback_snippets = snippets[:2] if snippets else [
        f"Local market baseline for {clean_item} in {location} ({currency.upper()}) across established boutiques."
    ]
    return PriceEvidence(
        query=query,
        source_type="market_baseline",
        snippets=fallback_snippets,
        suggested_stores=detected_stores[:4],
        estimated_range_min=baseline_min,
        estimated_range_max=baseline_max,
        currency=currency.upper(),
    )
