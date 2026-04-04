"""
Simple disruption probability forecast by city + month.
Replace with Facebook Prophet in Phase 3 when real historical data is available.
"""

from datetime import datetime


# Historical disruption frequency by city and month (0.0 – 1.0)
# Based on IMD data patterns and general knowledge
DISRUPTION_HISTORY = {
    "mumbai": {
        1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.02, 6: 0.25, 7: 0.47, 8: 0.23, 9: 0.2, 10: 0.05, 11: 0.0, 12: 0.01
    },
    "delhi": {
        1: 0.01, 2: 0.01, 3: 0.01, 4: 0.02, 5: 0.15, 6: 0.2, 7: 0.1, 8: 0.06, 9: 0.06, 10: 0.01, 11: 0.01, 12: 0.0
    },
    "bengaluru": {
        1: 0.01, 2: 0.0, 3: 0.0, 4: 0.01, 5: 0.06, 6: 0.06, 7: 0.04, 8: 0.05, 9: 0.05, 10: 0.06, 11: 0.04, 12: 0.02
    },
    "hyderabad": {
        1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.02, 6: 0.05, 7: 0.12, 8: 0.08, 9: 0.08, 10: 0.03, 11: 0.0, 12: 0.0
    },
    "chennai": {
        1: 0.01, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.05, 6: 0.03, 7: 0.05, 8: 0.08, 9: 0.07, 10: 0.11, 11: 0.18, 12: 0.07
    },
    "dehradun": {
        1: 0.05, 2: 0.05, 3: 0.02, 4: 0.01, 5: 0.05, 6: 0.15, 7: 0.35, 8: 0.35, 9: 0.15, 10: 0.05, 11: 0.01, 12: 0.02
    },
}

ESTIMATED_WORKERS = {
    "mumbai": 3200,
    "delhi": 2800,
    "bengaluru": 2400,
    "hyderabad": 1800,
    "chennai": 1600,
    "dehradun": 800
}

AVG_PAYOUT_PER_CLAIM = {
    "mumbai": 380,
    "delhi": 290,
    "bengaluru": 260,
    "hyderabad": 270,
    "chennai": 310,
    "dehradun": 250
}


def get_disruption_forecast(city: str) -> dict:
    """Return next-week disruption probability and financial exposure estimate."""
    city = city.lower()
    month = datetime.utcnow().month

    city_data = DISRUPTION_HISTORY.get(city, DISRUPTION_HISTORY["mumbai"])
    probability = city_data.get(month, 0.20)

    workers = ESTIMATED_WORKERS.get(city, 1000)
    avg_payout = AVG_PAYOUT_PER_CLAIM.get(city, 300)

    estimated_claims = int(workers * probability * 0.35)  # ~35% of workers file claims
    estimated_exposure = estimated_claims * avg_payout

    risk_level = "Low"
    if probability >= 0.7:
        risk_level = "Extreme"
    elif probability >= 0.5:
        risk_level = "High"
    elif probability >= 0.3:
        risk_level = "Moderate"

    return {
        "city": city,
        "disruption_probability": round(probability * 100, 1),
        "risk_level": risk_level,
        "estimated_claims": estimated_claims,
        "estimated_payout_exposure": estimated_exposure,
        "send_worker_nudge": probability >= 0.65,
        "month": month
    }


def get_all_city_forecasts() -> list:
    """Get forecasts for all monitored cities."""
    cities = ["mumbai", "delhi", "bengaluru", "hyderabad", "chennai", "dehradun"]
    return [get_disruption_forecast(c) for c in cities]
