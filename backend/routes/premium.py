"""Premium calculation endpoint — returns dynamic pricing breakdown."""

from fastapi import APIRouter, Query, HTTPException
from ml.premium_model import calculate_premium, BASE_PREMIUMS, TIER_CAPS

router = APIRouter(prefix="/premium", tags=["Premium"])


@router.get("/calculate")
def get_premium(
    tier: str = Query(..., description="Tier: starter, shield, shield_pro"),
    pincode: str = Query(..., description="6-digit pincode"),
    city: str = Query(..., description="City name"),
    dual_platform: bool = Query(False, description="Worker on both Zomato & Swiggy"),
    active_hours: float = Query(50.0, description="Weekly active hours"),
    past_claims: int = Query(0, description="Number of past disruption claims")
):
    """Calculate the personalised weekly premium for a worker."""
    if tier not in BASE_PREMIUMS:
        raise HTTPException(status_code=400, detail=f"Invalid tier. Choose from: {list(BASE_PREMIUMS.keys())}")

    result = calculate_premium(
        tier=tier,
        pincode=pincode,
        city=city,
        dual_platform=dual_platform,
        active_hours_per_week=active_hours,
        past_disruption_claims=past_claims
    )
    return result


@router.get("/tiers")
def get_tiers():
    """Return all available tier options with base premiums and caps."""
    return {
        "tiers": [
            {
                "id": "starter",
                "name": "Starter",
                "base_premium": BASE_PREMIUMS["starter"],
                "weekly_cap": TIER_CAPS["starter"],
                "description": "Part-time workers, historically low-disruption zones"
            },
            {
                "id": "shield",
                "name": "Shield",
                "base_premium": BASE_PREMIUMS["shield"],
                "weekly_cap": TIER_CAPS["shield"],
                "description": "Full-time workers, moderate-risk cities"
            },
            {
                "id": "shield_pro",
                "name": "Shield Pro",
                "base_premium": BASE_PREMIUMS["shield_pro"],
                "weekly_cap": TIER_CAPS["shield_pro"],
                "description": "Full-time workers, flood-prone or high-AQI zones"
            }
        ]
    }
