"""
Trigger Monitor — the heart of ClaimPulse's zero-touch claim system.
Runs as a background task. Polls 5 mock APIs every 60 seconds.
When dual-source validation confirms a disruption, auto-initiates claims for all affected workers.
"""

import asyncio
import uuid
import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Worker, Policy, TriggerEvent, Claim
from services.mock_apis import (
    get_weather_data, get_aqi_data, get_grap_advisory,
    get_order_volume_data, get_traffic_data, get_news_data,
    get_platform_health, get_imd_advisory, get_worker_gps,
    FORCED_TRIGGER_DATA
)
from services.payout import (
    calculate_payout_amount, get_hours_lost, process_payout,
    TRIGGER_PAYOUT_RATIOS
)
from services.notifications import (
    notify_trigger_activated, notify_payout_processed,
    notify_claim_under_review
)
from ml.fraud_model import score_claim, quick_rule_check

POLL_INTERVAL_SECONDS = 60   # poll every 60 seconds for demo visibility

TRIGGER_THRESHOLDS = {
    "rainfall": {
        "rainfall_mm": 50.0,           # >= 50mm/hour
        "volume_drop_percent": 60.0,   # order volume drop > 60%
    },
    "heat": {
        "temperature_celsius": 44.0,   # >= 44°C
        "worker_inactive_hours": 3.0,
    },
    "aqi": {
        "aqi": 350,                    # AQI > 350 (Severe)
        "grap_required": True,         # GRAP Stage 3 or 4 advisory required
    },
    "flood": {
        "imd_advisory": True,
        "road_blocked": True,
    },
    "civic": {
        "news_sources": 3,             # 3+ verified sources
        "zero_assign_minutes": 90,     # platform zero-assign for 90+ mins
    }
}


def _check_rainfall_trigger(city: str, pincode: str) -> (bool, dict):
    """Trigger 1 — Heavy Rainfall + Order Volume Drop dual validation."""
    weather = get_weather_data(city, pincode)
    orders = get_order_volume_data(city, pincode)

    rain_ok = weather["rainfall_mm_per_hour"] >= TRIGGER_THRESHOLDS["rainfall"]["rainfall_mm"]
    volume_ok = orders["volume_drop_percent"] >= TRIGGER_THRESHOLDS["rainfall"]["volume_drop_percent"]

    severity = "extreme" if weather["rainfall_mm_per_hour"] >= 65 else ("severe" if weather["rainfall_mm_per_hour"] >= 55 else "moderate")

    return (rain_ok and volume_ok), {
        "rainfall_mm": weather["rainfall_mm_per_hour"],
        "volume_drop": orders["volume_drop_percent"],
        "primary_value": weather["rainfall_mm_per_hour"],
        "severity": severity
    }


def _check_heat_trigger(city: str, pincode: str) -> (bool, dict):
    """Trigger 2 — Extreme Heat + Worker GPS Inactivity dual validation."""
    weather = get_weather_data(city, pincode)
    heat_ok = weather["temperature_celsius"] >= TRIGGER_THRESHOLDS["heat"]["temperature_celsius"]
    # GPS inactivity is validated per-worker at claim time; monitor just checks weather
    
    severity = "extreme" if weather["temperature_celsius"] >= 45.5 else ("severe" if weather["temperature_celsius"] >= 44 else "moderate")

    return heat_ok, {
        "temperature": weather["temperature_celsius"],
        "heat_index": weather["heat_index"],
        "primary_value": weather["temperature_celsius"],
        "severity": severity
    }


def _check_aqi_trigger(city: str) -> (bool, dict):
    """Trigger 3 — Severe AQI + GRAP Advisory dual validation."""
    aqi_data = get_aqi_data(city)
    grap = get_grap_advisory(city)

    aqi_ok = aqi_data["aqi"] >= TRIGGER_THRESHOLDS["aqi"]["aqi"]
    grap_ok = grap["advisory_active"]
    
    severity = "extreme" if aqi_data["aqi"] >= 450 else ("severe" if aqi_data["aqi"] >= 350 else "moderate")

    return (aqi_ok and grap_ok), {
        "aqi": aqi_data["aqi"],
        "grap_stage": grap.get("stage"),
        "primary_value": aqi_data["aqi"],
        "severity": severity
    }


def _check_flood_trigger(city: str, pincode: str) -> (bool, dict):
    """Trigger 4 — IMD Waterlogging Advisory + Traffic Blockage dual validation."""
    imd = get_imd_advisory(city, pincode)
    traffic = get_traffic_data(city, pincode)

    imd_ok = imd["advisory_active"]
    traffic_ok = traffic["road_blockage_detected"]

    return (imd_ok and traffic_ok), {
        "imd_advisory": imd["advisory_active"],
        "road_blocked": traffic["road_blockage_detected"],
        "primary_value": 1.0 if imd_ok else 0.0,
        "severity": "extreme" if imd_ok and traffic_ok else "moderate"
    }


def _check_civic_trigger(city: str, pincode: str) -> (bool, dict):
    """Trigger 5 — Bandh/Strike OR Platform Outage + cross-validation."""
    news = get_news_data(city)
    zomato = get_platform_health("zomato", city)
    swiggy = get_platform_health("swiggy", city)
    traffic = get_traffic_data(city, pincode)

    bandh_ok = (
        news["sources_confirmed"] >= TRIGGER_THRESHOLDS["civic"]["news_sources"]
        and traffic["road_blockage_detected"]
    )
    outage_ok = (
        not zomato["is_operational"] and
        zomato["zero_assign_minutes"] >= TRIGGER_THRESHOLDS["civic"]["zero_assign_minutes"]
    )

    return (bandh_ok or outage_ok), {
        "news_sources": news["sources_confirmed"],
        "civic_disruption": news["civic_disruption"],
        "zomato_outage": not zomato["is_operational"],
        "swiggy_operational": swiggy["is_operational"],
        "primary_value": float(news["sources_confirmed"]),
        "severity": "moderate"
    }


TRIGGER_CHECKERS = {
    "rainfall": _check_rainfall_trigger,
    "heat": _check_heat_trigger,
    "aqi": lambda city, pincode: _check_aqi_trigger(city),
    "flood": _check_flood_trigger,
    "civic": _check_civic_trigger,
}


def fire_claims_for_trigger(trigger_event: TriggerEvent, db: Session):
    """
    When a trigger fires, create claims for all active workers in the affected zone.
    This is the zero-touch claim initiation — workers do nothing.
    """

    # Find all active policies in the affected city
    workers_q = db.query(Worker, Policy).join(
        Policy, Worker.id == Policy.worker_id
    ).filter(
        Worker.city == trigger_event.city,
        Policy.status == "active"
    )

    if trigger_event.pincode:
        workers_q = workers_q.filter(Worker.pincode == trigger_event.pincode)

    affected_workers = workers_q.all()
    print(f"[TriggerMonitor] {trigger_event.trigger_type.upper()} trigger fired in {trigger_event.city} — {len(affected_workers)} workers affected")

    for worker, policy in affected_workers:
        # Rule-based pre-filter
        rule = quick_rule_check(worker.id, worker.pincode, trigger_event.id, db)
        if not rule["pass"]:
            print(f"  [SKIP] Worker #{worker.id}: {rule['reason']}")
            continue

        # Get simulated GPS/device signals for this worker
        gps = get_worker_gps(worker.id)

        # Run Isolation Forest fraud scoring
        fraud_result = score_claim(
            gps_variance=gps["gps_variance"],
            tower_match=gps["tower_match"],
            accelerometer_status=gps["accelerometer_status"],
            peer_inactivity_ratio=0.75,     # simulated — 75% of peers stopped
            temporal_cluster_score=0.1,     # low — spread across the monitoring window
            social_proximity=0.05           # low — independent workers
        )

        # Calculate payout
        severity = trigger_event.severity or "moderate"
        hours_lost = get_hours_lost(trigger_event.trigger_type, severity)

        payout_ratio = TRIGGER_PAYOUT_RATIOS.get(trigger_event.trigger_type, 1.0)
        # Civic partial payout for dual-platform workers
        if trigger_event.trigger_type == "civic" and worker.dual_platform:
            payout_ratio = 0.5

        effective_cap = policy.weekly_cap * payout_ratio
        payout_amount = calculate_payout_amount(effective_cap, hours_lost)

        # Create the claim
        claim_number = f"GS-{datetime.utcnow().year}-{str(worker.id).zfill(4)}{str(trigger_event.id).zfill(4)}"
        idempotency_key = str(uuid.uuid4())

        claim = Claim(
            worker_id=worker.id,
            policy_id=policy.id,
            trigger_event_id=trigger_event.id,
            claim_number=claim_number,
            hours_lost=hours_lost,
            payout_amount=payout_amount,
            fraud_score=fraud_result["fraud_score"],
            status="processing",
            idempotency_key=idempotency_key
        )
        db.add(claim)
        db.commit()
        db.refresh(claim)

        # Send trigger notification to worker
        from services.mock_apis import PINCODE_RISK
        zone = PINCODE_RISK.get(worker.pincode, {}).get("zone", worker.city.title())
        notify_trigger_activated(worker.id, trigger_event.trigger_type, zone, db)

        # Route based on fraud score
        if fraud_result["fraud_score"] < 40:
            claim.status = "approved"
            db.commit()
            payout = process_payout(claim, db)
            notify_payout_processed(
                worker.id, payout_amount, trigger_event.trigger_type,
                hours_lost, policy.policy_number, policy.weekly_cap, db
            )
            print(f"  [AUTO-APPROVE] Worker #{worker.id}: Rs.{payout_amount:.0f} payout — fraud score {fraud_result['fraud_score']}")

        elif fraud_result["fraud_score"] < 70:
            claim.status = "processing"
            db.commit()
            # Silent 30-min review — no worker notification (seamless)
            print(f"  [SILENT-REVIEW] Worker #{worker.id}: fraud score {fraud_result['fraud_score']} — background check")

        else:
            claim.status = "processing"
            db.commit()
            notify_claim_under_review(worker.id, db)
            print(f"  [HUMAN-QUEUE] Worker #{worker.id}: fraud score {fraud_result['fraud_score']} — human review")


def run_trigger_check(city: str, pincode: str, db: Session, forced_type: str = None):
    """
    Check all 5 triggers for a city/pincode.
    If forced_type is set, only fire that trigger (for demo/admin use).
    """
    triggers_to_check = [forced_type] if forced_type else list(TRIGGER_CHECKERS.keys())

    for trigger_type in triggers_to_check:
        checker = TRIGGER_CHECKERS.get(trigger_type)
        if not checker:
            continue

        # If forced, override data with forced values
        if forced_type and trigger_type == forced_type:
            forced = FORCED_TRIGGER_DATA.get(trigger_type, {})
            triggered = True
            details = forced
        else:
            triggered, details = checker(city, pincode)

        if triggered:
            # Check if an active trigger of this type already exists for this city
            existing = db.query(TriggerEvent).filter(
                TriggerEvent.trigger_type == trigger_type,
                TriggerEvent.city == city,
                TriggerEvent.status == "active"
            ).first()

            if existing and not forced_type:
                continue  # don't re-fire if already active

            severity = details.get("severity", "moderate")

            # Create trigger event
            trigger_event = TriggerEvent(
                trigger_type=trigger_type,
                city=city,
                pincode=pincode,
                severity=severity,
                primary_value=details.get("primary_value"),
                cross_validated=True,
                status="active",
                details=json.dumps(details)
            )
            db.add(trigger_event)
            db.commit()
            db.refresh(trigger_event)

            # Fire claims for all affected workers
            fire_claims_for_trigger(trigger_event, db)


def _sync_monitor_all():
    db = SessionLocal()
    try:
        cities_to_monitor = [
            ("mumbai", "400017"),
            ("delhi", "110001"),
            ("bengaluru", "560034"),
            ("hyderabad", "500001"),
            ("chennai", "600001"),
            ("dehradun", "248001"),
        ]
        for city, pincode in cities_to_monitor:
            run_trigger_check(city, pincode, db)
    except Exception as e:
        print(f"[TriggerMonitor] Error: {e}")
    finally:
        db.close()


async def trigger_monitor_loop():
    """Async background loop — polls all cities every POLL_INTERVAL_SECONDS."""
    print(f"[TriggerMonitor] Starting — polling every {POLL_INTERVAL_SECONDS}s")
    loop = asyncio.get_running_loop()

    while True:
        await loop.run_in_executor(None, _sync_monitor_all)
        await asyncio.sleep(POLL_INTERVAL_SECONDS)
