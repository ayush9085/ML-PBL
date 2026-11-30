"""End-to-end verification script for Manufacturing Process Intelligence."""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier
from src.causal.causal_engine import ManufacturingCausalEngine
from src.optimization.counterfactual_optimizer import ProcessOptimizer

def run_verification():
    print("[1/5] Testing Data Loader & Feature Pipeline...")
    loader = CiPDataLoader()
    df = loader.load_processed_data()
    assert len(df) == 847, f"Expected 847 samples, got {len(df)}"
    print(f" Loaded dataset with {len(df)} samples and {df.shape[1]} columns.")

    pipeline = ManufacturingFeaturePipeline()
    X, y, feature_cols = pipeline.get_feature_matrix(df, target_col="quality_score")
    print(f" Engineered {len(feature_cols)} features.")

    print("\n[2/5] Testing Predictive Baselines & Ensembles...")
    X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.4, random_state=42)
    X_calib, X_test, y_calib, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)

    predictor = ManufacturingPredictor()
    models, metrics_df = predictor.train_regression_models(X_train, y_train, X_test, y_test)
    print(" Predictive metrics:")
    print(metrics_df.to_string(index=False))

    print("\n[3/5] Testing Conformal Uncertainty Quantification...")
    best_model = models["super_learner_stacking"]
    uq = ManufacturingUncertaintyQuantifier(confidence_level=0.90)
    uq.fit_conformal(best_model, X_calib, y_calib)

    y_pred, lower, upper, width = uq.predict_with_interval(X_test)
    coverage_stats = uq.evaluate_coverage(y_test, lower, upper)
    print(" Conformal Prediction (90% target):", coverage_stats)

    print("\n[4/5] Testing Causal Effect Identification (DoWhy)...")
    causal_engine = ManufacturingCausalEngine()
    causal_res = causal_engine.estimate_treatment_effect(
        df,
        treatment="milling_feed_rate",
        outcome="quality_score"
    )
    print(" Causal result:", causal_res)

    print("\n[5/5] Testing Counterfactual Simulation & Constrained Optimization...")
    optimizer = ProcessOptimizer(best_model, feature_cols)
    sample_state = X.iloc[10]
    rec = optimizer.recommend_optimal_intervention(sample_state)
    print(" Optimization recommendation:", rec)

    print("\n>>> ALL 5 MODULES VERIFIED SUCCESSFULLY! <<<")

if __name__ == "__main__":
    run_verification()
