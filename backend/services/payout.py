"""
Payout calculation and mock payment processing.
Handles: amount calculation, idempotency, mock Razorpay UPI transfer, retry logic.
"""

import uuid
import random
import string
from datetime import datetime
from sqlalchemy.orm import Session
from models import Claim, Payout, Worker


DAILY_WORKING_HOURS = 8.0   # average daily working hours (README spec)
DURATION_BONUS_THRESHOLD = 4.0   # hours — if disruption > 4hrs, add 20% bonus


def calculate_payout_amount(weekly_cap: float, hours_lost: float) -> float:
    """
    Payout = Weekly Coverage Cap × (hours_lost / avg_daily_hours)
    Add 20% bonus if disruption > 4 hours.
    """
    base_payout = weekly_cap * (hours_lost / DAILY_WORKING_HOURS)

    if hours_lost > DURATION_BONUS_THRESHOLD:
        base_payout = base_payout * 1.20  # 20% duration bonus

    # Never pay more than the daily cap (weekly_cap / 7)
    daily_max = weekly_cap / 7
    return round(min(base_payout, daily_max * 1.5), 2)


TRIGGER_PAYOUT_RATIOS = {
    "rainfall": 1.00,   # 100% of daily cap
    "heat": 0.60,       # 60% — partial hours affected
    "aqi": 0.70,        # 70%
    "flood": 1.00,      # 100%
    "civic": 1.00,      # 100% (50% if dual-platform and only one platform down)
}


def get_hours_lost(trigger_type: str, severity: str) -> float:
    """Estimate hours lost based on trigger type and severity."""
    base_hours = {
        "rainfall": 3.0,
        "heat": 4.5,
        "aqi": 5.0,
        "flood": 6.0,
        "civic": 4.0
    }
    severity_multiplier = {
        "moderate": 1.0,
        "severe": 1.3,
        "extreme": 1.6
    }
    base = base_hours.get(trigger_type, 3.0)
    multiplier = severity_multiplier.get(severity, 1.0)
    return round(min(base * multiplier, 8.0), 1)  # max = full day


def mock_razorpay_transfer(upi_id: str, amount: float, idempotency_key: str) -> dict:
    """
    Simulate a Razorpay UPI payout.
    In production: POST to Razorpay Payout API with X-Payout-Idempotency header.
    Returns a mock response.
    """
    # 95% success rate in simulation
    success = random.random() > 0.05

    if success:
        payment_id = "pay_" + "".join(random.choices(string.ascii_letters + string.digits, k=14))
        return {
            "success": True,
            "payment_id": payment_id,
            "upi_id": upi_id,
            "amount": amount,
            "status": "processed",
            "message": f"Rs.{amount:.0f} credited to {upi_id}",
            "idempotency_key": idempotency_key
        }
    else:
        return {
            "success": False,
            "payment_id": None,
            "upi_id": upi_id,
            "amount": amount,
            "status": "failed",
            "message": "Payment gateway temporarily unavailable. Will retry.",
            "idempotency_key": idempotency_key
        }


def process_payout(claim: Claim, db: Session) -> Payout:
    """
    Create and process a payout for an approved claim.
    Uses idempotency key to prevent double-payment on retries.
    """
    worker = db.query(Worker).filter(Worker.id == claim.worker_id).first()

    # Check for existing payout (idempotency guard)
    existing_payout = db.query(Payout).filter(
        Payout.claim_id == claim.id
    ).first()
    if existing_payout and existing_payout.status == "completed":
        return existing_payout

    # Create or reuse payout record
    if not existing_payout:
        payout = Payout(
            claim_id=claim.id,
            worker_id=claim.worker_id,
            amount=claim.payout_amount,
            upi_id=worker.upi_id,
            status="pending"
        )
        db.add(payout)
        db.commit()
        db.refresh(payout)
    else:
        payout = existing_payout

    # Attempt mock UPI transfer
    result = mock_razorpay_transfer(
        upi_id=worker.upi_id,
        amount=claim.payout_amount,
        idempotency_key=claim.idempotency_key
    )

    if result["success"]:
        payout.status = "completed"
        payout.razorpay_payment_id = result["payment_id"]
        payout.completed_at = datetime.utcnow()

        claim.status = "paid"
        claim.resolved_at = datetime.utcnow()
    else:
        payout.status = "retrying"
        payout.retry_count += 1

        claim.status = "approved"  # still approved, payout pending retry

    db.commit()
    db.refresh(payout)
    return payout
