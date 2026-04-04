"""Claims routes: view worker's claims, dispute a claim, wallet balance, and withdraw."""

import uuid
import random
import string
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from datetime import datetime, timedelta

from database import get_db
from models import Claim, Policy, TriggerEvent, Payout, Worker

router = APIRouter(prefix="/claims", tags=["Claims"])


class DisputeRequest(BaseModel):
    reason: str


@router.get("/worker/{worker_id}")
def get_worker_claims(worker_id: int, db: Session = Depends(get_db)):
    """Get all claims for a worker, newest first."""
    claims = db.query(Claim).filter(
        Claim.worker_id == worker_id
    ).order_by(desc(Claim.created_at)).all()

    result = []
    for claim in claims:
        trigger = db.query(TriggerEvent).filter(TriggerEvent.id == claim.trigger_event_id).first()
        payout = db.query(Payout).filter(Payout.claim_id == claim.id).first()

        result.append({
            "id": claim.id,
            "claim_number": claim.claim_number,
            "status": claim.status,
            "trigger_type": trigger.trigger_type if trigger else "unknown",
            "trigger_city": trigger.city if trigger else "unknown",
            "hours_lost": claim.hours_lost,
            "payout_amount": claim.payout_amount,
            "fraud_score": claim.fraud_score,
            "created_at": claim.created_at.isoformat(),
            "resolved_at": claim.resolved_at.isoformat() if claim.resolved_at else None,
            "payout_status": payout.status if payout else None,
            "razorpay_id": payout.razorpay_payment_id if payout else None
        })

    return {"claims": result, "total": len(result)}


@router.get("/{claim_id}")
def get_claim(claim_id: int, db: Session = Depends(get_db)):
    """Get a single claim with full details."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found.")

    trigger = db.query(TriggerEvent).filter(TriggerEvent.id == claim.trigger_event_id).first()
    payout = db.query(Payout).filter(Payout.claim_id == claim.id).first()

    return {
        "id": claim.id,
        "claim_number": claim.claim_number,
        "status": claim.status,
        "hours_lost": claim.hours_lost,
        "payout_amount": claim.payout_amount,
        "fraud_score": claim.fraud_score,
        "fraud_route": "auto_approve" if claim.fraud_score < 40 else ("silent_review" if claim.fraud_score < 70 else "human_queue"),
        "dispute_reason": claim.dispute_reason,
        "created_at": claim.created_at.isoformat(),
        "trigger": {
            "type": trigger.trigger_type if trigger else None,
            "city": trigger.city if trigger else None,
            "severity": trigger.severity if trigger else None,
            "fired_at": trigger.fired_at.isoformat() if trigger else None
        },
        "payout": {
            "status": payout.status if payout else None,
            "amount": payout.amount if payout else None,
            "completed_at": payout.completed_at.isoformat() if payout and payout.completed_at else None
        }
    }


@router.post("/{claim_id}/dispute")
def dispute_claim(claim_id: int, req: DisputeRequest, db: Session = Depends(get_db)):
    """Worker disputes a payout amount. Flags for human review."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found.")

    if claim.status not in ["paid", "approved"]:
        raise HTTPException(status_code=400, detail="Only paid or approved claims can be disputed.")

    claim.status = "disputed"
    claim.dispute_reason = req.reason
    db.commit()

    return {
        "message": "Dispute received. Our team will review within 4 hours and contact you on WhatsApp.",
        "claim_id": claim_id,
        "status": "disputed"
    }


# ─── Wallet ────────────────────────────────────────────────────────────────────

@router.get("/wallet/{worker_id}")
def get_wallet(worker_id: int, db: Session = Depends(get_db)):
    """
    Returns the worker's ClaimPulse wallet:
    - total_paid: all payouts already processed to their UPI
    - this_week_paid: payouts received this calendar week
    - weekly_cap: max payout they can receive per week (from their tier)
    - withdrawable: amount available to withdraw right now
    - available_next_week: remaining headroom under the weekly cap
    """
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found.")

    policy = db.query(Policy).filter(
        Policy.worker_id == worker_id,
        Policy.status.in_(["active", "paused"])
    ).first()

    weekly_cap = policy.weekly_cap if policy else 0

    # Get this week's paid claims (Monday to now)
    now = datetime.utcnow()
    week_start = now - timedelta(days=now.weekday())
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    paid_claims = db.query(Claim).filter(
        Claim.worker_id == worker_id,
        Claim.status == "paid",
    ).all()

    total_paid = sum(c.payout_amount for c in paid_claims)
    this_week_paid = sum(
        c.payout_amount for c in paid_claims
        if c.created_at and c.created_at >= week_start
    )

    withdrawable = max(0, weekly_cap - this_week_paid)

    # Pending claims (will be paid soon)
    pending_claims = db.query(Claim).filter(
        Claim.worker_id == worker_id,
        Claim.status.in_(["processing", "approved"])
    ).all()
    pending_amount = sum(c.payout_amount for c in pending_claims)

    return {
        "worker_id": worker_id,
        "upi_id": worker.upi_id,
        "weekly_cap": weekly_cap,
        "this_week_paid": round(this_week_paid, 2),
        "withdrawable": round(withdrawable, 2),
        "pending_amount": round(pending_amount, 2),
        "total_paid_all_time": round(total_paid, 2),
        "week_start": week_start.isoformat(),
        "tier": policy.tier if policy else None
    }


class WithdrawRequest(BaseModel):
    amount: float


@router.post("/wallet/{worker_id}/withdraw")
def withdraw_balance(worker_id: int, req: WithdrawRequest, db: Session = Depends(get_db)):
    """
    Worker requests a withdrawal of the available payout balance to their UPI.
    Validates against weekly cap. Simulates the Razorpay UPI payout.
    """
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found.")

    wallet = get_wallet(worker_id, db)

    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Withdrawal amount must be positive.")

    if req.amount > wallet["withdrawable"]:
        raise HTTPException(
            status_code=400,
            detail=f"Amount ₹{req.amount:.0f} exceeds available withdrawable balance ₹{wallet['withdrawable']:.0f} this week."
        )

    # Simulate Razorpay Payout — in production this calls Razorpay Payouts API
    razorpay_id = "pout_" + "".join(random.choices(string.ascii_letters + string.digits, k=16))

    return {
        "message": f"₹{req.amount:.0f} transferred to {worker.upi_id} successfully.",
        "razorpay_payout_id": razorpay_id,
        "amount": req.amount,
        "upi_id": worker.upi_id,
        "status": "completed",
        "estimated_arrival": "Instant (UPI)",
        "remaining_withdrawable": round(wallet["withdrawable"] - req.amount, 2)
    }
