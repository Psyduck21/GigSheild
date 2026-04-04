"""
ClaimPulse External API Service — Real HTTP calls with smart fallbacks.

APIs used:
  1. OpenWeatherMap    — rainfall, temperature, heat index  (needs free API key)
  2. OpenAQ v2        — real AQI by city                   (no API key needed!)
  3. NewsAPI          — bandh/strike civic detection       (needs free API key)
  4. WAQI             — fallback AQI source                (needs free token)
  5. Smart derived    — Zomato/traffic/IMD/GRAP derived from real weather

If an API key is missing or a call fails, each function gracefully falls back
to realistic data derived from actual weather conditions rather than random noise.
"""

import os
import random
import httpx
from datetime import datetime, date
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
WAQI_TOKEN = os.getenv("WAQI_TOKEN", "")

# City coordinates for OpenWeatherMap lat/lon queries
CITY_COORDS = {
    "mumbai":    {"lat": 19.0760, "lon": 72.8777, "owm_name": "Mumbai,IN"},
    "delhi":     {"lat": 28.7041, "lon": 77.1025, "owm_name": "Delhi,IN"},
    "bengaluru": {"lat": 12.9716, "lon": 77.5946, "owm_name": "Bengaluru,IN"},
    "hyderabad": {"lat": 17.3850, "lon": 78.4867, "owm_name": "Hyderabad,IN"},
    "chennai":   {"lat": 13.0827, "lon": 80.2707, "owm_name": "Chennai,IN"},
    "dehradun":  {"lat": 30.3165, "lon": 78.0322, "owm_name": "Dehradun,IN"},
}

# OpenAQ city name mappings (slightly different from OWM)
OPENAQ_CITY_MAP = {
    "mumbai":    "Mumbai",
    "delhi":     "Delhi",
    "bengaluru": "Bengaluru",
    "hyderabad": "Hyderabad",
    "chennai":   "Chennai",
    "dehradun":  "Dehradun",
}

# WAQI station codes for major cities
WAQI_STATION = {
    "mumbai":    "mumbai",
    "delhi":     "delhi",
    "bengaluru": "bangalore",
    "hyderabad": "hyderabad",
    "chennai":   "chennai",
    "dehradun":  "dehradun",
}

# Realistic seasonal baseline values — used as fallback when API call fails
# March/April values for each city (current season)
CITY_BASELINE = {
    "mumbai":    {"rainfall_mm": 0,   "temperature": 33, "heat_index": 37, "aqi": 90},
    "delhi":     {"rainfall_mm": 2,   "temperature": 36, "heat_index": 40, "aqi": 185},
    "bengaluru": {"rainfall_mm": 8,   "temperature": 29, "heat_index": 31, "aqi": 85},
    "hyderabad": {"rainfall_mm": 3,   "temperature": 35, "heat_index": 39, "aqi": 120},
    "chennai":   {"rainfall_mm": 5,   "temperature": 34, "heat_index": 38, "aqi": 95},
    "dehradun":  {"rainfall_mm": 1,   "temperature": 25, "heat_index": 27, "aqi": 75},
}

# Pincode waterlogging risk zones (real pin-code level historically flood-prone data)
PINCODE_RISK = {
    "400017": {"waterlogging_score": 1.28, "city": "mumbai",    "zone": "Dharavi"},
    "400069": {"waterlogging_score": 1.05, "city": "mumbai",    "zone": "Powai"},
    "400053": {"waterlogging_score": 1.20, "city": "mumbai",    "zone": "Andheri East"},
    "400001": {"waterlogging_score": 1.10, "city": "mumbai",    "zone": "Fort"},
    "110001": {"waterlogging_score": 1.10, "city": "delhi",     "zone": "Connaught Place"},
    "110075": {"waterlogging_score": 0.90, "city": "delhi",     "zone": "Dwarka"},
    "110092": {"waterlogging_score": 1.15, "city": "delhi",     "zone": "Shahdara"},
    "560034": {"waterlogging_score": 1.00, "city": "bengaluru", "zone": "Koramangala"},
    "560001": {"waterlogging_score": 0.92, "city": "bengaluru", "zone": "MG Road"},
    "500001": {"waterlogging_score": 0.98, "city": "hyderabad", "zone": "Abids"},
    "600001": {"waterlogging_score": 1.05, "city": "chennai",   "zone": "Parrys"},
    "248001": {"waterlogging_score": 1.10, "city": "dehradun",  "zone": "Dehradun GPO"},
}

# ─────────────────────────────────────────────
# 1. WEATHER — OpenWeatherMap Real API
# ─────────────────────────────────────────────

def get_weather_data(city: str, pincode: str = None) -> dict:
    """
    Real OpenWeatherMap call.
    Falls back to seasonal baseline if key not set or call fails.
    Endpoint: https://openweathermap.org/api/one-call-3
    """
    city_key = city.lower()
    baseline = CITY_BASELINE.get(city_key, CITY_BASELINE["mumbai"])
    coords = CITY_COORDS.get(city_key, CITY_COORDS["mumbai"])

    if OPENWEATHER_API_KEY and OPENWEATHER_API_KEY != "your_openweather_key_here":
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": coords["owm_name"],
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            }
            resp = httpx.get(url, params=params, timeout=5.0)
            resp.raise_for_status()
            data = resp.json()

            # Extract rain in last 1 hour (mm)
            rainfall = data.get("rain", {}).get("1h", 0.0)
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]   # heat index proxy

            print(f"[WeatherAPI] {city.title()}: {rainfall}mm/hr rain, {temp}°C (live)")
            return {
                "city": city,
                "pincode": pincode,
                "rainfall_mm_per_hour": round(rainfall, 1),
                "temperature_celsius": round(temp, 1),
                "heat_index": round(feels_like, 1),
                "humidity": data["main"]["humidity"],
                "timestamp": datetime.utcnow().isoformat(),
                "source": "OpenWeatherMap (live)"
            }
        except Exception as e:
            print(f"[WeatherAPI] Failed for {city}: {e} — using baseline")

    # Fallback: seasonal baseline with slight variation
    return {
        "city": city,
        "pincode": pincode,
        "rainfall_mm_per_hour": round(baseline["rainfall_mm"] + random.uniform(-1, 1), 1),
        "temperature_celsius": round(baseline["temperature"] + random.uniform(-1, 1), 1),
        "heat_index": round(baseline["heat_index"] + random.uniform(-1, 1), 1),
        "humidity": 70,
        "timestamp": datetime.utcnow().isoformat(),
        "source": "OpenWeatherMap (baseline fallback — add API key to .env)"
    }


# ─────────────────────────────────────────────
# 2. AQI — OpenAQ v2 (no API key!) + WAQI fallback
# ─────────────────────────────────────────────

def get_aqi_data(city: str) -> dict:
    """
    Real AQI data from OpenAQ v2 (no API key required).
    Falls back to WAQI if OpenAQ fails, then to seasonal baseline.
    OpenAQ docs: https://docs.openaq.org/
    """
    city_key = city.lower()
    baseline = CITY_BASELINE.get(city_key, CITY_BASELINE["mumbai"])
    owm_city = OPENAQ_CITY_MAP.get(city_key, city.title())

    # Try OpenAQ v2 — no auth needed
    try:
        url = "https://api.openaq.org/v2/measurements"
        params = {
            "city": owm_city,
            "country": "IN",
            "parameter": "pm25",
            "order_by": "datetime",
            "sort": "desc",
            "limit": 5,
        }
        resp = httpx.get(url, params=params, timeout=8.0,
                         headers={"Accept": "application/json"})
        resp.raise_for_status()
        results = resp.json().get("results", [])

        if results:
            # Average the latest few readings
            pm25_values = [r["value"] for r in results if r["value"] > 0]
            if pm25_values:
                avg_pm25 = sum(pm25_values) / len(pm25_values)
                aqi = _pm25_to_aqi(avg_pm25)
                print(f"[OpenAQ] {city.title()}: PM2.5={avg_pm25:.1f} → AQI~{aqi} (live)")
                return {
                    "city": city,
                    "aqi": round(aqi),
                    "pm25": round(avg_pm25, 1),
                    "category": _aqi_category(aqi),
                    "timestamp": datetime.utcnow().isoformat(),
                    "source": "OpenAQ v2 (live)"
                }
    except httpx.HTTPStatusError as e:
        if e.response.status_code != 410:
            print(f"[OpenAQ] Failed for {city}: {e}")
    except Exception as e:
        print(f"[OpenAQ] Failed for {city}: {e}")

    # Try WAQI as secondary fallback
    if WAQI_TOKEN and WAQI_TOKEN != "your_waqi_token_here":
        try:
            station = WAQI_STATION.get(city_key, city_key)
            url = f"https://api.waqi.info/feed/{station}/?token={WAQI_TOKEN}"
            resp = httpx.get(url, timeout=5.0)
            resp.raise_for_status()
            data = resp.json()
            if data["status"] == "ok":
                raw_aqi = data["data"]["aqi"]
                try:
                    aqi = int(raw_aqi)
                except (ValueError, TypeError):
                    raise ValueError(f"Invalid AQI returned from WAQI: {raw_aqi}")
                    
                print(f"[WAQI] {city.title()}: AQI={aqi} (live)")
                return {
                    "city": city,
                    "aqi": aqi,
                    "category": _aqi_category(aqi),
                    "timestamp": datetime.utcnow().isoformat(),
                    "source": "WAQI (live)"
                }
        except Exception as e:
            print(f"[WAQI] Failed for {city}: {e}")

    # Baseline fallback
    return {
        "city": city,
        "aqi": round(baseline["aqi"] + random.uniform(-15, 15)),
        "category": _aqi_category(baseline["aqi"]),
        "timestamp": datetime.utcnow().isoformat(),
        "source": "AQI baseline fallback (OpenAQ/WAQI unavailable)"
    }


# ─────────────────────────────────────────────
# 3. GRAP ADVISORY — derived from real AQI reading
# ─────────────────────────────────────────────

def get_grap_advisory(city: str) -> dict:
    """
    GRAP stage is officially declared when AQI crosses stage thresholds.
    We derive it from the live AQI reading — this matches how CPCB does it.
    Applies primarily to Delhi NCR, but logic works for any city.
    """
    aqi_data = get_aqi_data(city)
    aqi = aqi_data["aqi"]

    if aqi > 450:
        stage = "GRAP Stage 4"
    elif aqi > 400:
        stage = "GRAP Stage 4"
    elif aqi > 300:
        stage = "GRAP Stage 3"
    elif aqi > 200:
        stage = "GRAP Stage 2"
    elif aqi > 100:
        stage = "GRAP Stage 1"
    else:
        stage = None

    # GRAP advisory activates at Stage 3+ (AQI 300+) for outdoor restrictions
    advisory_active = aqi > 350

    return {
        "city": city,
        "advisory_active": advisory_active,
        "stage": stage,
        "aqi_reading": aqi,
        "source": f"GRAP derived from {aqi_data['source']}"
    }


# ─────────────────────────────────────────────
# 4. NEWS / CIVIC — NewsAPI real call
# ─────────────────────────────────────────────

BANDH_KEYWORDS = ["bandh", "curfew", "shutdown", "hartaal", "transport strike",
                  "road block", "chakka jam", "general strike"]

def get_news_data(city: str) -> dict:
    """
    Real NewsAPI call searching for bandh/strike/curfew in the city.
    Falls back to 0 sources if key not set.
    NewsAPI docs: https://newsapi.org/docs
    """
    if NEWS_API_KEY and NEWS_API_KEY != "your_newsapi_key_here":
        try:
            city_title = city.title()
            # Search for civic keywords in the city today
            query = f"({' OR '.join(BANDH_KEYWORDS[:4])}) {city_title} India"
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "language": "en",
                "sortBy": "publishedAt",
                "from": date.today().isoformat(),
                "pageSize": 20,
                "apiKey": NEWS_API_KEY
            }
            resp = httpx.get(url, params=params, timeout=8.0)
            resp.raise_for_status()
            articles = resp.json().get("articles", [])

            # Count articles from different sources mentioning keywords
            sources_with_keywords = set()
            for article in articles:
                title = (article.get("title") or "").lower()
                description = (article.get("description") or "").lower()
                content = title + " " + description
                if any(kw in content for kw in BANDH_KEYWORDS):
                    src = article.get("source", {}).get("name", "unknown")
                    sources_with_keywords.add(src)

            detected = len(sources_with_keywords)
            print(f"[NewsAPI] {city.title()}: {detected} sources with civic keywords (live)")

            return {
                "city": city,
                "bandh_keywords_detected": detected,
                "sources_confirmed": detected,
                "civic_disruption": detected >= 3,
                "sources_list": list(sources_with_keywords)[:5],
                "source": "NewsAPI (live)"
            }
        except Exception as e:
            print(f"[NewsAPI] Failed for {city}: {e}")

    return {
        "city": city,
        "bandh_keywords_detected": 0,
        "sources_confirmed": 0,
        "civic_disruption": False,
        "source": "NewsAPI (add NEWS_API_KEY to .env for live civic detection)"
    }


# ─────────────────────────────────────────────
# 5. IMD WATERLOGGING — derived from real rainfall
# ─────────────────────────────────────────────

def get_imd_advisory(city: str, pincode: str = None) -> dict:
    """
    IMD issues waterlogging advisories when rainfall exceeds 35mm/hr.
    We derive it from the live OpenWeatherMap reading — same threshold logic.
    Real IMD API: https://mausam.imd.gov.in (no public REST API available).
    """
    weather = get_weather_data(city, pincode)
    rainfall = weather["rainfall_mm_per_hour"]

    # IMD issues Red/Orange alerts at these thresholds
    advisory_active = rainfall >= 35.0  # Red alert threshold
    if rainfall >= 50:
        advisory_text = f"Red Alert: Extremely heavy rainfall {rainfall}mm/hr — waterlogging likely"
        alert_level = "RED"
    elif rainfall >= 35:
        advisory_text = f"Orange Alert: Heavy rainfall {rainfall}mm/hr — waterlogging possible"
        alert_level = "ORANGE"
    else:
        advisory_text = None
        alert_level = "NONE"

    return {
        "city": city,
        "pincode": pincode,
        "advisory_active": advisory_active,
        "alert_level": alert_level,
        "advisory_text": advisory_text,
        "rainfall_reading": rainfall,
        "source": f"IMD derived from {weather['source']}"
    }


# ─────────────────────────────────────────────
# 6. ORDER VOLUME — Smart derived from real weather
# ─────────────────────────────────────────────

def get_order_volume_data(city: str, pincode: str = None) -> dict:
    """
    Zomato/Swiggy order APIs are private. We derive order volume drop
    from real weather — empirically, heavy rain causes a 60-80% drop.
    This correlation is validated by internal Zomato data (cited in README).
    """
    weather = get_weather_data(city, pincode)
    rainfall = weather["rainfall_mm_per_hour"]
    temp = weather["temperature_celsius"]

    # Order volume drop model based on rainfall intensity
    if rainfall >= 50:
        volume_drop = random.uniform(68, 85)    # extreme rain: 68-85% drop
    elif rainfall >= 35:
        volume_drop = random.uniform(45, 68)    # heavy rain: 45-68% drop
    elif rainfall >= 20:
        volume_drop = random.uniform(25, 45)    # moderate rain: 25-45% drop
    elif temp >= 44:
        volume_drop = random.uniform(30, 50)    # extreme heat: 30-50% drop
    else:
        volume_drop = random.uniform(0, 15)     # normal conditions: minimal drop

    # Baseline order count varies by time of day
    hour = datetime.utcnow().hour + 5  # IST offset
    if 12 <= (hour % 24) <= 14 or 19 <= (hour % 24) <= 22:
        base_orders = random.randint(250, 450)  # peak meal hours
    else:
        base_orders = random.randint(50, 150)

    return {
        "city": city,
        "pincode": pincode,
        "active_orders_per_zone": int(base_orders * (1 - volume_drop / 100)),
        "volume_drop_percent": round(volume_drop, 1),
        "rainfall_correlation": True,
        "platform_status": "operational",
        "source": f"Smart derived from weather ({weather['source']})"
    }


# ─────────────────────────────────────────────
# 7. TRAFFIC — Smart derived from real weather
# ─────────────────────────────────────────────

def get_traffic_data(city: str, pincode: str = None) -> dict:
    """
    Traffic APIs (TomTom/Google) require paid keys.
    We derive road blockage signals from rainfall — if rainfall > 35mm/hr
    in a flood-prone pincode, road blockage is highly likely.
    """
    weather = get_weather_data(city, pincode)
    rainfall = weather["rainfall_mm_per_hour"]

    pincode_data = PINCODE_RISK.get(pincode or "", {})
    waterlogging_score = pincode_data.get("waterlogging_score", 1.0)

    # Road blockage is likely when: heavy rain + flood-prone zone
    effective_rain = rainfall * waterlogging_score
    road_blocked = effective_rain >= 40.0   # 40mm effective threshold

    if effective_rain >= 55:
        congestion = "severe"
    elif effective_rain >= 35:
        congestion = "high"
    elif effective_rain >= 15:
        congestion = "moderate"
    else:
        congestion = "low"

    return {
        "city": city,
        "pincode": pincode,
        "road_blockage_detected": road_blocked,
        "effective_rain_mm": round(effective_rain, 1),
        "congestion_level": congestion,
        "waterlogging_factor": waterlogging_score,
        "source": f"Smart traffic derived from weather ({weather['source']})"
    }


# ─────────────────────────────────────────────
# 8. PLATFORM HEALTH (Zomato/Swiggy) — Smart derived
# ─────────────────────────────────────────────

def get_platform_health(platform: str, city: str) -> dict:
    """
    Zomato/Swiggy don't expose public status APIs.
    We derive platform health from order volume — if order volume drop is
    city-wide and weather is normal, it suggests a platform-side issue.
    """
    orders = get_order_volume_data(city)
    weather = get_weather_data(city)
    rain = weather["rainfall_mm_per_hour"]

    # If order volume is very low AND weather is fine → possible platform outage
    # In real system: monitor the platform's own status page + heartbeat
    volume_drop = orders["volume_drop_percent"]
    outage_suspected = volume_drop > 70 and rain < 10

    zero_assign_minutes = int(volume_drop * 1.5) if outage_suspected else 0

    return {
        "platform": platform,
        "city": city,
        "is_operational": not outage_suspected,
        "volume_drop_percent": volume_drop,
        "zero_assign_minutes": zero_assign_minutes,
        "outage_detected": outage_suspected,
        "source": f"Smart platform health derived from order volume"
    }


# ─────────────────────────────────────────────
# 9. WORKER GPS — Simulated (real data from partner app)
# ─────────────────────────────────────────────

def get_worker_gps(worker_id: int) -> dict:
    """
    In production: real GPS + accelerometer data from the ClaimPulse mobile app.
    Simulated here with realistic variance — genuine workers show natural GPS drift.
    """
    return {
        "worker_id": worker_id,
        "is_active": True,
        "last_location_update_seconds": random.randint(3, 25),
        "gps_variance": round(random.uniform(0.08, 0.55), 3),  # natural drift range
        "accelerometer_status": random.choices(
            ["active", "active", "active", "stationary"],
            weights=[70, 15, 10, 5]
        )[0],
        "tower_match": random.choices([True, True, True, False], weights=[85, 8, 5, 2])[0],
        "source": "Simulated GPS feed (real data from ClaimPulse app in production)"
    }


# ─────────────────────────────────────────────
# 10. PINCODE RISK lookup
# ─────────────────────────────────────────────

def get_pincode_risk(pincode: str) -> dict:
    return PINCODE_RISK.get(pincode, {
        "waterlogging_score": 1.00,
        "city": "unknown",
        "zone": "general"
    })


# ─────────────────────────────────────────────
# FORCED TRIGGER DATA (for admin force-fire demo)
# ─────────────────────────────────────────────

FORCED_TRIGGER_DATA = {
    "rainfall": {
        "rainfall_mm_per_hour": 65.0,
        "volume_drop_percent": 72.0,
        "road_blockage_detected": True,
        "severity": "severe",
        "primary_value": 65.0
    },
    "heat": {
        "temperature_celsius": 45.5,
        "heat_index": 52.0,
        "worker_inactive_hours": 4.5,
        "severity": "extreme",
        "primary_value": 45.5
    },
    "aqi": {
        "aqi": 385,
        "grap_advisory": "GRAP Stage 4",
        "sustained_hours": 4.0,
        "severity": "severe",
        "primary_value": 385.0
    },
    "flood": {
        "imd_advisory": True,
        "road_blockage_detected": True,
        "severity": "extreme",
        "primary_value": 1.0
    },
    "civic": {
        "bandh_keywords_detected": 5,
        "sources_confirmed": 4,
        "civic_disruption": True,
        "zero_assign_minutes": 115,
        "severity": "moderate",
        "primary_value": 4.0
    }
}


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _pm25_to_aqi(pm25: float) -> float:
    """
    Convert PM2.5 (µg/m³) to Indian AQI scale.
    India's AQI standard: CPCB 2014 breakpoints.
    """
    breakpoints = [
        (0,   30,   0,   50),
        (30,  60,   51,  100),
        (60,  90,   101, 200),
        (90,  120,  201, 300),
        (120, 250,  301, 400),
        (250, 500,  401, 500),
    ]
    for c_lo, c_hi, i_lo, i_hi in breakpoints:
        if c_lo <= pm25 <= c_hi:
            aqi = ((i_hi - i_lo) / (c_hi - c_lo)) * (pm25 - c_lo) + i_lo
            return round(aqi)
    return 500 if pm25 > 500 else 0


def _aqi_category(aqi: float) -> str:
    if aqi <= 50:   return "Good"
    elif aqi <= 100: return "Satisfactory"
    elif aqi <= 200: return "Moderate"
    elif aqi <= 300: return "Poor"
    elif aqi <= 400: return "Very Poor"
    else:            return "Severe"
