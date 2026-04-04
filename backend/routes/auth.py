"""Authentication routes: registration, OTP verification, worker profile."""

import random
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import Worker, Policy
from ml.premium_model import calculate_premium
from services.notifications import notify_premium_debited

router = APIRouter(tags=["Auth"])


class RegisterRequest(BaseModel):
    phone: str
    password: str
    name: str
    partner_id: str
    platform: str         # "zomato", "swiggy", "both"
    pincode: str
    city: str
    upi_id: str
    dual_platform: bool
    tier: str             # "starter", "shield", "shield_pro"


class OTPRequest(BaseModel):
    phone: str
    otp: str


@router.post("/register")
def register_worker(req: RegisterRequest, db: Session = Depends(get_db)):
    """Step 1 of registration. Generates an OTP and saves worker details."""

    # Check for existing worker
    existing = db.query(Worker).filter(Worker.phone == req.phone).first()
    if existing and existing.is_verified:
        raise HTTPException(status_code=400, detail="Phone number already registered.")

    # Generate mock OTP (always 123456 for demo purposes)
    otp = "123456"
    import hashlib
    pwd_hash = hashlib.sha256(req.password.encode()).hexdigest()

    if existing:
        # Update unverified worker
        existing.name = req.name
        existing.password_hash = pwd_hash
        existing.partner_id = req.partner_id
        existing.platform = req.platform
        existing.pincode = req.pincode
        existing.city = req.city.lower()
        existing.upi_id = req.upi_id
        existing.dual_platform = req.dual_platform
        existing.otp = otp
        db.commit()
        worker = existing
    else:
        worker = Worker(
            phone=req.phone,
            password_hash=pwd_hash,
            name=req.name,
            partner_id=req.partner_id,
            platform=req.platform,
            pincode=req.pincode,
            city=req.city.lower(),
            upi_id=req.upi_id,
            dual_platform=req.dual_platform,
            otp=otp,
            is_verified=False
        )
        db.add(worker)
        db.commit()
        db.refresh(worker)

    # Store tier preference temporarily in OTP field (hack for demo simplicity)
    worker.otp = f"{otp}:{req.tier}"
    db.commit()

    print(f"[Auth] OTP for {req.phone}: {otp} (always 123456 in demo)")

    return {
        "message": "OTP sent to your WhatsApp number.",
        "worker_id": worker.id,
        "otp_hint": "Use 123456 for this demo"
    }


@router.post("/verify-otp")
def verify_otp(req: OTPRequest, db: Session = Depends(get_db)):
    """Step 2: Verify OTP and activate the worker's first policy."""

    worker = db.query(Worker).filter(Worker.phone == req.phone).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found. Please register first.")

    stored = worker.otp or ""
    parts = stored.split(":")
    stored_otp = parts[0]
    tier = parts[1] if len(parts) > 1 else "shield"

    if req.otp != stored_otp:
        raise HTTPException(status_code=400, detail="Invalid OTP. Please try again.")

    worker.is_verified = True
    worker.otp = None
    db.commit()

    # Create initial policy
    pricing = calculate_premium(
        tier=tier,
        pincode=worker.pincode,
        city=worker.city,
        dual_platform=worker.dual_platform
    )

    import uuid
    policy_number = f"GS-{worker.id:04d}-{datetime.utcnow().strftime('%y%m%d')}"

    # Check if a policy already exists
    existing_policy = db.query(Policy).filter(Policy.worker_id == worker.id).first()
    if not existing_policy:
        policy = Policy(
            worker_id=worker.id,
            tier=tier,
            status="active",
            weekly_premium=pricing["final_premium"],
            weekly_cap=pricing["weekly_cap"],
            policy_number=policy_number,
            premium_multiplier=pricing["waterlogging_score"]
        )
        db.add(policy)
        db.commit()
        db.refresh(policy)

        # Welcome + first premium debit notification
        notify_premium_debited(worker.id, pricing["final_premium"], "Week 1", db)
    else:
        policy = existing_policy

    return {
        "message": "Welcome to ClaimPulse! Your coverage is now active.",
        "worker": {
            "id": worker.id,
            "name": worker.name,
            "phone": worker.phone,
            "city": worker.city,
            "pincode": worker.pincode
        },
        "policy": {
            "id": policy.id,
            "tier": policy.tier,
            "policy_number": policy.policy_number,
            "status": policy.status,
            "weekly_premium": policy.weekly_premium,
            "weekly_cap": policy.weekly_cap
        },
        "pricing_breakdown": pricing
    }

class LoginRequest(BaseModel):
    phone_or_username: str
    password: str
    role: str # "worker" or "admin"

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate worker or admin and return basic token info"""
    import hashlib
    pwd_hash = hashlib.sha256(req.password.encode()).hexdigest()
    
    if req.role == "admin":
        from models import Admin
        admin = db.query(Admin).filter_by(username=req.phone_or_username).first()
        if not admin or admin.password_hash != pwd_hash:
            raise HTTPException(status_code=401, detail="Invalid admin credentials")
        return {"id": admin.id, "role": "admin", "name": admin.username}
    else:
        worker = db.query(Worker).filter_by(phone=req.phone_or_username).first()
        print(worker)
        if not worker or worker.password_hash != pwd_hash:
            raise HTTPException(status_code=401, detail="Invalid phone or password")
        if not worker.is_verified:
            raise HTTPException(status_code=403, detail="Phone number not verified")
        return {"id": worker.id, "role": "worker", "name": worker.name}


@router.get("/worker/{worker_id}")
def get_worker(worker_id: int, db: Session = Depends(get_db)):
    """Get worker profile with active policy and recent stats."""

    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found.")

    policy = db.query(Policy).filter(
        Policy.worker_id == worker_id,
        Policy.status == "active"
    ).first()

    from models import Claim, Payout, Notification
    # Sum of paid payouts this week
    from datetime import timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    paid_claims = db.query(Claim).filter(
        Claim.worker_id == worker_id,
        Claim.status == "paid",
        Claim.created_at >= week_ago
    ).all()

    total_protected = sum(c.payout_amount for c in paid_claims)
    events_covered = len(paid_claims)

    notifications = db.query(Notification).filter(
        Notification.worker_id == worker_id
    ).order_by(Notification.sent_at.desc()).limit(10).all()

    return {
        "worker": {
            "id": worker.id,
            "name": worker.name,
            "phone": worker.phone,
            "city": worker.city,
            "pincode": worker.pincode,
            "platform": worker.platform,
            "dual_platform": worker.dual_platform,
            "upi_id": worker.upi_id
        },
        "policy": {
            "id": policy.id if policy else None,
            "tier": policy.tier if policy else None,
            "policy_number": policy.policy_number if policy else None,
            "status": policy.status if policy else "no_policy",
            "weekly_premium": policy.weekly_premium if policy else 0,
            "weekly_cap": policy.weekly_cap if policy else 0
        },
        "this_week": {
            "income_protected": total_protected,
            "events_covered": events_covered,
            "estimated_earnings": 5840  # mock earnings (from partner platform API in production)
        },
        "notifications": [
            {
                "id": n.id,
                "message": n.message,
                "type": n.notification_type,
                "sent_at": n.sent_at.isoformat(),
                "is_read": n.is_read
            } for n in notifications
        ]
    }
