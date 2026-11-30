"""Generates all 8 research Jupyter notebooks with robust paths and correct keys."""

import json
import os

def create_notebook(filename, cells):
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12.0"}
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)

def md(source):
    return {"cell_type": "markdown", "metadata": {}, "source": [source]}

def code(source):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [source]}

notebooks_dir = "notebooks"
os.makedirs(notebooks_dir, exist_ok=True)

path_setup = (
    "import sys, os\n"
    "for p in ['.', '..', '../..']:\n"
    "    if os.path.exists(os.path.join(p, 'src')) and p not in sys.path:\n"
    "        sys.path.insert(0, p)\n"
    "proc_dir = 'data/processed' if os.path.exists('data/processed') else '../data/processed'\n"
    "res_dir = 'results' if os.path.exists('results') else '../results'\n"
)

# 01 Data Exploration
create_notebook(
    f"{notebooks_dir}/01_data_exploration.ipynb",
    [
        md("# 01 - Exploratory Data Analysis & Traceability (CiP-DMD)\nExplores multi-stage manufacturing telemetry, distributions, and continuous quality targets."),
        code(path_setup + "from src.preprocessing.data_loader import CiPDataLoader\nimport pandas as pd\n\nloader = CiPDataLoader(processed_dir=proc_dir)\ndf = loader.load_processed_data()\ndf.head()"),
        code("df.info()\ndf.describe()")
    ]
)

# 02 Preprocessing
create_notebook(
    f"{notebooks_dir}/02_preprocessing.ipynb",
    [
        md("# 02 - Physics-Informed Feature Engineering & Pipeline\nConstructs Specific Cutting Energy (SCE), vibration-temperature coupling, and tool stress proxies."),
        code(path_setup + "from src.preprocessing.data_loader import CiPDataLoader\nfrom src.features.feature_pipeline import ManufacturingFeaturePipeline\n\nloader = CiPDataLoader(processed_dir=proc_dir)\ndf = loader.load_processed_data()\npipeline = ManufacturingFeaturePipeline()\nX, y, cols = pipeline.get_feature_matrix(df, target_col='quality_score')\nprint(f'Engineered {X.shape[1]} features across {len(X)} samples.')\nX.head()")
    ]
)

# 03 Baseline Models
create_notebook(
    f"{notebooks_dir}/03_baseline_models.ipynb",
    [
        md("# 03 - Predictive ML Baselines & Stacking Super Learner (RQ1)\nEvaluates Linear Baselines, Random Forest, Gradient Boosting, and Stacking Regressor on holdout test data."),
        code(path_setup + "from sklearn.model_selection import train_test_split\nfrom src.preprocessing.data_loader import CiPDataLoader\nfrom src.features.feature_pipeline import ManufacturingFeaturePipeline\nfrom src.models.predictive_models import ManufacturingPredictor\n\ndf = CiPDataLoader(processed_dir=proc_dir).load_processed_data()\nX, y, cols = ManufacturingFeaturePipeline().get_feature_matrix(df)\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n\npredictor = ManufacturingPredictor()\nmodels, metrics = predictor.train_regression_models(X_train, y_train, X_test, y_test)\nmetrics")
    ]
)

# 04 Uncertainty
create_notebook(
    f"{notebooks_dir}/04_uncertainty.ipynb",
    [
        md("# 04 - Conformal Prediction & Uncertainty Quantification (RQ2)\nCalibrates split conformal prediction intervals and evaluates empirical coverage at 90% nominal confidence."),
        code(path_setup + "from sklearn.model_selection import train_test_split\nfrom src.preprocessing.data_loader import CiPDataLoader\nfrom src.features.feature_pipeline import ManufacturingFeaturePipeline\nfrom src.models.predictive_models import ManufacturingPredictor\nfrom src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier\n\ndf = CiPDataLoader(processed_dir=proc_dir).load_processed_data()\nX, y, cols = ManufacturingFeaturePipeline().get_feature_matrix(df)\nX_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.4, random_state=42)\nX_calib, X_test, y_calib, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)\n\nmodels, _ = ManufacturingPredictor().train_regression_models(X_train, y_train, X_test, y_test)\nuq = ManufacturingUncertaintyQuantifier(confidence_level=0.90)\nuq.fit_conformal(models['super_learner_stacking'], X_calib, y_calib)\ny_pred, lower, upper, width = uq.predict_with_interval(X_test)\ncoverage_res = uq.evaluate_coverage(y_test, lower, upper)\nprint('Conformal Prediction Results (90% Nominal Confidence):', coverage_res)")
    ]
)

# 05 Causal Analysis
create_notebook(
    f"{notebooks_dir}/05_causal_analysis.ipynb",
    [
        md("# 05 - Causal DAG Definition & Backdoor Adjustment (RQ3)\nDistinguishes associational correlation from true interventional impact using Pearl's do-calculus and DoWhy."),
        code(path_setup + "from src.preprocessing.data_loader import CiPDataLoader\nfrom src.causal.causal_engine import ManufacturingCausalEngine\n\ndf = CiPDataLoader(processed_dir=proc_dir).load_processed_data()\ncausal_engine = ManufacturingCausalEngine()\nres = causal_engine.estimate_treatment_effect(df, treatment='milling_feed_rate', outcome='quality_score')\nprint('DoWhy Causal Estimation & Random Common Cause Refutation:', res)")
    ]
)

# 06 Counterfactuals
create_notebook(
    f"{notebooks_dir}/06_counterfactuals.ipynb",
    [
        md("# 06 - Counterfactual Scenario Simulation (RQ4)\nSimulates expected quality outcome under hypothetical machine parameter shifts."),
        code(path_setup + "from src.preprocessing.data_loader import CiPDataLoader\nfrom src.features.feature_pipeline import ManufacturingFeaturePipeline\nfrom src.models.predictive_models import ManufacturingPredictor\nfrom src.optimization.counterfactual_optimizer import ProcessOptimizer\nfrom sklearn.model_selection import train_test_split\n\ndf = CiPDataLoader(processed_dir=proc_dir).load_processed_data()\nX, y, cols = ManufacturingFeaturePipeline().get_feature_matrix(df)\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\nmodels, _ = ManufacturingPredictor().train_regression_models(X_train, y_train, X_test, y_test)\noptimizer = ProcessOptimizer(models['super_learner_stacking'], cols)\n\nsample = X.iloc[5]\nsim = optimizer.simulate_counterfactual(sample, {'milling_feed_rate': 185.0})\nprint('Counterfactual Simulation Result:', sim)")
    ]
)

# 07 Optimization
create_notebook(
    f"{notebooks_dir}/07_optimization.ipynb",
    [
        md("# 07 - Constrained Process Optimization & Interventions (RQ4)\nPrescribes feasible, machine-safe parameter modifications within industrial kinematic limits."),
        code(path_setup + "from src.preprocessing.data_loader import CiPDataLoader\nfrom src.features.feature_pipeline import ManufacturingFeaturePipeline\nfrom src.models.predictive_models import ManufacturingPredictor\nfrom src.optimization.counterfactual_optimizer import ProcessOptimizer\nfrom sklearn.model_selection import train_test_split\n\ndf = CiPDataLoader(processed_dir=proc_dir).load_processed_data()\nX, y, cols = ManufacturingFeaturePipeline().get_feature_matrix(df)\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\nmodels, _ = ManufacturingPredictor().train_regression_models(X_train, y_train, X_test, y_test)\noptimizer = ProcessOptimizer(models['super_learner_stacking'], cols)\n\nsample = X.iloc[15]\nrec = optimizer.recommend_optimal_intervention(sample)\nprint('Optimal Machine Intervention Recommendation:', rec)")
    ]
)

# 08 Ablation & Explainability
create_notebook(
    f"{notebooks_dir}/08_ablation_explainability.ipynb",
    [
        md("# 08 - Ablation Study, Cross-Validation & Causal Diagnostics\nEmpirical validation of 5-tier ablation study, 5-fold cross-validation, and the 'Correlation Trap'."),
        code(path_setup + "import json\nimport pandas as pd\nfrom IPython.display import display, Image\n\nwith open(os.path.join(res_dir, 'metrics/cross_validation_results.json')) as f:\n    cv_df = pd.DataFrame(json.load(f))\nprint('=== 5-FOLD CROSS-VALIDATION BENCHMARK (MEAN ± STD) ===')\ndisplay(cv_df)"),
        code("with open(os.path.join(res_dir, 'metrics/ablation_study_results.json')) as f:\n    ablation_df = pd.DataFrame(json.load(f))\nprint('=== 5-TIER ABLATION STUDY ===')\ndisplay(ablation_df)"),
        code("print('=== SHAP CORRELATION TRAP VS CAUSAL REALITY ===')\ndisplay(Image(filename=os.path.join(res_dir, 'figures/03_shap_vs_causal_correlation_trap.png')))\nprint('=== ACTUAL VS PREDICTED & RESIDUALS ===')\ndisplay(Image(filename=os.path.join(res_dir, 'figures/06_actual_vs_predicted_and_residuals.png')))\nprint('=== CONFORMAL CALIBRATION CURVE ===')\ndisplay(Image(filename=os.path.join(res_dir, 'figures/07_conformal_calibration_curve.png')))")
    ]
)

print("All 8 notebooks generated successfully.")
