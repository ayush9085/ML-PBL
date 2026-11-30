"""Generates presentation-ready evaluation figures for reports and papers."""

import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier

os.makedirs("results/figures", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

df = CiPDataLoader().load_processed_data()
pipeline = ManufacturingFeaturePipeline()
X, y, cols = pipeline.get_feature_matrix(df)

X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.4, random_state=42)
X_calib, X_test, y_calib, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

predictor = ManufacturingPredictor()
models, metrics_df = predictor.train_regression_models(X_train, y_train, X_test, y_test)

# Figure 1: Model Comparison Bar Chart
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=300)
bars = ax.bar(metrics_df["Model"], metrics_df["R2_Score"], color=["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"], width=0.5)
ax.set_ylim(0.94, 0.98)
ax.set_ylabel("R² Score (Holdout Test Set)")
ax.set_title("Predictive Performance Across Manufacturing Quality Regressors")
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval + 0.001, f"{yval:.4f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
plt.tight_layout()
plt.savefig("results/figures/01_baseline_vs_ensemble.png")
plt.close()

# Figure 2: Conformal Prediction Coverage & Error Intervals
uq = ManufacturingUncertaintyQuantifier(confidence_level=0.90)
uq.fit_conformal(models["super_learner_stacking"], X_calib, y_calib)
y_pred, lower, upper, width = uq.predict_with_interval(X_test)

fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
sample_range = range(40) # first 40 test samples
ax.plot(sample_range, y_test.iloc[:40].values, "k.", label="True Quality Score", markersize=6)
ax.plot(sample_range, y_pred[:40], "b-", label="Super Learner Prediction", alpha=0.7)
ax.fill_between(sample_range, lower[:40], upper[:40], color="blue", alpha=0.2, label="90% Conformal Prediction Interval")
ax.set_xlabel("Pneumatic Cylinder Component Index (Test Sample)")
ax.set_ylabel("Quality Score (%)")
ax.set_title("Conformal Prediction Intervals with Finite-Sample Coverage Guarantees")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig("results/figures/02_conformal_coverage.png")
plt.close()

print("Figures successfully generated in results/figures/")
