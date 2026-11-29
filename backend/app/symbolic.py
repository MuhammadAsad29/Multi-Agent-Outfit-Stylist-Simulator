"""Symbolic AI Hard Constraints Engine for cultural & currency grounding."""

from __future__ import annotations

from dataclasses import dataclass
from app.schemas import (
    OutfitProposal,
    SymbolicConstraintCheck,
    SymbolicValidationResult,
)


@dataclass(frozen=True)
class CulturalRuleSet:
    region_name: str
    expected_currency: str
    accepted_currencies: tuple[str, ...]
    allowed_garments: list[str]
    allowed_footwear: list[str]
    popular_local_brands: list[str]
    forbidden_cross_cultural_terms: list[str]


LOCATION_RULES: dict[str, CulturalRuleSet] = {
    "south_asia_pk": CulturalRuleSet(
        region_name="South Asian (Pakistan)",
        expected_currency="PKR",
        accepted_currencies=("PKR",),
        allowed_garments=[
            "Sherwani",
            "Kurta",
            "Kurta Pajama",
            "Shalwar Kameez",
            "Achkan",
            "Prince Coat",
            "Waistcoat",
            "Lehenga",
            "Sharara",
            "Gharara",
            "Anarkali",
            "Pishwas",
            "Saree",
            "Maxi",
        ],
        allowed_footwear=["Khussa", "Peshawari Chappal", "Kolhapuri", "Mojaris", "Heels", "Sandals"],
        popular_local_brands=[
            "J. (Junaid Jamshed)",
            "Khaadi",
            "Sana Safinaz",
            "HSY",
            "Ismail Farid",
            "Amir Adnan",
            "Elan",
            "Maria.B",
            "Agha Noor",
            "Sapphire",
            "Borjan",
            "Stylo",
        ],
        forbidden_cross_cultural_terms=["tuxedo", "thobe", "kandura", "kimono", "kilt"],
    ),
    "south_asia_in": CulturalRuleSet(
        region_name="South Asian (India)",
        expected_currency="INR",
        accepted_currencies=("INR",),
        allowed_garments=[
            "Sherwani",
            "Bandhgala",
            "Kurta",
            "Jodhpuri",
            "Lehenga",
            "Saree",
            "Anarkali",
            "Sharara",
            "Nehru Jacket",
        ],
        allowed_footwear=["Mojaris", "Jutti", "Kolhapuri", "Khussa", "Heels"],
        popular_local_brands=[
            "Manyavar",
            "Sabyasachi",
            "Fabindia",
            "Anita Dongre",
            "Manish Malhotra",
            "Ritu Kumar",
            "Raymond Ethnix",
        ],
        forbidden_cross_cultural_terms=["tuxedo", "thobe", "kandura", "kimono"],
    ),
    "middle_east": CulturalRuleSet(
        region_name="Middle Eastern / Gulf",
        expected_currency="AED",
        accepted_currencies=("AED", "SAR", "QAR", "KWD", "BHD", "OMR"),
        allowed_garments=[
            "Thobe",
            "Kandura",
            "Bisht",
            "Abaya",
            "Kaftan",
            "Jalabiya",
            "Evening Gown",
            "Tailored Suit",
        ],
        allowed_footwear=["Arabic Sandals", "Na'al", "Leather Loafers", "Stilettos", "Mules"],
        popular_local_brands=[
            "Ounass",
            "Bouguessa",
            "Mauzan",
            "Qasimi",
            "Level Shoes",
            "Al Yashmac",
            "The Modist",
        ],
        forbidden_cross_cultural_terms=["sherwani", "lehenga", "kimono", "kilt"],
    ),
    "western_uk": CulturalRuleSet(
        region_name="Western (United Kingdom)",
        expected_currency="GBP",
        accepted_currencies=("GBP",),
        allowed_garments=[
            "Tuxedo",
            "Morning Suit",
            "Bespoke Suit",
            "Evening Gown",
            "Cocktail Dress",
            "Velvet Blazer",
            "Midi Dress",
            "Jumpsuit",
        ],
        allowed_footwear=["Oxford", "Derby", "Loafers", "Brogues", "Court Heels", "Strappy Sandals"],
        popular_local_brands=[
            "Savile Row",
            "Reiss",
            "Ted Baker",
            "Karen Millen",
            "Self-Portrait",
            "Hawes & Curtis",
            "Church's",
            "Jimmy Choo",
        ],
        forbidden_cross_cultural_terms=["sherwani", "thobe", "kandura", "shalwar"],
    ),
    "western_us": CulturalRuleSet(
        region_name="Western (North America / Europe)",
        expected_currency="USD",
        accepted_currencies=("USD", "EUR", "CAD"),
        allowed_garments=[
            "Tuxedo",
            "Tailored Suit",
            "Dinner Jacket",
            "Evening Gown",
            "Cocktail Dress",
            "Slip Dress",
            "Blazer",
        ],
        allowed_footwear=["Oxford", "Loafers", "Monk Strap", "Pumps", "Strappy Heels"],
        popular_local_brands=[
            "SuitSupply",
            "Theory",
            "Ralph Lauren",
            "Nordstrom",
            "Reformation",
            "Hugo Boss",
            "Cole Haan",
        ],
        forbidden_cross_cultural_terms=["sherwani", "thobe", "kandura", "lehenga"],
    ),
}


def resolve_cultural_ruleset(
    location: str, event_type: str, user_currency: str
) -> CulturalRuleSet:
    """Resolve the symbolic cultural ruleset from location, event, and currency."""
    loc = location.lower()
    evt = event_type.lower()

    # Event override for explicit South Asian weddings even in diaspora cities
    south_asian_events = ("mehndi", "baraat", "walima", "nikkah", "sangeet", "haldi", "eid")
    middle_east_events = ("majlis", "iftar", "suhoor", "eid al", "gala dubai")

    if any(k in loc for k in ("karachi", "lahore", "islamabad", "rawalpindi", "pakistan", "pkr")):
        return LOCATION_RULES["south_asia_pk"]
    if any(k in loc for k in ("mumbai", "delhi", "bangalore", "india", "inr", "jaipur")):
        return LOCATION_RULES["south_asia_in"]
    if any(k in loc for k in ("dubai", "abu dhabi", "riyadh", "jeddah", "doha", "uae", "saudi", "qatar")):
        return LOCATION_RULES["middle_east"]
    if any(k in loc for k in ("london", "manchester", "uk", "britain", "england")):
        if any(e in evt for e in south_asian_events):
            base = LOCATION_RULES["south_asia_pk"]
            return CulturalRuleSet(
                region_name="South Asian Diaspora (UK)",
                expected_currency="GBP",
                accepted_currencies=("GBP", "EUR"),
                allowed_garments=base.allowed_garments,
                allowed_footwear=base.allowed_footwear,
                popular_local_brands=["Agha Noor UK", "J. UK", "Sana Safinaz", "Harrods", "Selfridges", "Mongas"],
                forbidden_cross_cultural_terms=base.forbidden_cross_cultural_terms,
            )
        return LOCATION_RULES["western_uk"]

    if any(e in evt for e in south_asian_events):
        base = LOCATION_RULES["south_asia_pk"]
        return CulturalRuleSet(
            region_name=f"South Asian ({location})",
            expected_currency=user_currency.upper() or "USD",
            # Local market is unknown for a free-form city, so the requested
            # currency is the only defensible local tender.
            accepted_currencies=(user_currency.upper() or "USD",),
            allowed_garments=base.allowed_garments,
            allowed_footwear=base.allowed_footwear,
            popular_local_brands=base.popular_local_brands,
            forbidden_cross_cultural_terms=base.forbidden_cross_cultural_terms,
        )

    if any(e in evt for e in middle_east_events):
        return LOCATION_RULES["middle_east"]

    base = LOCATION_RULES["western_us"]
    return CulturalRuleSet(
        region_name=f"Contemporary Western ({location})",
        expected_currency=user_currency.upper() or "USD",
        accepted_currencies=(user_currency.upper() or "USD",),
        allowed_garments=base.allowed_garments,
        allowed_footwear=base.allowed_footwear,
        popular_local_brands=base.popular_local_brands,
        forbidden_cross_cultural_terms=base.forbidden_cross_cultural_terms,
    )


def validate_proposal_symbolically(
    proposal: OutfitProposal,
    ruleset: CulturalRuleSet,
    target_currency: str,
    budget: float,
) -> SymbolicValidationResult:
    """Run deterministic symbolic checks on an outfit proposal."""
    checks: list[SymbolicConstraintCheck] = []
    combined_text = (
        f"{proposal.title} {proposal.main_garment.name} {proposal.main_garment.description} "
        f"{proposal.bottoms_footwear.name} {proposal.bottoms_footwear.description}"
    ).lower()

    # 1. Cultural Archetype Check
    matched_archetypes = [
        g for g in ruleset.allowed_garments if g.lower() in combined_text
    ]
    forbidden_hits = [
        f for f in ruleset.forbidden_cross_cultural_terms if f.lower() in combined_text
    ]

    if forbidden_hits:
        checks.append(
            SymbolicConstraintCheck(
                rule_name="Cultural Garment Purity",
                status="warning",
                detail=f"Detected potentially mismatched cultural terms: {', '.join(forbidden_hits)}. Expected archetypes: {', '.join(ruleset.allowed_garments[:5])}.",
            )
        )
    elif matched_archetypes:
        checks.append(
            SymbolicConstraintCheck(
                rule_name="Cultural Garment Archetype",
                status="pass",
                detail=f"Matched local cultural silhouette(s): {', '.join(matched_archetypes)}.",
            )
        )
    else:
        checks.append(
            SymbolicConstraintCheck(
                rule_name="Cultural Garment Archetype",
                status="warning",
                detail=f"Did not explicitly name standard local archetypes ({', '.join(ruleset.allowed_garments[:4])}); verify cultural alignment.",
            )
        )

    # 2. Footwear Authenticity Check
    matched_shoes = [s for s in ruleset.allowed_footwear if s.lower() in combined_text]
    checks.append(
        SymbolicConstraintCheck(
            rule_name="Local Footwear Alignment",
            status="pass" if matched_shoes else "warning",
            detail=(
                f"Appropriate local footwear detected: {', '.join(matched_shoes)}."
                if matched_shoes
                else f"Consider traditional/local footwear options: {', '.join(ruleset.allowed_footwear[:4])}."
            ),
        )
    )

    # 3. Currency Enforcement (checked against the region's accepted tenders)
    accepted_currencies = tuple(c.upper() for c in ruleset.accepted_currencies) or (
        ruleset.expected_currency.upper(),
    )
    currency_ok = proposal.currency.upper() in accepted_currencies
    checks.append(
        SymbolicConstraintCheck(
            rule_name="Local Currency Enforcement",
            status="pass" if currency_ok else "warning",
            detail=(
                f"Denominated in {proposal.currency.upper()}, a valid local tender for {ruleset.region_name}."
                if currency_ok
                else (
                    f"{proposal.currency.upper()} is not the local tender for {ruleset.region_name} "
                    f"(expected {', '.join(accepted_currencies)}); local price evidence may be unreliable."
                )
            ),
        )
    )

    # 4. Budget Ceiling Check
    budget_ok = proposal.total_estimated_cost <= budget * 1.05
    checks.append(
        SymbolicConstraintCheck(
            rule_name="Budget Ceiling Constraint",
            status="pass" if budget_ok else "warning",
            detail=(
                f"Total {proposal.total_estimated_cost:,.0f} {target_currency} is within budget {budget:,.0f} {target_currency}."
                if budget_ok
                else f"Proposed cost {proposal.total_estimated_cost:,.0f} exceeds budget {budget:,.0f} {target_currency}; requires price optimization."
            ),
        )
    )

    return SymbolicValidationResult(
        cultural_region=ruleset.region_name,
        enforced_currency=target_currency.upper(),
        allowed_archetypes=ruleset.allowed_garments[:6],
        budget_compliant=budget_ok,
        checks=checks,
    )
