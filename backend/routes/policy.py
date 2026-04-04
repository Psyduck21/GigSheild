"""Policy management routes: view, pause, resume, upgrade."""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from database import get_db
from models import Policy, Worker
from ml.premium_model import calculate_premium

router = APIRouter(prefix="/policy", tags=["Policy"])


class UpgradeRequest(BaseModel):
    new_tier: str


@router.get("/{policy_id}")
def get_policy(policy_id: int, db: Session = Depends(get_db)):
    """Get a policy by ID with full details."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found.")
    worker = db.query(Worker).filter(Worker.id == policy.worker_id).first()

    return {
        "id": policy.id,
        "policy_number": policy.policy_number,
        "tier": policy.tier,
        "status": policy.status,
        "weekly_premium": policy.weekly_premium,
        "weekly_cap": policy.weekly_cap,
        "start_date": policy.start_date.isoformat(),
        "worker": {
            "name": worker.name,
            "city": worker.city,
            "pincode": worker.pincode
        }
    }


@router.get("/worker/{worker_id}")
def get_worker_policy(worker_id: int, db: Session = Depends(get_db)):
    """Get a worker's active policy."""
    policy = db.query(Policy).filter(
        Policy.worker_id == worker_id,
        Policy.status == "active"
    ).first()
    if not policy:
        policy = db.query(Policy).filter(Policy.worker_id == worker_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="No policy found for this worker.")

    return {
        "id": policy.id,
        "policy_number": policy.policy_number,
        "tier": policy.tier,
        "status": policy.status,
        "weekly_premium": policy.weekly_premium,
        "weekly_cap": policy.weekly_cap,
        "start_date": policy.start_date.isoformat()
    }


@router.put("/{policy_id}/pause")
def pause_policy(policy_id: int, db: Session = Depends(get_db)):
    """Pause coverage for a week — single tap, no cancellation needed."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found.")
    if policy.status == "paused":
        raise HTTPException(status_code=400, detail="Policy is already paused.")

    policy.status = "paused"
    db.commit()

    return {"message": "Coverage paused for this week. It resumes automatically next Monday.", "status": "paused"}


@router.put("/{policy_id}/resume")
def resume_policy(policy_id: int, db: Session = Depends(get_db)):
    """Resume a paused policy."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found.")

    policy.status = "active"
    db.commit()

    return {"message": "Coverage resumed. You're protected again.", "status": "active"}


@router.put("/{policy_id}/upgrade")
def upgrade_policy(policy_id: int, req: UpgradeRequest, db: Session = Depends(get_db)):
    """Upgrade a policy to a higher tier."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found.")

    worker = db.query(Worker).filter(Worker.id == policy.worker_id).first()

    # Recalculate premium for new tier
    pricing = calculate_premium(
        tier=req.new_tier,
        pincode=worker.pincode,
        city=worker.city,
        dual_platform=worker.dual_platform
    )

    old_tier = policy.tier
    policy.tier = req.new_tier
    policy.weekly_premium = pricing["final_premium"]
    policy.weekly_cap = pricing["weekly_cap"]
    db.commit()

    return {
        "message": f"Plan upgraded from {old_tier} → {req.new_tier}. New premium: Rs.{pricing['final_premium']}/week",
        "new_tier": req.new_tier,
        "new_premium": pricing["final_premium"],
        "new_cap": pricing["weekly_cap"]
    }
