"""Runs empirical distribution shift stress tests and generates CATE figures."""

import os
import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier
from src.uncertainty.distribution_shift import DistributionShiftStressTester
from src.causal.heterogeneous_effects import HeterogeneousCausalEstimator

os.makedirs("results/figures", exist_ok=True)
os.makedirs("results/metrics", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

# 1. Load Data & Prepare Splits
df = CiPDataLoader().load_processed_data()
pipeline = ManufacturingFeaturePipeline()
X, y, cols = pipeline.get_feature_matrix(df)

X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.4, random_state=42)
X_calib, X_test, y_calib, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

predictor = ManufacturingPredictor()
models, _ = predictor.train_regression_models(X_train, y_train, X_test, y_test)
best_model = models["super_learner_stacking"]

# 2. Conformal Predictor Calibration (Locally Adaptive)
uq = ManufacturingUncertaintyQuantifier(confidence_level=0.90, adaptive=True)
uq.fit_conformal(best_model, X_calib, y_calib)

# 3. Distribution Shift Stress Test
stress_tester = DistributionShiftStressTester(uq)
shift_results = stress_tester.evaluate_under_covariate_shift(X_test, y_test, wear_threshold=0.65)
print("=== DISTRIBUTION SHIFT RESULTS ===")
print(json.dumps(shift_results, indent=2))

with open("results/metrics/distribution_shift_results.json", "w") as f:
    json.dump(shift_results, f, indent=2)

# Figure 4: Distribution Shift Interval Expansion
fig, ax = plt.subplots(figsize=(8.5, 4.2), dpi=300)
is_shifted = (X_test["tool_wear_index"] > 0.65).values
_, _, _, widths = uq.predict_with_interval(X_test)

ax.scatter(X_test["tool_wear_index"][~is_shifted], widths[~is_shifted], color="#0284c7", alpha=0.7, label="Nominal Operating Regime", s=35)
ax.scatter(X_test["tool_wear_index"][is_shifted], widths[is_shifted], color="#ea580c", alpha=0.85, label="Shifted Regime (Severe Tool Wear > 0.65)", s=45, marker="^")
ax.axvline(0.65, color="#dc2626", linestyle="--", linewidth=1.5, label="Covariate Shift Boundary")
ax.set_xlabel("Cumulative Tool Wear Degradation Index ($W_{\\text{tool}}$)", fontsize=11)
ax.set_ylabel("90% Conformal Prediction Interval Width ($2q$)", fontsize=11)
ax.set_title("Conformal Prediction Interval Expansion Under Manufacturing Operational Drift", fontsize=12, fontweight="bold")
ax.legend(loc="upper left")
plt.tight_layout()
plt.savefig("results/figures/04_distribution_shift_interval_expansion.png")
plt.close()

# 4. Heterogeneous Causal Effects (CATE)
cate_estimator = HeterogeneousCausalEstimator()
df_cate = cate_estimator.fit_dml_cate(df, treatment_col="milling_feed_rate", outcome_col="quality_score")

# Figure 5: CATE vs Tool Wear Index
fig, ax = plt.subplots(figsize=(8.5, 4.2), dpi=300)
sc = ax.scatter(df_cate["tool_wear_index"], df_cate["estimated_CATE"], c=df_cate["milling_cut_temp"], cmap="plasma", alpha=0.8, s=40)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Cutting Temperature (°C)", fontsize=10)
ax.axhline(0, color="gray", linestyle=":", linewidth=1)
ax.set_xlabel("Tool Wear Degradation Index ($W_{\\text{tool}}$)", fontsize=11)
ax.set_ylabel("Conditional Treatment Effect $\\tau(x)$ (Quality pts / mm/min)", fontsize=11)
ax.set_title("Heterogeneous Treatment Effect of Feed Rate Across Tool Wear States", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("results/figures/05_heterogeneous_causal_treatment_effects.png")
plt.close()

print("Figures 04 and 05 generated successfully!")
