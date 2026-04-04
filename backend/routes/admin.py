"""Admin routes: platform metrics, fraud summary, capital reserve, force-fire triggers."""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from datetime import datetime, timedelta

from database import get_db, SessionLocal
from models import Worker, Policy, Claim, Payout, TriggerEvent
from ml.forecast_model import get_all_city_forecasts, get_disruption_forecast

router = APIRouter(prefix="/admin", tags=["Admin"])

# Simulated reserve fund per city (Rs.)
RESERVE_FUND = {
    "mumbai": 620000,
    "delhi": 480000,
    "bengaluru": 350000,
    "hyderabad": 290000,
    "chennai": 310000
}


class TriggerFireRequest(BaseModel):
    trigger_type: str     # "rainfall", "heat", "aqi", "flood", "civic"
    city: str
    pincode: str = "400017"


@router.get("/metrics")
def get_admin_metrics(db: Session = Depends(get_db)):
    """Dashboard metrics: active workers, premiums, payouts, loss ratio, fraud summary."""

    week_ago = datetime.utcnow() - timedelta(days=7)

    # Active workers
    active_workers = db.query(Worker).filter(Worker.is_verified == True).count()

    # Premiums collected this week (sum of all active policy premiums)
    total_premiums = db.query(func.sum(Policy.weekly_premium)).filter(
        Policy.status == "active"
    ).scalar() or 0

    # Payouts issued this week
    paid_claims = db.query(Claim).filter(
        Claim.status == "paid",
        Claim.created_at >= week_ago
    ).all()
    total_payouts = sum(c.payout_amount for c in paid_claims)

    # Loss ratio = payouts / premiums
    loss_ratio = (total_payouts / total_premiums * 100) if total_premiums > 0 else 0

    # Claims this week
    all_claims = db.query(Claim).filter(Claim.created_at >= week_ago).all()
    total_claims = len(all_claims)
    auto_approved = len([c for c in all_claims if c.fraud_score < 40 and c.status in ["paid", "approved"]])
    under_review = len([c for c in all_claims if c.status == "processing"])
    rejected = len([c for c in all_claims if c.status == "rejected"])

    # Fraud breakdown
    gps_fraud = db.query(Claim).filter(
        Claim.fraud_score > 70,
        Claim.created_at >= week_ago
    ).count()
    estimated_fraud_prevented = gps_fraud * 350  # avg payout amount

    # Forecasts and capital reserve alerts
    forecasts = get_all_city_forecasts()
    reserve_alerts = []
    for f in forecasts:
        city = f["city"]
        reserve = RESERVE_FUND.get(city, 300000)
        exposure = f["estimated_payout_exposure"]
        if exposure > reserve:
            reserve_alerts.append({
                "city": city,
                "exposure": exposure,
                "reserve": reserve,
                "shortfall": exposure - reserve
            })

    # Recent trigger events
    recent_triggers = db.query(TriggerEvent).order_by(
        TriggerEvent.fired_at.desc()
    ).limit(10).all()

    return {
        "summary": {
            "active_workers": active_workers,
            "premiums_collected": round(total_premiums, 2),
            "payouts_issued": round(total_payouts, 2),
            "loss_ratio": round(loss_ratio, 1)
        },
        "claims": {
            "total": total_claims,
            "auto_approved": auto_approved,
            "under_review": under_review,
            "rejected": rejected,
            "auto_approve_rate": round(auto_approved / total_claims * 100, 1) if total_claims > 0 else 0
        },
        "fraud": {
            "gps_spoofing_detected": gps_fraud,
            "estimated_fraud_prevented": estimated_fraud_prevented,
        },
        "city_forecasts": forecasts,
        "capital_reserve_alerts": reserve_alerts,
        "recent_triggers": [
            {
                "id": t.id,
                "type": t.trigger_type,
                "city": t.city,
                "severity": t.severity,
                "status": t.status,
                "fired_at": t.fired_at.isoformat()
            } for t in recent_triggers
        ]
    }


@router.post("/trigger/fire")
def force_fire_trigger(req: TriggerFireRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Force-fire a specific trigger for demo purposes.
    This bypasses the polling loop and immediately fires claims for the given city/pincode.
    """
    valid_types = ["rainfall", "heat", "aqi", "flood", "civic"]
    if req.trigger_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid trigger type. Choose: {valid_types}")

    from services.trigger_monitor import run_trigger_check

    def fire_in_background():
        bg_db = SessionLocal()
        try:
            run_trigger_check(req.city, req.pincode, bg_db, forced_type=req.trigger_type)
        finally:
            bg_db.close()

    background_tasks.add_task(fire_in_background)

    return {
        "message": f"Trigger '{req.trigger_type}' force-fired for {req.city} ({req.pincode}). Claims processing in background.",
        "trigger_type": req.trigger_type,
        "city": req.city,
        "pincode": req.pincode
    }


@router.get("/triggers")
def get_trigger_events(db: Session = Depends(get_db)):
    """Get all trigger events with status."""
    triggers = db.query(TriggerEvent).order_by(
        TriggerEvent.fired_at.desc()
    ).limit(50).all()

    return {
        "triggers": [
            {
                "id": t.id,
                "type": t.trigger_type,
                "city": t.city,
                "pincode": t.pincode,
                "severity": t.severity,
                "primary_value": t.primary_value,
                "cross_validated": t.cross_validated,
                "status": t.status,
                "fired_at": t.fired_at.isoformat(),
                "resolved_at": t.resolved_at.isoformat() if t.resolved_at else None
            } for t in triggers
        ]
    }


@router.get("/workers")
def list_workers(db: Session = Depends(get_db)):
    """List all registered workers with their policies."""
    workers = db.query(Worker).filter(Worker.is_verified == True).all()
    result = []
    for w in workers:
        policy = db.query(Policy).filter(Policy.worker_id == w.id, Policy.status == "active").first()
        claims_count = db.query(Claim).filter(Claim.worker_id == w.id).count()
        result.append({
            "id": w.id,
            "name": w.name,
            "city": w.city,
            "pincode": w.pincode,
            "platform": w.platform,
            "tier": policy.tier if policy else None,
            "premium": policy.weekly_premium if policy else None,
            "claims_count": claims_count
        })
    return {"workers": result, "total": len(result)}
