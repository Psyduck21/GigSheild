"""
Premium calculation model — replicates the hyper-local dynamic pricing formula from the README:

Final Weekly Premium =
    Base Tier Premium
    x Pin-Code Waterlogging Score   [0.85 – 1.30]
    x Seasonal Risk Factor          [1.00 – 1.25]
    x Worker Resilience Modifier    [0.90 – 1.10]
    x Multi-App Discount            [0.90 if dual-platform, 1.00 if single]
"""

from datetime import datetime

# Base premiums per tier (in Rs.)
BASE_PREMIUMS = {
    "starter": 29,
    "shield": 49,
    "shield_pro": 89
}

# Max payout caps per tier (in Rs.)
TIER_CAPS = {
    "starter": 700,
    "shield": 1400,
    "shield_pro": 2500
}

# Waterlogging risk scores per pincode
PINCODE_WATERLOGGING = {
    "110001": 0.97,   # Connaught Place, Delhi — calibrated from 10yr Open-Meteo data
    "110075": 0.8,   # Dwarka, Delhi — calibrated from 10yr Open-Meteo data
    "110092": 1.04,   # Shahdara, Delhi — calibrated from 10yr Open-Meteo data
    "400001": 1.4,   # Churchgate, Mumbai — calibrated from 10yr Open-Meteo data
    "400017": 1.4,   # Dharavi, Mumbai — calibrated from 10yr Open-Meteo data
    "400053": 1.4,   # Andheri East, Mumbai — calibrated from 10yr Open-Meteo data
    "400069": 1.4,   # Powai, Mumbai — calibrated from 10yr Open-Meteo data
    "500001": 0.86,   # Abids, Hyderabad — calibrated from 10yr Open-Meteo data
    "560001": 0.8,   # MG Road, Bengaluru — calibrated from 10yr Open-Meteo data
    "560034": 0.87,   # Koramangala, Bengaluru — calibrated from 10yr Open-Meteo data
    "600001": 1.03,   # Parrys, Chennai — calibrated from 10yr Open-Meteo data
    "248001": 1.10,   # Dehradun GPO, Dehradun — manual config
}

# City AQI risk profiles — affects seasonal factor
CITY_AQI_RISK = {
    "delhi": 1.20,      # High pollution city — elevated risk premium
    "mumbai": 1.10,
    "bengaluru": 1.00,
    "hyderabad": 1.05,
    "chennai": 1.05,
    "dehradun": 1.05,
}


def get_seasonal_factor(city: str) -> float:
    """
    Returns a seasonal risk factor based on current month.
    Monsoon months (June-September) get higher factors for rain-heavy cities.
    Winter months (Nov-Jan) get higher factors for Delhi due to AQI.
    """
    month = datetime.utcnow().month
    city = city.lower()

    # Peak monsoon: June - Sep
    if month in [6, 7, 8, 9]:
        if city in ["mumbai", "chennai"]:
            return 1.25  # Coastal cities — severe monsoon
        elif city in ["bengaluru", "hyderabad"]:
            return 1.15
        else:
            return 1.10

    # Pre-monsoon heat: April - May
    if month in [4, 5]:
        if city in ["delhi", "hyderabad"]:
            return 1.20  # Extreme heat cities
        else:
            return 1.10

    # Winter smog: Nov - Jan (especially Delhi)
    if month in [11, 12, 1]:
        if city == "delhi":
            return 1.25  # GRAP season
        else:
            return 1.05

    # Off-season: Feb - Mar, Oct
    return 1.00


def calculate_premium(
    tier: str,
    pincode: str,
    city: str,
    dual_platform: bool,
    active_hours_per_week: float = 50.0,  # affects resilience modifier
    past_disruption_claims: int = 0       # higher claims = higher risk = higher premium
) -> dict:
    """Calculate the final weekly premium for a worker."""

    base = BASE_PREMIUMS.get(tier, BASE_PREMIUMS["shield"])
    cap = TIER_CAPS.get(tier, TIER_CAPS["shield"])

    # Factor 1 — Pin-Code Waterlogging Score
    waterlogging_score = PINCODE_WATERLOGGING.get(pincode, 1.00)

    # Factor 2 — Seasonal Risk Factor
    seasonal_factor = get_seasonal_factor(city)

    # Factor 3 — Worker Resilience Modifier
    # Workers who work more hours are considered more exposed (higher risk)
    # Workers with more past claims show activity in disruptions — slightly higher risk
    if active_hours_per_week >= 60:
        resilience = 1.10    # works a lot, high exposure
    elif active_hours_per_week >= 40:
        resilience = 1.00
    else:
        resilience = 0.90    # part-time, lower exposure

    if past_disruption_claims > 5:
        resilience = min(resilience + 0.05, 1.10)

    # Factor 4 — Multi-App Discount
    multi_app_discount = 0.90 if dual_platform else 1.00

    # Compute final premium
    raw_premium = base * waterlogging_score * seasonal_factor * resilience * multi_app_discount

    # Cap the premium — never exceed 1.5x base to keep it affordable
    max_premium = base * 1.50
    final_premium = min(round(raw_premium), int(max_premium))

    return {
        "tier": tier,
        "pincode": pincode,
        "city": city,
        "base_premium": base,
        "weekly_cap": cap,
        "waterlogging_score": waterlogging_score,
        "seasonal_factor": seasonal_factor,
        "resilience_modifier": resilience,
        "multi_app_discount": multi_app_discount,
        "final_premium": final_premium,
        "calculation": f"Rs.{base} × {waterlogging_score} × {seasonal_factor} × {resilience} × {multi_app_discount} = Rs.{final_premium}/week"
    }
