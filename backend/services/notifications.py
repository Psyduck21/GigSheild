"""
Mock WhatsApp / SMS notification service.
Stores notifications in DB and prints to console.
In production: WhatsApp Business API (Cloud API) or Twilio SMS.
"""

from datetime import datetime
from sqlalchemy.orm import Session
from models import Notification


def send_whatsapp(
    worker_id: int,
    message: str,
    notification_type: str,
    db: Session
) -> Notification:
    """Store a WhatsApp notification in the DB and print it."""

    notification = Notification(
        worker_id=worker_id,
        channel="whatsapp",
        message=message,
        notification_type=notification_type,
        sent_at=datetime.utcnow(),
        is_read=False
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    # Console output simulates sending
    print(f"\n📱 WhatsApp → Worker #{worker_id}")
    print(f"   {message}\n")

    return notification


def notify_trigger_activated(worker_id: int, trigger_type: str, zone: str, db: Session):
    trigger_names = {
        "rainfall": "Heavy Rain",
        "heat": "Extreme Heat",
        "aqi": "Severe Air Quality",
        "flood": "Flooding / Waterlogging",
        "civic": "Civic Disruption / Platform Outage"
    }
    trigger_label = trigger_names.get(trigger_type, trigger_type.title())

    message = (
        f"🛡️ ClaimPulse Alert\n"
        f"{trigger_label} detected in your zone ({zone}).\n"
        f"Your coverage is now active. No action required from you.\n"
        f"We are monitoring your earnings window automatically."
    )
    return send_whatsapp(worker_id, message, "trigger_alert", db)


def notify_payout_processed(
    worker_id: int,
    amount: float,
    trigger_type: str,
    hours_lost: float,
    policy_number: str,
    weekly_cap: float,
    db: Session
):
    trigger_names = {
        "rainfall": "Heavy Rain",
        "heat": "Extreme Heat",
        "aqi": "AQI Alert",
        "flood": "Flooding",
        "civic": "Civic Disruption"
    }
    event_label = trigger_names.get(trigger_type, trigger_type.title())

    message = (
        f"✅ Payout Processed: Rs.{amount:.0f} will be credited to your UPI within 2 hours.\n"
        f"Policy #{policy_number} | Event: {event_label} | Duration: {hours_lost}hrs\n"
        f"Coverage used: Rs.{amount:.0f} of Rs.{weekly_cap:.0f} weekly cap.\n"
        f"To dispute this amount, reply DISPUTE."
    )
    return send_whatsapp(worker_id, message, "payout_confirm", db)


def notify_premium_debited(worker_id: int, amount: float, week_label: str, db: Session):
    message = (
        f"💰 Premium Deducted: Rs.{amount:.0f} debited for coverage this week ({week_label}).\n"
        f"Your ClaimPulse coverage is active. Stay safe out there! 🙏"
    )
    return send_whatsapp(worker_id, message, "premium_debit", db)


def notify_risk_nudge(worker_id: int, city: str, probability: float, db: Session):
    message = (
        f"⚠️ Risk Alert for next week — {city.title()}: {probability:.0f}% disruption probability.\n"
        f"Consider upgrading your coverage tier for better protection.\n"
        f"Reply UPGRADE to see options or open ClaimPulse to compare plans."
    )
    return send_whatsapp(worker_id, message, "risk_nudge", db)


def notify_claim_under_review(worker_id: int, db: Session):
    message = (
        f"🔍 We're running a quick check on your coverage activation.\n"
        f"You'll hear from us in 4 hours. If you have questions, reply HELP.\n"
        f"Note: If we don't resolve within 4 hours, your claim auto-approves with a goodwill bonus."
    )
    return send_whatsapp(worker_id, message, "claim_review", db)
