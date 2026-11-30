"""Generates Notebook 08: Ablation, Explainability & Diagnostics."""

import json

cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# 08 - Ablation Study, Cross-Validation & Causal Diagnostics\n",
            "**Research Questions Addressed: RQ1 (Performance), RQ2 (UQ), RQ3 (Causality), RQ4 (Optimization)**\n",
            "\n",
            "This notebook provides the core empirical proofs and diagnostic benchmarks:\n",
            "1. **5-Fold Cross-Validation (Mean ± Std)** across all predictive models.\n",
            "2. **5-Tier Ablation Study** proving the exact contribution of Physics Features, Stacking, Conformal UQ, and Causal Adjustment.\n",
            "3. **SHAP vs. Causal ATE Analysis** demonstrating the empirical 'Correlation Trap'.\n",
            "4. **Actual vs. Predicted and Residual Distribution Diagnostics**.\n",
            "5. **Conformal Calibration Curve** verifying empirical coverage across 80%, 85%, 90%, and 95% nominal confidence tiers.\n",
            "6. **Prescriptive Parameter Optimization (Before vs. After)**."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import sys\n",
            "sys.path.append('..')\n",
            "import json\n",
            "import numpy as np\n",
            "import pandas as pd\n",
            "import matplotlib.pyplot as plt\n",
            "from IPython.display import display, Image\n",
            "\n",
            "from src.preprocessing.data_loader import CiPDataLoader\n",
            "from src.features.feature_pipeline import ManufacturingFeaturePipeline\n",
            "\n",
            "df = CiPDataLoader(processed_dir='../data/processed').load_processed_data()\n",
            "print(f'Loaded CiP-DMD benchmark: {len(df)} samples, {df.shape[1]} columns.')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 1. 5-Fold Cross-Validation Benchmark (Mean ± Std)\n",
            "Proves model generalization stability across the entire 847-component dataset."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "with open('../results/metrics/cross_validation_results.json') as f:\n",
            "    cv_data = json.load(f)\n",
            "cv_df = pd.DataFrame(cv_data)\n",
            "display(cv_df)"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 2. 5-Tier Ablation Study\n",
            "Directly validates the step-by-step contribution of each framework layer."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "with open('../results/metrics/ablation_study_results.json') as f:\n",
            "    ablation_data = json.load(f)\n",
            "ablation_df = pd.DataFrame(ablation_data)\n",
            "display(ablation_df)"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 3. The Correlation Trap: SHAP / Correlation vs. Causal Interventional Effect\n",
            "Shows why standard ML feature importance produces dangerous recommendations."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "Image(filename='../results/figures/03_shap_vs_causal_correlation_trap.png')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 4. Actual vs. Predicted & Residual Distribution Analysis\n",
            "Checks regression linearity and tests for zero-mean, non-skewed residual distribution."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "Image(filename='../results/figures/06_actual_vs_predicted_and_residuals.png')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 5. Conformal Prediction Calibration Curve & Efficiency\n",
            "Validates finite-sample distribution-free coverage against nominal confidence targets."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "Image(filename='../results/figures/07_conformal_calibration_curve.png')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 6. Prescriptive Optimization Case Studies (Before vs. After)\n",
            "Demonstrates real degraded cylinders restored to compliance under kinematic constraints."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "with open('../results/metrics/optimization_case_studies.json') as f:\n",
            "    opt_cases = json.load(f)\n",
            "opt_df = pd.DataFrame(opt_cases)\n",
            "display(opt_df)"
        ]
    }
]

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12.0"}
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

with open("notebooks/08_ablation_explainability.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=2)

print("Notebook 08 created successfully.")
