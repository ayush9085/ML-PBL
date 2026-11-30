"""Rigorous Comparative Research Experiment: Baseline Factory vs AI-Controlled Digital Twin.

Simulates Factory A (uncontrolled baseline with fixed parameters) vs
Factory B (AI-controlled closed loop with prescriptive optimization and predictive maintenance).
"""

import os
import sys
sys.path.append(os.path.abspath("."))
import json
from typing import Any
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier
from src.digital_twin import DigitalTwinFactory, ManufacturingAnomalyDetector

os.makedirs("results/figures", exist_ok=True)
os.makedirs("results/metrics", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

def run_single_simulation(
    factory_type: str,
    n_cylinders: int,
    seed: int,
    model: Any,
    uq: Any,
    feature_cols: list,
    anomaly_detector: Any,
    pipeline: Any
) -> dict:
    """Executes a single simulation run for either Factory A (Baseline) or Factory B (AI)."""
    enable_ai = (factory_type == "AI_Controlled")
    
    factory = DigitalTwinFactory(
        predictive_model=model,
        uncertainty_quantifier=uq,
        feature_cols=feature_cols,
        anomaly_detector=anomaly_detector,
        feature_pipeline=pipeline,
        random_state=seed,
        initial_tool_wear=0.08,
        quality_threshold=82.0,
        enable_ai_controller=enable_ai,
        auto_apply_interventions=enable_ai
    )

    for _ in range(n_cylinders):
        factory.manufacture_next_cylinder()

    kpis = factory.metrics.get_kpis()
    kpis["factory_type"] = factory_type
    kpis["n_cylinders"] = n_cylinders
    kpis["seed"] = seed
    return kpis, factory.export_production_log()

def run_comparative_benchmark():
    print("=== [1/3] LOADING BENCHMARK MODELS & PREPARING ENGINES ===")
    df = CiPDataLoader().load_processed_data()
    pipeline = ManufacturingFeaturePipeline()
    X, y, feature_cols = pipeline.get_feature_matrix(df)

    # Train predictive super learner
    predictor = ManufacturingPredictor(random_state=42)
    m = predictor.build_stacking_ensemble().fit(X.iloc[:550], y.iloc[:550])
    
    # Fit conformal uncertainty quantifier
    uq = ManufacturingUncertaintyQuantifier(confidence_level=0.90)
    uq.fit_conformal(m, X.iloc[550:700], y.iloc[550:700])

    # Train anomaly detector
    ad = ManufacturingAnomalyDetector(random_state=42)
    ad.train_and_benchmark(df, save_results=True)

    print("\n=== [2/3] RUNNING BATCH COMPARATIVE EXPERIMENTS (MULTIPLE SEEDS) ===")
    test_sizes = [100, 250, 500]
    seeds = [42, 101, 2024]
    
    experiment_results = []
    detailed_runs = []
    
    last_baseline_df = None
    last_ai_df = None

    for n_cyl in test_sizes:
        print(f"\n--- Testing Horizon: {n_cyl} Cylinders ---")
        base_runs = []
        ai_runs = []

        for s in seeds:
            kpi_base, df_base = run_single_simulation("Baseline", n_cyl, s, m, uq, feature_cols, ad, pipeline)
            kpi_ai, df_ai = run_single_simulation("AI_Controlled", n_cyl, s, m, uq, feature_cols, ad, pipeline)
            
            base_runs.append(kpi_base)
            ai_runs.append(kpi_ai)
            detailed_runs.extend([kpi_base, kpi_ai])
            
            if n_cyl == 250 and s == 42:
                last_baseline_df = df_base
                last_ai_df = df_ai

        def aggregate_kpis(runs):
            return {
                "yield_mean": round(float(np.mean([r["production_yield_pct"] for r in runs])), 2),
                "yield_std": round(float(np.std([r["production_yield_pct"] for r in runs])), 2),
                "scrap_mean": round(float(np.mean([r["scrap_rate_pct"] for r in runs])), 2),
                "scrap_std": round(float(np.std([r["scrap_rate_pct"] for r in runs])), 2),
                "quality_mean": round(float(np.mean([r["average_quality"] for r in runs])), 2),
                "quality_std": round(float(np.mean([r["quality_std"] for r in runs])), 2),
                "cycle_time_mean": round(float(np.mean([r["average_cycle_time_s"] for r in runs])), 2),
                "total_energy_mean": round(float(np.mean([r["total_energy_kwh"] for r in runs])), 2),
                "interventions_mean": round(float(np.mean([r["ai_interventions"] for r in runs])), 1),
                "tool_replacements_mean": round(float(np.mean([r["tool_replacements"] for r in runs])), 1)
            }

        agg_base = aggregate_kpis(base_runs)
        agg_ai = aggregate_kpis(ai_runs)

        print(f"  Baseline Factory     : Yield = {agg_base['yield_mean']}% ± {agg_base['yield_std']}%, Scrap = {agg_base['scrap_mean']}%, Quality = {agg_base['quality_mean']}")
        print(f"  AI-Controlled Factory: Yield = {agg_ai['yield_mean']}% ± {agg_ai['yield_std']}%, Scrap = {agg_ai['scrap_mean']}%, Quality = {agg_ai['quality_mean']}")
        print(f"  Yield Delta (AI Gain): +{agg_ai['yield_mean'] - agg_base['yield_mean']:.2f}% (Scrap Reduction: -{agg_base['scrap_mean'] - agg_ai['scrap_mean']:.2f}%)")

        experiment_results.append({
            "horizon_cylinders": n_cyl,
            "baseline": agg_base,
            "ai_controlled": agg_ai,
            "yield_gain_pct": round(agg_ai["yield_mean"] - agg_base["yield_mean"], 2),
            "scrap_reduction_pct": round(agg_base["scrap_mean"] - agg_ai["scrap_mean"], 2),
            "quality_gain_points": round(agg_ai["quality_mean"] - agg_base["quality_mean"], 2)
        })

    with open("results/metrics/digital_twin_experiments.json", "w") as f:
        json.dump({
            "summary_by_horizon": experiment_results,
            "detailed_runs": detailed_runs
        }, f, indent=2)

    print("\n=== [3/3] GENERATING COMPARATIVE VISUALIZATION FIGURES ===")
    plot_comparative_results(last_baseline_df, last_ai_df, experiment_results)
    print("Saved results to results/metrics/digital_twin_experiments.json and results/figures/09_digital_twin_baseline_vs_ai_experiment.png")

def plot_comparative_results(df_base: pd.DataFrame, df_ai: pd.DataFrame, summary: list):
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), dpi=300)

    # 1. Quality Trajectory (Seed 42, 250 cylinders)
    ax1 = axes[0, 0]
    ax1.plot(df_base["cycle_index"], df_base["ground_truth_quality"], label="Baseline (Fixed Settings)", color="#ef4444", alpha=0.75, linewidth=1.2)
    ax1.plot(df_ai["cycle_index"], df_ai["ground_truth_quality"], label="AI-Controlled Closed Loop", color="#10b981", linewidth=1.5)
    ax1.axhline(82.0, color="black", linestyle="--", linewidth=1.2, label="Acceptance Threshold (82.0)")
    ax1.set_xlabel("Cylinder Number", fontsize=10)
    ax1.set_ylabel("Inspection Quality Score", fontsize=10)
    ax1.set_title("In-Process Quality Trajectory (250 Cylinders)", fontsize=11, fontweight="bold")
    ax1.legend(loc="lower left", fontsize=8)

    # 2. Cumulative Yield Trajectory
    ax2 = axes[0, 1]
    base_yield = (df_base["inspection_status"] == "ACCEPTED").cumsum() / df_base["cycle_index"] * 100.0
    ai_yield = (df_ai["inspection_status"] == "ACCEPTED").cumsum() / df_ai["cycle_index"] * 100.0
    ax2.plot(df_base["cycle_index"], base_yield, label="Baseline Yield", color="#ef4444", linewidth=1.5)
    ax2.plot(df_ai["cycle_index"], ai_yield, label="AI Factory Yield", color="#10b981", linewidth=2.0)
    ax2.set_xlabel("Cylinder Number", fontsize=10)
    ax2.set_ylabel("Cumulative Production Yield (%)", fontsize=10)
    ax2.set_title("Cumulative Yield Comparison", fontsize=11, fontweight="bold")
    ax2.legend(loc="lower left", fontsize=8)

    # 3. Bar Comparison across Horizons
    ax3 = axes[1, 0]
    horizons = [str(r["horizon_cylinders"]) for r in summary]
    base_yields = [r["baseline"]["yield_mean"] for r in summary]
    ai_yields = [r["ai_controlled"]["yield_mean"] for r in summary]
    x_pos = np.arange(len(horizons))
    w = 0.35
    b1 = ax3.bar(x_pos - w/2, base_yields, width=w, label="Baseline Factory", color="#94a3b8")
    b2 = ax3.bar(x_pos + w/2, ai_yields, width=w, label="AI Digital Twin", color="#0ea5e9")
    for bar in b1:
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() - 7, f"{bar.get_height():.1f}%", ha="center", color="white", fontsize=8, fontweight="bold")
    for bar in b2:
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() - 7, f"{bar.get_height():.1f}%", ha="center", color="white", fontsize=8, fontweight="bold")
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels([f"{h} Cylinders" for h in horizons], fontsize=10)
    ax3.set_ylabel("Average Yield (%)", fontsize=10)
    ax3.set_ylim(0, 105)
    ax3.set_title("Multi-Horizon Production Yield (Mean over 3 Seeds)", fontsize=11, fontweight="bold")
    ax3.legend(loc="upper left", fontsize=8)

    # 4. Feed Rate Modulation by AI Controller
    ax4 = axes[1, 1]
    ax4.plot(df_base["cycle_index"], df_base["setting_milling_feed_rate"], label="Baseline Feed (Constant 192 mm/min)", color="#94a3b8", linestyle="--")
    ax4.step(df_ai["cycle_index"], df_ai["setting_milling_feed_rate"], label="AI Prescribed Feed Rate", color="#8b5cf6", linewidth=1.5, where="post")
    ax4.set_xlabel("Cylinder Number", fontsize=10)
    ax4.set_ylabel("Milling Feed Rate (mm/min)", fontsize=10)
    ax4.set_title("Dynamic Machine Setpoint Modulations", fontsize=11, fontweight="bold")
    ax4.legend(loc="upper right", fontsize=8)

    plt.tight_layout()
    plt.savefig("results/figures/09_digital_twin_baseline_vs_ai_experiment.png")
    plt.close()

if __name__ == "__main__":
    run_comparative_benchmark()
