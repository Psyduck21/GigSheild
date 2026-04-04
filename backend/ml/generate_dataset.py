"""
Generate a realistic historical dataset of food delivery worker telemetry.
This outputs 'fraud_training_data.csv' to be used by the Isolation Forest model.
Run this script once to generate the dataset.
"""

import pandas as pd
import numpy as np

def generate_telemetry_data(n_samples=5000):
    print(f"Generating {n_samples} rows of realistic worker telemetry...")
    rng = np.random.RandomState(42)
    
    # Generate bulk of normal, honest behavior (95%)
    n_normal = int(n_samples * 0.95)
    
    # Normal behavior profiles
    gps_variance_normal = rng.uniform(0.05, 0.6, n_normal)      # natural GPS drift
    tower_match_normal = rng.choice([1, 1, 1, 0], n_normal)     # mostly matches
    accel_active_normal = rng.choice([1, 1, 0.5], n_normal)     # moving or inconsistent
    peer_ratio_normal = rng.uniform(0.5, 1.0, n_normal)         # peers also quiet
    temporal_cluster_normal = rng.uniform(0.0, 0.3, n_normal)   # normal spread
    social_proximity_normal = rng.uniform(0.0, 0.2, n_normal)   # low linkage
    
    normal_df = pd.DataFrame({
        "gps_variance": gps_variance_normal,
        "tower_match": tower_match_normal,
        "accelerometer_numeric": accel_active_normal,
        "peer_inactivity_ratio": peer_ratio_normal,
        "temporal_cluster_score": temporal_cluster_normal,
        "social_proximity": social_proximity_normal,
        "is_fraud": 0
    })
    
    # Generate fraudulent behavior (5%)
    n_fraud = n_samples - n_normal
    
    # Fraud profiles: spoofed GPS (perfect 0 drift), no tower match, stationary accel
    gps_variance_fraud = rng.choice([0.0, 0.01, 0.8, 0.9], n_fraud)  # impossible perfection or extreme jumping
    tower_match_fraud = rng.choice([0, 0, 1], n_fraud)              # often mismatched
    accel_active_fraud = rng.choice([0, 0, 0.5], n_fraud)           # typically stationary while claiming to move
    peer_ratio_fraud = rng.uniform(0.0, 0.3, n_fraud)               # outlier in their zone
    temporal_cluster_fraud = rng.uniform(0.7, 1.0, n_fraud)         # high coordination
    social_proximity_fraud = rng.uniform(0.6, 1.0, n_fraud)         # dense social linkage
    
    fraud_df = pd.DataFrame({
        "gps_variance": gps_variance_fraud,
        "tower_match": tower_match_fraud,
        "accelerometer_numeric": accel_active_fraud,
        "peer_inactivity_ratio": peer_ratio_fraud,
        "temporal_cluster_score": temporal_cluster_fraud,
        "social_proximity": social_proximity_fraud,
        "is_fraud": 1
    })
    
    # Combine and shuffle
    df = pd.concat([normal_df, fraud_df])
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

if __name__ == "__main__":
    import os
    # Save the file in the same directory as this script
    output_path = os.path.join(os.path.dirname(__file__), "fraud_training_data.csv")
    df = generate_telemetry_data()
    # Save without the fraud label, since Isolation Forest is unsupervised and trains on normal data + anomalies
    df_training = df.drop(columns=["is_fraud"])
    df_training.to_csv(output_path, index=False)
    print(f"✅ Successfully saved dataset to: {output_path}")
    print(f"Dataset preview:\n{df_training.head()}")
