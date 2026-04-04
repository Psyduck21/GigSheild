"""
Fraud detection using:
1. Rule-based pre-filter (fast, catches obvious fraud)
2. sklearn Isolation Forest (anomaly scoring on multi-signal features)

Output: fraud_score (0–100)
  < 40  → auto-approve
  40–70 → silent review
  > 70  → human queue
"""

import numpy as np
from sklearn.ensemble import IsolationForest


import os
import pandas as pd

# --- Train Isolation Forest on historical training data ---
# This runs once at import time. Loads 5000 realistic historical worker telemetry rows.
# Normal behavior is learned; anomalies (spoofing, stationary) are flagged as fraud.
csv_path = os.path.join(os.path.dirname(__file__), "fraud_training_data.csv")

try:
    _training_df = pd.read_csv(csv_path)
    # The Isolation Forest doesn't need column names, just the feature matrix
    _training_data = _training_df.values
except FileNotFoundError:
    print(f"⚠️ Warning: {csv_path} not found. Fallback to random data for testing.")
    _training_data = np.random.uniform(0, 1, (100, 6))

_model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
_model.fit(_training_data)


def score_claim(
    gps_variance: float,          # 0–1+, higher = more natural (good sign)
    tower_match: bool,            # GPS pin vs. cell tower match
    accelerometer_status: str,    # "active", "stationary", "inconsistent"
    peer_inactivity_ratio: float, # 0–1, fraction of nearby workers also stopped
    temporal_cluster_score: float,# 0–1, how tightly this groups with other claims
    social_proximity: float       # 0–1, social graph link to other claimants
) -> dict:
    """
    Returns a fraud score 0–100 and routing decision.
    Higher score = more suspicious.
    """

    # Map accelerometer status to numeric
    accel_map = {"active": 1, "inconsistent": 0.5, "stationary": 0}
    accel_numeric = accel_map.get(accelerometer_status, 0.5)
    tower_numeric = 1 if tower_match else 0

    features = np.array([[
        gps_variance,
        tower_numeric,
        accel_numeric,
        peer_inactivity_ratio,
        temporal_cluster_score,
        social_proximity
    ]])

    # Isolation Forest returns -1 (anomaly) to near +1 (normal)
    # decision_function gives a continuous score
    raw_score = _model.decision_function(features)[0]  # more negative = more anomalous

    # Normalize to 0–100 fraud scale
    # raw_score is typically in range [-0.5, 0.5]
    # We invert and scale so higher = more fraud
    normalized = max(0, min(100, int((0.3 - raw_score) * 200)))

    # ----- Rule-based boosts (applied on top of model score) -----

    # GPS variance too low or too perfect — spoofing tool artifact
    if gps_variance < 0.02:
        normalized = min(100, normalized + 30)

    # No tower match is a strong fraud signal
    if not tower_match:
        normalized = min(100, normalized + 25)

    # Device is stationary — shouldn't happen during heavy rain disruption
    if accelerometer_status == "stationary":
        normalized = min(100, normalized + 15)

    # Very few peers stopped — worker is an outlier in their zone
    if peer_inactivity_ratio < 0.2:
        normalized = min(100, normalized + 20)

    # Tight temporal cluster — coordinated filing pattern
    if temporal_cluster_score > 0.7:
        normalized = min(100, normalized + 20)

    # Strong social graph linkage — potential syndicate
    if social_proximity > 0.6:
        normalized = min(100, normalized + 15)

    # ----- Routing decision -----
    if normalized < 40:
        route = "auto_approve"
        action = "Claim automatically approved. Payout initiating."
    elif normalized < 70:
        route = "silent_review"
        action = "Running background verification. Expect approval within 30 minutes."
    else:
        route = "human_queue"
        action = "Quick verification in progress. You'll hear from us in 4 hours."

    return {
        "fraud_score": normalized,
        "route": route,
        "action_message": action,
        "signals": {
            "gps_variance": gps_variance,
            "tower_match": tower_match,
            "accelerometer": accelerometer_status,
            "peer_inactivity_ratio": peer_inactivity_ratio,
            "temporal_cluster": temporal_cluster_score,
            "social_proximity": social_proximity
        }
    }


def quick_rule_check(worker_id: int, pincode: str, trigger_event_id: int, db) -> dict:
    """
    Fast rule-based pre-filter before running the Isolation Forest.
    Returns {"pass": True/False, "reason": "..."}
    """
    from models import Claim, TriggerEvent

    # Rule 1 — Duplicate claim for same event
    existing = db.query(Claim).filter(
        Claim.worker_id == worker_id,
        Claim.trigger_event_id == trigger_event_id
    ).first()
    if existing:
        return {"pass": False, "reason": "Duplicate claim for the same trigger event."}

    # Rule 2 — More than 4 claims in last 7 days (threshold gaming)
    from datetime import datetime, timedelta
    one_week_ago = datetime.utcnow() - timedelta(days=7)
    recent_count = db.query(Claim).filter(
        Claim.worker_id == worker_id,
        Claim.created_at >= one_week_ago
    ).count()
    if recent_count >= 4:
        return {"pass": False, "reason": "Exceeded maximum claims per week (possible threshold gaming)."}

    return {"pass": True, "reason": "Pre-filter passed."}
