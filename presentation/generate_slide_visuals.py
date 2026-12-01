"""Generate dark-industrial diagrams and projector-ready charts strictly from verified project data."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.preprocessing.data_loader import CiPDataLoader
from src.causal.heterogeneous_effects import HeterogeneousCausalEstimator

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Semantic Palette
BG = "#0D1322"
CARD = "#141C30"
CARD_ALT = "#1A243D"
BORDER = "#2B3B5E"
CYAN = "#38BDF8"      # ML / Prediction
PURPLE = "#A855F7"    # Uncertainty
ORANGE = "#F97316"    # Causal Analysis
GREEN = "#10B981"     # Optimization / Control
RED = "#EF4444"       # Failure / Scrap / Confounder Warning
AMBER = "#F59E0B"
WHITE = "#F8FAFC"
SLATE = "#94A3B8"

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Helvetica Neue", "Arial"]
plt.rcParams["axes.edgecolor"] = BORDER
plt.rcParams["axes.linewidth"] = 1.0


def _draw_box(ax, x, y, w, h, title, subtitle="", border=CYAN, fill=CARD_ALT,
              title_color=WHITE, sub_color=SLATE, title_fs=11.5, sub_fs=9.2, lw=1.8):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.025",
        facecolor=fill, edgecolor=border, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                color=title_color, fontsize=title_fs, fontweight="bold", zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                color=sub_color, fontsize=sub_fs, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                color=title_color, fontsize=title_fs, fontweight="bold", zorder=4)


def _draw_arrow(ax, x1, y1, x2, y2, color=SLATE, lw=2.0, rad=0.0, ls="-", label="", lx=None, ly=None):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=6,head_width=4",
        color=color, linewidth=lw, linestyle=ls, zorder=2
    )
    ax.add_patch(arr)
    if label:
        mx = (x1 + x2) / 2 if lx is None else lx
        my = (y1 + y2) / 2 if ly is None else ly
        ax.text(mx, my, label, ha="center", va="center", color=color, fontsize=8.5,
                fontweight="bold", bbox=dict(boxstyle="round,pad=0.18", facecolor=BG, edgecolor="none", alpha=0.9), zorder=5)


def make_system_pipeline_diagram():
    """Slide 3: Large horizontal Research Objective / End-to-End Architecture."""
    fig, ax = plt.subplots(figsize=(13.0, 4.4), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # 8 stages in clean horizontal progression with feedback loop
    stages = [
        ("1. CNC\nSensors", "13 signals\n(4 stages)", SLATE),
        ("2. Physics\nFeatures", "+7 domain\ndescriptors", CYAN),
        ("3. Stacking\nML", "RF+ET+GBR+XGB\n→ Ridge (0.966)", CYAN),
        ("4. Conformal\nUQ", "90% bounds\n(88.82% cov)", PURPLE),
        ("5. Causal\nDAG", "DoWhy ATE\n(-0.03215)", ORANGE),
        ("6. Kinematic\nOptimizer", "589-pt grid\nRPM & Feed", GREEN),
        ("7. Digital\nTwin", "Wear, Anomaly\n& Energy", GREEN),
        ("8. Next\nCylinder", "Updated G-code\nCycle N+1", WHITE),
    ]
    n = len(stages)
    w = 0.095
    gap = (0.96 - n * w) / (n - 1)
    y = 0.34
    h = 0.42
    centers = []
    for i, (t, s, col) in enumerate(stages):
        x = 0.02 + i * (w + gap)
        centers.append((x, x + w / 2, x + w))
        _draw_box(ax, x, y, w, h, t, s, border=col, title_color=col if col != WHITE else WHITE,
                  title_fs=10.2, sub_fs=8.0, lw=2.0)
        if i < n - 1:
            _draw_arrow(ax, x + w + 0.003, y + h / 2, x + w + gap - 0.003, y + h / 2, color=col, lw=2.2)

    # Top semantic stage brackets
    groups = [
        (0, 2, "PREDICT", CYAN),
        (3, 3, "RISK", PURPLE),
        (4, 4, "CAUSE", ORANGE),
        (5, 7, "ACT & CORRECT", GREEN),
    ]
    for i0, i1, lbl, col in groups:
        x_start = centers[i0][0]
        x_end = centers[i1][2]
        ax.plot([x_start, x_end], [0.87, 0.87], color=col, lw=3.0)
        ax.text((x_start + x_end) / 2, 0.93, lbl, ha="center", va="center", color=col, fontsize=10.5, fontweight="bold")

    # Closed-loop feedback arc from Next Cylinder back to CNC Sensors
    _draw_arrow(
        ax, centers[-1][1], y - 0.015, centers[0][1], y - 0.015,
        color=GREEN, lw=2.4, rad=-0.09, ls="--",
        label="CLOSED-LOOP PARAMETER FEEDBACK (CYLINDER N  ->  N+1)",
        lx=0.50, ly=0.11
    )

    plt.tight_layout(pad=0.2)
    plt.savefig(ASSETS_DIR / "diagram_system_pipeline.png", facecolor=BG, dpi=250)
    plt.close()


def make_stacking_diagram():
    """Slide 7: Exact Stacking Super Learner Architecture Diagram from predictive_models.py."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    _draw_box(ax, 0.02, 0.30, 0.19, 0.40, "20 Features", "13 Raw +\n7 Physics", SLATE, title_fs=10.5, sub_fs=8.5)

    bases = [
        ("Random Forest", "150 trees, depth 10", 0.77),
        ("Extra Trees", "120 trees, depth 10", 0.54),
        ("Gradient Boost", "160 trees, lr=0.05", 0.31),
        ("XGBoost", "150 trees, depth 4", 0.08),
    ]
    for name, spec, yy in bases:
        _draw_box(ax, 0.29, yy, 0.27, 0.16, name, spec, border=CYAN, title_color=WHITE, title_fs=9.5, sub_fs=7.8)
        _draw_arrow(ax, 0.21, 0.50, 0.29, yy + 0.08, color=SLATE, lw=1.4)
        _draw_arrow(ax, 0.56, yy + 0.08, 0.65, 0.50, color=CYAN, lw=1.6)

    _draw_box(ax, 0.65, 0.32, 0.20, 0.36, "Ridge\nMeta-Learner", "α = 0.5\n5-Fold OOF", CYAN, fill="#112A3E", title_color=CYAN, title_fs=10, sub_fs=8.2, lw=2.2)
    _draw_arrow(ax, 0.85, 0.50, 0.90, 0.50, color=GREEN, lw=2.2)
    _draw_box(ax, 0.90, 0.37, 0.09, 0.26, "ŷ", "Quality", GREEN, title_color=GREEN, title_fs=14, sub_fs=8)

    plt.tight_layout(pad=0.15)
    plt.savefig(ASSETS_DIR / "diagram_stacking_arch.png", facecolor=BG, dpi=250)
    plt.close()


def make_model_experiments_chart():
    """Slide 6: Real CV & Ablation plots from cross_validation_results.json and ablation_study_results.json."""
    with open(ROOT / "results/metrics/cross_validation_results.json") as f:
        cv = json.load(f)
    with open(ROOT / "results/metrics/ablation_study_results.json") as f:
        abl = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.3), dpi=250)
    fig.patch.set_facecolor(BG)
    for ax in (ax1, ax2):
        ax.set_facecolor(CARD)
        ax.grid(axis="y", color=BORDER, linestyle="--", alpha=0.55)
        ax.tick_params(colors=WHITE, labelsize=9.5)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)

    # Panel 1: 5-Fold Cross-Validation R² (Mean ± Std)
    names = ["Ridge\nBaseline", "Gradient\nBoosting", "Random\nForest", "Stacking\nSuper Learner"]
    order = ["Linear Baseline (Ridge)", "Gradient Boosting", "Random Forest", "Stacking Super Learner"]
    lookup = {r["Model"]: r for r in cv}
    r2_means = [lookup[k]["R2_mean"] for k in order]
    r2_stds = [lookup[k]["R2_std"] for k in order]
    rmses = [lookup[k]["RMSE_mean"] for k in order]
    colors = [SLATE, "#60A5FA", "#0EA5E9", CYAN]

    bars = ax1.bar(names, r2_means, yerr=r2_stds, capsize=5, color=colors, width=0.52,
                   error_kw=dict(ecolor=WHITE, lw=1.4), zorder=3)
    ax1.set_ylim(0.955, 0.976)
    ax1.set_ylabel("5-Fold CV R² (Mean ± Std)", color=WHITE, fontsize=10.5, fontweight="bold")
    ax1.set_title("5-Fold Cross-Validation: Stacking Ranks #1", color=WHITE, fontsize=12, fontweight="bold", pad=12)
    for b, m, s, rmse in zip(bars, r2_means, r2_stds, rmses):
        ax1.text(b.get_x() + b.get_width() / 2, m + s + 0.0007,
                 f"{m:.4f}\n(RMSE {rmse:.2f})", ha="center", va="bottom",
                 color=WHITE, fontsize=8.5, fontweight="bold")

    # Panel 2: 5-Tier Ablation Study (RMSE reduction across tiers)
    tier_labels = ["T1: Raw\n+ Ridge", "T2: Raw\n+ GBR", "T3: Physics\n+ GBR", "T4: Physics\n+ Stacking", "T5: + Split\nConformal"]
    t_rmse = [r["RMSE"] for r in abl]
    t_r2 = [r["R2"] for r in abl]
    t_cols = [SLATE, "#60A5FA", "#38BDF8", GREEN, PURPLE]

    bars2 = ax2.bar(tier_labels, t_rmse, color=t_cols, width=0.52, zorder=3)
    ax2.set_ylim(0, 2.35)
    ax2.set_ylabel("Test RMSE (Lower is Better)", color=WHITE, fontsize=10.5, fontweight="bold")
    ax2.set_title("Ablation: Trees + Stacking Cut RMSE 29%", color=WHITE, fontsize=11.5, fontweight="bold", pad=12)
    for b, rmse, r2 in zip(bars2, t_rmse, t_r2):
        ax2.text(b.get_x() + b.get_width() / 2, rmse + 0.05,
                 f"RMSE {rmse:.2f}\n(R² {r2:.4f})", ha="center", va="bottom",
                 color=WHITE, fontsize=8.3, fontweight="bold")

    plt.tight_layout(pad=1.2)
    plt.savefig(ASSETS_DIR / "chart_model_experiments.png", facecolor=BG, dpi=250)
    plt.close()


def make_worked_conformal_example():
    """Slide 8: Visual worked example of CYL_0542 relative to 82.0 acceptance cutoff."""
    with open(ROOT / "results/metrics/optimization_case_studies.json") as f:
        cases = {c["Part_Serial"]: c for c in json.load(f)}
    c = cases["CYL_0542"]
    pred = c["Initial_Quality_pct"]
    lo, hi = c["Initial_Conformal_Interval"]

    fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(CARD)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=WHITE, labelsize=10)
    ax.set_yticks([])
    ax.set_xlim(77.5, 86.0)
    ax.set_ylim(0, 2.2)

    # Shaded fail / pass zones
    ax.axvspan(77.5, 82.0, color=RED, alpha=0.14)
    ax.axvspan(82.0, 86.0, color=GREEN, alpha=0.10)
    ax.axvline(82.0, color=RED, linestyle="--", lw=2.2, zorder=3)
    ax.text(82.05, 1.92, "Pass Threshold = 82.0%", color=RED, fontsize=10, fontweight="bold")

    # 90% conformal interval bar for CYL_0542
    ax.plot([lo, hi], [1.05, 1.05], color=PURPLE, lw=9, solid_capstyle="round", zorder=4)
    ax.plot([lo, lo], [0.92, 1.18], color=PURPLE, lw=2.5, zorder=5)
    ax.plot([hi, hi], [0.92, 1.18], color=PURPLE, lw=2.5, zorder=5)
    ax.scatter([pred], [1.05], color=CYAN, s=180, edgecolor=WHITE, linewidth=2, zorder=6)

    ax.text(lo, 0.72, f"Lower 90%\n{lo:.2f}%", ha="center", va="top", color=PURPLE, fontsize=10, fontweight="bold")
    ax.text(hi, 0.72, f"Upper 90%\n{hi:.2f}%", ha="center", va="top", color=PURPLE, fontsize=10, fontweight="bold")
    ax.text(pred, 1.32, f"Predicted ŷ = {pred:.2f}%", ha="center", va="bottom", color=CYAN, fontsize=11, fontweight="bold")

    ax.text(79.75, 0.22, "BREACHES 82.0% CUTOFF → FLAG AS RISKY!", ha="center", va="center",
            color=WHITE, fontsize=9.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=RED, edgecolor="none", alpha=0.85))

    ax.set_xlabel("Quality Score (%)", color=WHITE, fontsize=10.5, fontweight="bold")
    ax.set_title("Worked Example: Holdout Cylinder CYL_0542", color=WHITE, fontsize=12, fontweight="bold", pad=10)

    plt.tight_layout(pad=0.8)
    plt.savefig(ASSETS_DIR / "chart_conformal_cyl0542.png", facecolor=BG, dpi=250)
    plt.close()


def make_causal_dag_diagram():
    """Slide 9: Exact Causal DAG matching ManufacturingCausalEngine.get_domain_causal_graph()."""
    fig, ax = plt.subplots(figsize=(6.4, 4.7), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Nodes placed hierarchically: Confounders -> Controls -> Mediators/Symptoms -> Outcome
    nodes = {
        "wear": (0.03, 0.67, 0.25, 0.17, "Tool Wear Index", "Root Confounder", RED),
        "amb":  (0.03, 0.09, 0.25, 0.16, "Ambient Temp", "Exogenous Noise", SLATE),
        "feed": (0.37, 0.70, 0.25, 0.16, "Milling Feed Rate", "Actionable Knob ✓", GREEN),
        "rpm":  (0.37, 0.40, 0.25, 0.15, "Spindle Speed", "Actionable Knob ✓", GREEN),
        "vib":  (0.37, 0.10, 0.25, 0.15, "Milling Vibration", "Internal Symptom", PURPLE),
        "temp": (0.71, 0.67, 0.26, 0.17, "Cutting Temp", "Thermal Symptom", ORANGE),
        "force":(0.71, 0.09, 0.26, 0.16, "Drilling Thrust", "Load Symptom", PURPLE),
        "qual": (0.71, 0.38, 0.26, 0.18, "Quality Score", "Target Outcome", CYAN),
    }

    for k, (x, y, w, h, t, s, col) in nodes.items():
        _draw_box(ax, x, y, w, h, t, s, border=col, title_color=WHITE, sub_color=col, title_fs=9.8, sub_fs=8.0, lw=2.0)

    def c(k, side):
        x, y, w, h = nodes[k][:4]
        if side == "r": return (x + w, y + h / 2)
        if side == "l": return (x, y + h / 2)
        if side == "t": return (x + w / 2, y + h)
        if side == "b": return (x + w / 2, y)
        return (x + w / 2, y + h / 2)

    # Exact edges from causal_engine.py
    edges = [
        ("wear", "r", "feed", "l", RED, 0.0),
        ("wear", "r", "rpm", "l", RED, -0.06),
        ("wear", "b", "vib", "l", RED, 0.15),
        ("wear", "t", "temp", "t", RED, -0.10),
        ("wear", "b", "force", "l", RED, 0.22),
        ("wear", "r", "qual", "l", RED, -0.10),
        ("amb", "r", "temp", "b", SLATE, 0.15),
        ("feed", "b", "vib", "r", GREEN, -0.25),
        ("feed", "r", "temp", "l", GREEN, 0.0),
        ("feed", "r", "qual", "t", GREEN, -0.08),
        ("rpm", "r", "temp", "l", GREEN, 0.10),
        ("rpm", "r", "qual", "l", GREEN, 0.0),
        ("vib", "r", "qual", "l", PURPLE, 0.08),
        ("temp", "b", "qual", "t", ORANGE, 0.0),
        ("force", "t", "qual", "b", PURPLE, 0.0),
    ]
    for n1, s1, n2, s2, col, rad in edges:
        x1, y1 = c(n1, s1)
        x2, y2 = c(n2, s2)
        _draw_arrow(ax, x1, y1, x2, y2, color=col, lw=1.4, rad=rad)

    ax.text(0.50, 0.955, "Domain Causal DAG (ManufacturingCausalEngine)", ha="center", va="center",
            color=WHITE, fontsize=11, fontweight="bold")
    plt.tight_layout(pad=0.15)
    plt.savefig(ASSETS_DIR / "diagram_causal_dag.png", facecolor=BG, dpi=250)
    plt.close()


def make_cate_fresh_vs_worn_chart():
    """Slide 10: Real Double ML CATE grouped cleanly by Tool Wear State (Mean & Median)."""
    df = CiPDataLoader().load_processed_data()
    cate = HeterogeneousCausalEstimator()
    df_c = cate.fit_dml_cate(df, treatment_col="milling_feed_rate", outcome_col="quality_score")

    bins = [
        ("Fresh Tool\n(W < 0.25)", df_c["tool_wear_index"] < 0.25, GREEN),
        ("Moderate Wear\n(0.25 <= W <= 0.70)", (df_c["tool_wear_index"] >= 0.25) & (df_c["tool_wear_index"] <= 0.70), AMBER),
        ("Worn Tool\n(W > 0.70)", df_c["tool_wear_index"] > 0.70, RED),
    ]
    labels, means, medians, counts, cols = [], [], [], [], []
    for lbl, mask, col in bins:
        vals = df_c.loc[mask, "estimated_CATE"]
        labels.append(lbl)
        means.append(float(vals.mean()))
        medians.append(float(vals.median()))
        counts.append(int(mask.sum()))
        cols.append(col)

    fig, ax = plt.subplots(figsize=(6.4, 4.35), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(CARD)
    ax.grid(axis="y", color=BORDER, linestyle="--", alpha=0.5)
    ax.axhline(0, color=WHITE, lw=1.2, alpha=0.7)
    ax.tick_params(colors=WHITE, labelsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)

    x = np.arange(len(labels))
    w = 0.34
    b1 = ax.bar(x - w / 2, means, width=w, color=cols, alpha=0.92, label="Mean DML CATE", zorder=3)
    b2 = ax.bar(x + w / 2, medians, width=w, color=CYAN, alpha=0.88, label="Median DML CATE (robust to 1/res_T)", zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{l}\n(n={n})" for l, n in zip(labels, counts)], fontsize=9.5, fontweight="bold")
    ax.set_ylim(min(means) - 0.22, max(means) + 0.16)
    ax.set_ylabel("CATE τ(x)  [Quality pts per +1 mm/min]", color=WHITE, fontsize=10, fontweight="bold")
    ax.set_title("Double ML Feed-Rate Effect Across Tool Wear Regimes", color=WHITE, fontsize=11.5, fontweight="bold", pad=10)
    ax.legend(loc="lower left", facecolor=CARD_ALT, edgecolor=BORDER, labelcolor=WHITE, fontsize=8.5)

    for b, val in list(zip(b1, means)) + list(zip(b2, medians)):
        va = "bottom" if val >= 0 else "top"
        dy = 0.020 if val >= 0 else -0.020
        ax.text(b.get_x() + b.get_width() / 2, val + dy, f"{val:+.3f}",
                ha="center", va=va, color=WHITE, fontsize=8.8, fontweight="bold")

    plt.tight_layout(pad=0.9)
    plt.savefig(ASSETS_DIR / "chart_cate_regimes.png", facecolor=BG, dpi=250)
    plt.close()


def make_optimizer_workflow_diagram():
    """Slide 11: Constrained Kinematic Grid Optimizer Diagram."""
    fig, ax = plt.subplots(figsize=(5.8, 4.8), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    nodes = [
        ("1. Current CNC State", "Measured RPM, Feed & Tool Wear W", SLATE, 0.81),
        ("2. Candidate Kinematic Grid", "31 Feed × 19 Speed = 589 bounded settings", CYAN, 0.61),
        ("3. Re-Engineer Physics", "Vibration coupling + 7 physics features per point", PURPLE, 0.41),
        ("4. Evaluate & Select argmax", "Maximize Quality − Cycle & Deviation penalties", GREEN, 0.21),
        ("5. Safe CNC Prescription", "Feed ∈ [160, 220] mm/min  |  RPM ∈ [2900, 3350]", ORANGE, 0.02),
    ]
    for idx, (t, s, col, yy) in enumerate(nodes):
        _draw_box(ax, 0.06, yy, 0.88, 0.135, t, s, border=col, title_color=col, title_fs=11, sub_fs=9.0, lw=2.0)
        if idx < len(nodes) - 1:
            _draw_arrow(ax, 0.50, yy, 0.50, nodes[idx + 1][3] + 0.135, color=col, lw=2.0)

    plt.tight_layout(pad=0.15)
    plt.savefig(ASSETS_DIR / "diagram_optimizer_workflow.png", facecolor=BG, dpi=250)
    plt.close()


def make_closed_loop_twin_diagram():
    """Slide 12: HERO Circular/Feedback Closed-Loop Digital Twin Diagram."""
    fig, ax = plt.subplots(figsize=(12.2, 4.9), dpi=250)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top Row (Forward Sensing & Evaluation)
    top_nodes = [
        (0.02, 0.65, 0.16, 0.26, "1. Machine\nCylinder N", "Cut with current\nRPM & Feed", SLATE),
        (0.22, 0.65, 0.16, 0.26, "2. Sensors +\nTool Wear", "Taylor-like wear\n& energy kWh", CYAN),
        (0.42, 0.65, 0.16, 0.26, "3. Stacking +\n20 Features", "Recompute SCE,\nstress & thermal", CYAN),
        (0.62, 0.65, 0.16, 0.26, "4. Conformal\nRisk Check", "90% prediction\ninterval [L, U]", PURPLE),
        (0.82, 0.65, 0.16, 0.26, "5. Anomaly\nWatchdog", "Calibrated Ens.\nAUROC = 0.988", AMBER),
    ]
    for i, (x, y, w, h, t, s, col) in enumerate(top_nodes):
        _draw_box(ax, x, y, w, h, t, s, border=col, title_color=col, title_fs=10.5, sub_fs=8.5, lw=2.1)
        if i < len(top_nodes) - 1:
            _draw_arrow(ax, x + w + 0.003, y + h / 2, top_nodes[i + 1][0] - 0.003, y + h / 2, color=col, lw=2.2)

    # Downward arrow to Inspection
    _draw_arrow(ax, 0.90, 0.63, 0.90, 0.41, color=AMBER, lw=2.2)

    # Bottom Row (Right-to-Left Feedback & Actuation)
    bot_nodes = [
        (0.76, 0.13, 0.22, 0.28, "6. Virtual Inspection", "ACCEPT  |  REVIEW  |  REJECT\n(< 82 pts or Anomaly ≥ 0.60)", RED),
        (0.49, 0.13, 0.22, 0.28, "7. AI Closed-Loop\nController", "Accepted → Hold steady\nRejected → Trigger fix", ORANGE),
        (0.24, 0.13, 0.21, 0.28, "8. Rescue vs.\nTool Swap", "W ≥ 0.85 → Replace Tool\nElse → 589-pt Grid Opt", GREEN),
        (0.02, 0.13, 0.18, 0.28, "9. Cylinder N+1\nSetpoints", "Clamped RPM & Feed\n+ oscillation damping", GREEN),
    ]
    for i, (x, y, w, h, t, s, col) in enumerate(bot_nodes):
        _draw_box(ax, x, y, w, h, t, s, border=col, title_color=col, title_fs=10.5, sub_fs=8.3, lw=2.1)
        if i < len(bot_nodes) - 1:
            nxt = bot_nodes[i + 1]
            _draw_arrow(ax, x - 0.002, y + h / 2, nxt[0] + nxt[2] + 0.002, y + h / 2, color=col, lw=2.1)

    # Feedback arrow completing loop to Step 1
    _draw_arrow(ax, 0.105, 0.41, 0.105, 0.63, color=GREEN, lw=2.5, label="REPEAT", lx=0.105, ly=0.52)

    # Center badge
    _draw_box(ax, 0.28, 0.47, 0.48, 0.10, "STATEFUL SEQUENTIAL DIGITAL TWIN  (NO DATA LEAKAGE ACROSS CYCLES)",
              "", border=BORDER, fill=CARD, title_color=WHITE, title_fs=9.5, lw=1.2)

    plt.tight_layout(pad=0.15)
    plt.savefig(ASSETS_DIR / "diagram_closed_loop_twin.png", facecolor=BG, dpi=250)
    plt.close()


def make_digital_twin_enlarged_charts():
    """Slide 13: Enlarged 2-panel dark charts from digital_twin_experiments.json."""
    with open(ROOT / "results/metrics/digital_twin_experiments.json") as f:
        dt = json.load(f)
    summary = dt["summary_by_horizon"]

    horizons = [f"{r['horizon_cylinders']} Cylinders" for r in summary]
    base_y = [r["baseline"]["yield_mean"] for r in summary]
    ai_y = [r["ai_controlled"]["yield_mean"] for r in summary]
    base_e = [r["baseline"]["total_energy_mean"] for r in summary]
    ai_e = [r["ai_controlled"]["total_energy_mean"] for r in summary]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.1), dpi=250)
    fig.patch.set_facecolor(BG)
    for ax in (ax1, ax2):
        ax.set_facecolor(CARD)
        ax.grid(axis="y", color=BORDER, linestyle="--", alpha=0.5)
        ax.tick_params(colors=WHITE, labelsize=10)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)

    x = np.arange(len(horizons))
    w = 0.34

    # Panel 1: Simulated Yield (%)
    b1 = ax1.bar(x - w / 2, base_y, width=w, color=RED, alpha=0.85, label="Unmanaged Baseline", zorder=3)
    b2 = ax1.bar(x + w / 2, ai_y, width=w, color=GREEN, label="AI Closed-Loop Digital Twin", zorder=3)
    ax1.set_xticks(x)
    ax1.set_xticklabels(horizons, fontsize=10.5, fontweight="bold")
    ax1.set_ylim(0, 114)
    ax1.set_ylabel("Simulated Production Yield (%)", color=WHITE, fontsize=10.5, fontweight="bold")
    ax1.set_title("Does Closed-Loop Control Help Yield? (Mean / 3 Seeds)", color=WHITE, fontsize=12, fontweight="bold", pad=10)
    ax1.legend(loc="upper right", facecolor=CARD_ALT, edgecolor=BORDER, labelcolor=WHITE, fontsize=9)
    for bar in b1:
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{bar.get_height():.1f}%", ha="center", color=WHITE, fontsize=9.5, fontweight="bold")
    for bar in b2:
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{bar.get_height():.1f}%", ha="center", color=GREEN, fontsize=9.5, fontweight="bold")

    # Panel 2: Simulated Energy (kWh)
    e1 = ax2.bar(x - w / 2, base_e, width=w, color=SLATE, alpha=0.85, label="Unmanaged Baseline", zorder=3)
    e2 = ax2.bar(x + w / 2, ai_e, width=w, color=CYAN, label="AI Closed-Loop Digital Twin", zorder=3)
    ax2.set_xticks(x)
    ax2.set_xticklabels(horizons, fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 78)
    ax2.set_ylabel("Total Simulated Energy (kWh)", color=WHITE, fontsize=10.5, fontweight="bold")
    ax2.set_title("Simulated Energy Consumption (-24.2% at 500 Parts)", color=WHITE, fontsize=12, fontweight="bold", pad=10)
    ax2.legend(loc="upper left", facecolor=CARD_ALT, edgecolor=BORDER, labelcolor=WHITE, fontsize=9)
    for bar in e1:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5, f"{bar.get_height():.1f}", ha="center", color=WHITE, fontsize=9.5, fontweight="bold")
    for bar in e2:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5, f"{bar.get_height():.1f}", ha="center", color=CYAN, fontsize=9.5, fontweight="bold")

    plt.tight_layout(pad=1.2)
    plt.savefig(ASSETS_DIR / "chart_dt_simulation_results.png", facecolor=BG, dpi=250)
    plt.close()


if __name__ == "__main__":
    make_system_pipeline_diagram()
    make_stacking_diagram()
    make_model_experiments_chart()
    make_worked_conformal_example()
    make_causal_dag_diagram()
    make_cate_fresh_vs_worn_chart()
    make_optimizer_workflow_diagram()
    make_closed_loop_twin_diagram()
    make_digital_twin_enlarged_charts()
    print("Generated all 9 dark-industrial visual assets in:", ASSETS_DIR)
