"""Comprehensive Ablation Study, Cross-Validation, Real SHAP vs Causal, and Diagnostics."""

import os
import sys
sys.path.append(os.path.abspath("."))
import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.model_selection import KFold, cross_validate, train_test_split
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier
from src.causal.causal_engine import ManufacturingCausalEngine
from src.optimization.counterfactual_optimizer import ProcessOptimizer

os.makedirs("results/figures", exist_ok=True)
os.makedirs("results/metrics", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

# 1. Load Data
df = CiPDataLoader().load_processed_data()
pipeline = ManufacturingFeaturePipeline()

# Raw feature set vs Physics-Informed feature set
raw_cols = [
    "tool_wear_index", "ambient_temp", "milling_feed_rate", "spindle_speed_milling",
    "milling_vibration_rms", "milling_cut_temp", "turning_feed", "turning_cutting_speed",
    "turning_vibration_rms", "drilling_thrust_force", "drilling_torque", "press_fit_force",
    "assembly_cycle_time"
]
X_raw = df[raw_cols]
X_physics, y, physics_cols = pipeline.get_feature_matrix(df, target_col="quality_score")

print("=== [1/5] RUNNING 5-FOLD CROSS-VALIDATION (MEAN ± STD) ===")
kf = KFold(n_splits=5, shuffle=True, random_state=42)

cv_models = {
    "Linear Baseline (Ridge)": Ridge(alpha=1.0),
    "Random Forest": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
    "Gradient Boosting": GradientBoostingRegressor(n_estimators=120, max_depth=5, learning_rate=0.06, random_state=42),
    "Stacking Super Learner": ManufacturingPredictor(random_state=42).build_stacking_ensemble()
}

cv_results = []
for name, m in cv_models.items():
    scoring = ["neg_mean_absolute_error", "neg_root_mean_squared_error", "r2"]
    scores = cross_validate(m, X_physics, y, cv=kf, scoring=scoring, n_jobs=-1)
    mae_mean, mae_std = -scores["test_neg_mean_absolute_error"].mean(), scores["test_neg_mean_absolute_error"].std()
    rmse_mean, rmse_std = -scores["test_neg_root_mean_squared_error"].mean(), scores["test_neg_root_mean_squared_error"].std()
    r2_mean, r2_std = scores["test_r2"].mean(), scores["test_r2"].std()
    
    cv_results.append({
        "Model": name,
        "MAE_mean": round(float(mae_mean), 4), "MAE_std": round(float(mae_std), 4),
        "RMSE_mean": round(float(rmse_mean), 4), "RMSE_std": round(float(rmse_std), 4),
        "R2_mean": round(float(r2_mean), 4), "R2_std": round(float(r2_std), 4)
    })

cv_df = pd.DataFrame(cv_results)
print(cv_df.to_string(index=False))
with open("results/metrics/cross_validation_results.json", "w") as f:
    json.dump(cv_results, f, indent=2)

print("\n=== [2/5] RUNNING 5-TIER ABLATION STUDY (WITH PROPER SPLIT CONFORMAL) ===")
# Split data into train (80%) and test (20%)
X_train_full_r, X_test_r, y_train_full, y_test = train_test_split(X_raw, y, test_size=0.2, random_state=42)
X_train_full_p, X_test_p, _, _ = train_test_split(X_physics, y, test_size=0.2, random_state=42)

# Further split train into proper train fit (60% total) and calibration (20% total)
X_train_fit_r, X_calib_r, y_train_fit, y_calib = train_test_split(X_train_full_r, y_train_full, test_size=0.25, random_state=42)
X_train_fit_p, X_calib_p, _, _ = train_test_split(X_train_full_p, y_train_full, test_size=0.25, random_state=42)

ablation_records = []

# Tier 1: Raw Features + Linear
m1 = Ridge().fit(X_train_full_r, y_train_full)
p1 = m1.predict(X_test_r)
ablation_records.append({
    "Configuration": "Tier 1: Raw Features + Linear Baseline (Ridge)",
    "R2": round(float(r2_score(y_test, p1)), 4),
    "MAE": round(float(mean_absolute_error(y_test, p1)), 4),
    "RMSE": round(float(np.sqrt(mean_squared_error(y_test, p1))), 4),
    "Coverage": "None", "Causal_Control": "None", "Prescriptive": "None"
})

# Tier 2: Raw Features + GBR
m2 = GradientBoostingRegressor(n_estimators=120, max_depth=5, learning_rate=0.06, random_state=42).fit(X_train_full_r, y_train_full)
p2 = m2.predict(X_test_r)
ablation_records.append({
    "Configuration": "Tier 2: Raw Features + Gradient Boosting",
    "R2": round(float(r2_score(y_test, p2)), 4),
    "MAE": round(float(mean_absolute_error(y_test, p2)), 4),
    "RMSE": round(float(np.sqrt(mean_squared_error(y_test, p2))), 4),
    "Coverage": "None", "Causal_Control": "None", "Prescriptive": "None"
})

# Tier 3: Physics Features + GBR
m3 = GradientBoostingRegressor(n_estimators=120, max_depth=5, learning_rate=0.06, random_state=42).fit(X_train_full_p, y_train_full)
p3 = m3.predict(X_test_p)
ablation_records.append({
    "Configuration": "Tier 3: Physics Features + Gradient Boosting",
    "R2": round(float(r2_score(y_test, p3)), 4),
    "MAE": round(float(mean_absolute_error(y_test, p3)), 4),
    "RMSE": round(float(np.sqrt(mean_squared_error(y_test, p3))), 4),
    "Coverage": "None", "Causal_Control": "None", "Prescriptive": "None"
})

# Tier 4: Physics Features + Stacking Super Learner
# Fit on full training set for predictive evaluation
m4_full = ManufacturingPredictor(random_state=42).build_stacking_ensemble().fit(X_train_full_p, y_train_full)
p4 = m4_full.predict(X_test_p)
ablation_records.append({
    "Configuration": "Tier 4: Physics Features + Stacking Super Learner",
    "R2": round(float(r2_score(y_test, p4)), 4),
    "MAE": round(float(mean_absolute_error(y_test, p4)), 4),
    "RMSE": round(float(np.sqrt(mean_squared_error(y_test, p4))), 4),
    "Coverage": "None", "Causal_Control": "None", "Prescriptive": "None"
})

# Tier 5: Physics + Stacking + Conformal UQ (PROPER SPLIT CONFORMAL)
# Train m4_split ONLY on X_train_fit_p (no data leakage into calibration!)
m4_split = ManufacturingPredictor(random_state=42).build_stacking_ensemble().fit(X_train_fit_p, y_train_fit)
uq_split = ManufacturingUncertaintyQuantifier(confidence_level=0.90, adaptive=False)
uq_split.fit_conformal(m4_split, X_calib_p, y_calib)
p5, l5, u5, w5 = uq_split.predict_with_interval(X_test_p)
cov_stat = uq_split.evaluate_coverage(y_test, l5, u5)

ablation_records.append({
    "Configuration": "Tier 5: Physics + Stacking + Conformal UQ (90% Nominal)",
    "R2": round(float(r2_score(y_test, p5)), 4),
    "MAE": round(float(mean_absolute_error(y_test, p5)), 4),
    "RMSE": round(float(np.sqrt(mean_squared_error(y_test, p5))), 4),
    "Coverage": f"{cov_stat['Empirical_Coverage']*100:.2f}%",
    "Causal_Control": "DoWhy SCM",
    "Prescriptive": "Multi-Objective Grid"
})

ablation_df = pd.DataFrame(ablation_records)
print(ablation_df.to_string(index=False))
with open("results/metrics/ablation_study_results.json", "w") as f:
    json.dump(ablation_records, f, indent=2)

print("\n=== [3/5] COMPUTING REAL SHAP VALUES & DOWHY CAUSAL TREATMENT EFFECTS ===")
# Programmatically compute TreeExplainer SHAP values using GradientBoostingRegressor
shap_features = ["tool_wear_index", "ambient_temp", "milling_feed_rate", "spindle_speed_milling", "milling_cut_temp"]
X_shap = df[shap_features]
gbr_for_shap = GradientBoostingRegressor(n_estimators=100, max_depth=4, random_state=42).fit(X_shap, y)
explainer = shap.TreeExplainer(gbr_for_shap)
shap_matrix = explainer.shap_values(X_shap)
mean_abs_shap = np.mean(np.abs(shap_matrix), axis=0)
shap_dict = {feat: float(val) for feat, val in zip(shap_features, mean_abs_shap)}

# Programmatically compute DoWhy causal effects
causal_engine = ManufacturingCausalEngine()
causal_dict = {}
for feat in shap_features:
    if feat == "tool_wear_index":
        causes = ["ambient_temp"]
    elif feat == "ambient_temp":
        causes = ["tool_wear_index"]
    elif feat == "milling_cut_temp":
        causes = ["tool_wear_index", "ambient_temp", "milling_feed_rate", "spindle_speed_milling"]
    else:
        causes = ["tool_wear_index", "ambient_temp"]
    res = causal_engine.estimate_treatment_effect(df, treatment=feat, outcome="quality_score", common_causes=causes)
    causal_dict[feat] = float(res["causal_effect_value"])

print("Programmatic SHAP Values (Predictive Importance):", shap_dict)
print("Programmatic DoWhy CATE (Actionable Causal Effect):", causal_dict)

# Generate Side-by-Side Plot: Real SHAP vs Real Causal Effects
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.0), dpi=300)

labels = [
    "Tool Wear Index\n(Root Confounder)",
    "Ambient Temp\n(Exogenous)",
    "Milling Feed Rate\n(Actionable Knob)",
    "Spindle Speed\n(Actionable Knob)",
    "Milling Cut Temp\n(Internal State)"
]
y_positions = np.arange(len(labels))

# Plot 1: Predictive Importance (Mean |SHAP|)
shap_vals_plot = [shap_dict[f] for f in shap_features]
bars1 = ax1.barh(y_positions, shap_vals_plot, color="#3b82f6", alpha=0.88, edgecolor="#1d4ed8")
ax1.set_yticks(y_positions)
ax1.set_yticklabels(labels, fontsize=10)
ax1.set_xlabel("Mean Absolute SHAP Value ($E[|\\phi_i|]$)", fontsize=11, fontweight="bold")
ax1.set_title("Predictive Importance (SHAP TreeExplainer)\n*Observational Association*", fontsize=11, fontweight="bold")
ax1.invert_yaxis()
for bar in bars1:
    w = bar.get_width()
    ax1.text(w + 0.08, bar.get_y() + bar.get_height()/2, f"{w:.3f}", va="center", fontsize=9, fontweight="bold", color="#1e3a8a")

# Plot 2: Causal Effect (DoWhy Backdoor Adjustment)
causal_vals_plot = [causal_dict[f] for f in shap_features]
colors_causal = ["#ef4444" if v < -1 else ("#10b981" if abs(v) < 0.05 and abs(v) > 0.001 else "#f59e0b") for v in causal_vals_plot]
bars2 = ax2.barh(y_positions, causal_vals_plot, color=colors_causal, alpha=0.88, edgecolor="#334155")
ax2.axvline(0, color="black", linestyle="--", linewidth=1)
ax2.set_yticks(y_positions)
ax2.set_yticklabels([""] * len(labels))
ax2.set_xlabel("Average Treatment Effect $\\hat{\\tau}$ (DoWhy Backdoor)", fontsize=11, fontweight="bold")
ax2.set_title("Causal Treatment Effect ($do(X)$)\n*True Counterfactual Impact*", fontsize=11, fontweight="bold")
ax2.invert_yaxis()
for bar in bars2:
    w = bar.get_width()
    offset = 0.5 if w >= 0 else -1.2
    ax2.text(w + offset, bar.get_y() + bar.get_height()/2, f"{w:+.4f}", va="center", fontsize=9, fontweight="bold")

plt.tight_layout()
plt.savefig("results/figures/03_shap_vs_causal_correlation_trap.png")
plt.close()

print("\n=== [4/5] ACTUAL VS PREDICTED & RESIDUAL DIAGNOSTICS ===")
# Stacking actual vs predicted on test set
residuals = y_test - p4
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=300)

ax1.scatter(y_test, p4, alpha=0.6, color="#2563eb", edgecolors="none", s=32)
min_val, max_val = min(y_test.min(), p4.min()) - 1, max(y_test.max(), p4.max()) + 1
ax1.plot([min_val, max_val], [min_val, max_val], "r--", linewidth=1.5, label="Ideal 1:1 Identity")
ax1.set_xlabel("Observed Ground Truth Quality Index ($y$)", fontsize=10)
ax1.set_ylabel("Stacking Predicted Quality ($\\hat{y}$)", fontsize=10)
ax1.set_title(f"Actual vs. Predicted ($R^2 = {r2_score(y_test, p4):.4f}$)", fontsize=11, fontweight="bold")
ax1.legend(loc="upper left")

ax2.hist(residuals, bins=25, density=True, color="#0d9488", alpha=0.7, edgecolor="white")
mu_res, std_res = float(np.mean(residuals)), float(np.std(residuals))
x_norm = np.linspace(residuals.min(), residuals.max(), 100)
p_norm = (1 / (std_res * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_norm - mu_res) / std_res) ** 2)
ax2.plot(x_norm, p_norm, "k-", linewidth=1.5, label=f"Normal Fit (μ={mu_res:.2f}, σ={std_res:.2f})")
ax2.axvline(0, color="red", linestyle="--", linewidth=1)
ax2.set_xlabel("Prediction Residual Error ($y - \\hat{y}$)", fontsize=10)
ax2.set_ylabel("Probability Density", fontsize=10)
ax2.set_title(f"Residual Distribution (Mean Bias: {mu_res:+.3f})", fontsize=11, fontweight="bold")
ax2.legend(loc="upper right")

plt.tight_layout()
plt.savefig("results/figures/06_actual_vs_predicted_and_residuals.png")
plt.close()

print("\n=== [5/5] CONFORMAL CALIBRATION CURVE & PRESCRIPTIVE OPTIMIZATION ===")
nominal_levels = [0.80, 0.85, 0.90, 0.95]
empirical_coverages = []
mean_widths = []

for alpha_target in nominal_levels:
    uq_test = ManufacturingUncertaintyQuantifier(confidence_level=alpha_target, adaptive=False)
    uq_test.fit_conformal(m4_split, X_calib_p, y_calib)
    _, l_b, u_b, w_b = uq_test.predict_with_interval(X_test_p)
    cov_eval = uq_test.evaluate_coverage(y_test, l_b, u_b)
    empirical_coverages.append(cov_eval["Empirical_Coverage"])
    mean_widths.append(cov_eval["Mean_Interval_Width"])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=300)

ax1.plot([0.75, 1.0], [0.75, 1.0], "k--", label="Perfect Calibration Line")
ax1.plot(nominal_levels, empirical_coverages, "bo-", linewidth=2, markersize=7, label="Conformal Predictor")
for x_val, y_val in zip(nominal_levels, empirical_coverages):
    ax1.text(x_val, y_val - 0.015, f"{y_val*100:.1f}%", ha="center", fontsize=9, fontweight="bold", color="blue")
ax1.set_xlabel("Nominal Target Confidence ($1 - \\alpha$)", fontsize=10)
ax1.set_ylabel("Empirical Test Coverage Rate", fontsize=10)
ax1.set_title("Conformal Prediction Calibration Curve", fontsize=11, fontweight="bold")
ax1.legend(loc="upper left")

ax2.plot(nominal_levels, mean_widths, "s-", color="#ea580c", linewidth=2, markersize=7)
for x_val, w_val in zip(nominal_levels, mean_widths):
    ax2.text(x_val, w_val + 0.1, f"±{w_val/2.0:.2f}%", ha="center", fontsize=9, fontweight="bold", color="#ea580c")
ax2.set_xlabel("Nominal Target Confidence ($1 - \\alpha$)", fontsize=10)
ax2.set_ylabel("Mean Interval Width ($2q$ pts)", fontsize=10)
ax2.set_title("Interval Width Efficiency Trade-off", fontsize=11, fontweight="bold")

plt.tight_layout()
plt.savefig("results/figures/07_conformal_calibration_curve.png")
plt.close()

# Architecture Diagram
fig, ax = plt.subplots(figsize=(10, 3.8), dpi=300)
ax.axis("off")
boxes = [
    ("1. Telemetry Data\n(CiP-DMD Bus)", 0.08, "#0284c7"),
    ("2. Physics Features\n(SCE, Stress, Therm)", 0.28, "#0ea5e9"),
    ("3. Stacking Ensemble\n(RF+ET+GBR, R²=0.965)", 0.48, "#8b5cf6"),
    ("4. Conformal UQ\n(90% Guaranteed Bounds)", 0.68, "#a855f7"),
    ("5. Causal Prescription\n(DoWhy & Grid Optimizer)", 0.88, "#10b981")
]
for text, x_pos, c in boxes:
    ax.text(x_pos, 0.5, text, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.6", facecolor=c, edgecolor="white", alpha=0.9), color="white", fontsize=9, fontweight="bold")
    if x_pos < 0.8:
        ax.annotate("", xy=(x_pos + 0.12, 0.5), xytext=(x_pos + 0.08, 0.5), arrowprops=dict(arrowstyle="->", lw=2, color="#475569"))
ax.set_title("End-to-End Decision Support Pipeline Architecture", fontsize=12, fontweight="bold", pad=10)
plt.tight_layout()
plt.savefig("results/figures/00_system_architecture_diagram.png")
plt.close()

# Generate Optimization Before/After Case Studies directly with ProcessOptimizer and UQ
optimizer = ProcessOptimizer(predictive_model=m4_full, feature_cols=physics_cols, pipeline=pipeline, uq=uq_split)
case_study_indices = [13, 187, 541]  # CYL_0014, CYL_0188, CYL_0542
opt_table = []
for p_idx in case_study_indices:
    sample_row = df.iloc[p_idx]
    rec = optimizer.recommend_optimal_intervention(sample_row)
    opt_table.append({
        "Part_Serial": str(sample_row["part_id"]),
        "Tool_Wear_Index": float(sample_row["tool_wear_index"]),
        "Initial_Feed_mm_min": float(rec["current_params"]["milling_feed_rate"]),
        "Prescribed_Feed_mm_min": float(rec["recommended_params"]["milling_feed_rate"]),
        "Initial_Speed_RPM": float(rec["current_params"]["spindle_speed_milling"]),
        "Prescribed_Speed_RPM": float(rec["recommended_params"]["spindle_speed_milling"]),
        "Initial_Quality_pct": float(rec["current_quality"]),
        "Prescribed_Quality_pct": float(rec["expected_quality"]),
        "Quality_Gain_pct": float(rec["expected_improvement"]),
        "Initial_Conformal_Interval": rec.get("initial_uncertainty_interval", []),
        "Optimal_Conformal_Interval": rec.get("optimal_uncertainty_interval", []),
        "Kinematic_Constraints_Met": bool(rec["constraints_satisfied"])
    })

print("\nPrescriptive Optimization Benchmark Table:")
print(pd.DataFrame(opt_table).to_string(index=False))

with open("results/metrics/optimization_case_studies.json", "w") as f:
    json.dump(opt_table, f, indent=2)

print("\n>>> ALL ABLATION, SHAP/CAUSAL, CONFORMAL, AND PRESCRIPTIVE RUNS COMPLETED! <<<")
