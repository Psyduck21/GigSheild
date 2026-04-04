from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Worker(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    partner_id = Column(String, nullable=False)       # Zomato / Swiggy partner ID
    platform = Column(String, nullable=False)         # "zomato", "swiggy", "both"
    pincode = Column(String, nullable=False)
    city = Column(String, nullable=False)
    upi_id = Column(String, nullable=False)
    dual_platform = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    password_hash = Column(String, nullable=True)     # For auth
    otp = Column(String, nullable=True)               # temp OTP storage
    created_at = Column(DateTime, default=datetime.utcnow)

    policies = relationship("Policy", back_populates="worker")
    claims = relationship("Claim", back_populates="worker")
    notifications = relationship("Notification", back_populates="worker")


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    tier = Column(String, nullable=False)             # "starter", "shield", "shield_pro"
    status = Column(String, default="active")         # "active", "paused", "expired"
    weekly_premium = Column(Float, nullable=False)
    weekly_cap = Column(Float, nullable=False)        # max payout per week
    start_date = Column(DateTime, default=datetime.utcnow)
    next_debit_date = Column(DateTime, nullable=True)
    premium_multiplier = Column(Float, default=1.0)
    policy_number = Column(String, unique=True, nullable=False)

    worker = relationship("Worker", back_populates="policies")
    claims = relationship("Claim", back_populates="policy")


class TriggerEvent(Base):
    __tablename__ = "trigger_events"

    id = Column(Integer, primary_key=True, index=True)
    trigger_type = Column(String, nullable=False)     # "rainfall","heat","aqi","flood","civic"
    city = Column(String, nullable=False)
    pincode = Column(String, nullable=True)
    severity = Column(String, default="moderate")     # "moderate", "severe", "extreme"
    primary_value = Column(Float, nullable=True)      # e.g. mm of rain, temp, AQI reading
    cross_validated = Column(Boolean, default=False)
    status = Column(String, default="active")         # "active", "resolved"
    fired_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    details = Column(Text, nullable=True)             # JSON with full signal data

    claims = relationship("Claim", back_populates="trigger_event")


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    trigger_event_id = Column(Integer, ForeignKey("trigger_events.id"), nullable=False)
    claim_number = Column(String, unique=True, nullable=False)
    hours_lost = Column(Float, nullable=False)
    payout_amount = Column(Float, nullable=False)
    fraud_score = Column(Float, default=0.0)
    status = Column(String, default="processing")     # "processing","approved","rejected","disputed","paid"
    dispute_reason = Column(Text, nullable=True)
    idempotency_key = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    worker = relationship("Worker", back_populates="claims")
    policy = relationship("Policy", back_populates="claims")
    trigger_event = relationship("TriggerEvent", back_populates="claims")
    payout = relationship("Payout", back_populates="claim", uselist=False)


class Payout(Base):
    __tablename__ = "payouts"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=False)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    amount = Column(Float, nullable=False)
    upi_id = Column(String, nullable=False)
    razorpay_payment_id = Column(String, nullable=True)  # mock payment ID
    status = Column(String, default="pending")        # "pending","completed","failed","retrying"
    initiated_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    retry_count = Column(Integer, default=0)

    claim = relationship("Claim", back_populates="payout")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    channel = Column(String, default="whatsapp")      # "whatsapp", "sms"
    message = Column(Text, nullable=False)
    notification_type = Column(String, nullable=False) # "trigger_alert","payout_confirm","premium_debit","risk_nudge"
    sent_at = Column(DateTime, default=datetime.utcnow)
    is_read = Column(Boolean, default=False)

    worker = relationship("Worker", back_populates="notifications")
