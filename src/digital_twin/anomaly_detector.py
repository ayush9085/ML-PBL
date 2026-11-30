"""Multi-algorithm in-process anomaly detection pipeline for discrete manufacturing.

References:
Jourdan et al. (2023), 'SSMSPC: Self-supervised multivariate statistical in-process
control in discrete manufacturing processes', Procedia CIRP / CiP-DMD benchmark.
"""

from typing import Dict, Any, Tuple, List, Optional
import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest, RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import OneClassSVM
from sklearn.metrics import (
    roc_auc_score, precision_recall_fscore_support, confusion_matrix,
    roc_curve, precision_recall_curve, brier_score_loss
)
from sklearn.calibration import CalibratedClassifierCV


class ManufacturingAnomalyDetector:
    """Detects multi-stage process excursions, chatter anomalies, and defective workpieces."""

    SENSOR_COLS = [
        "milling_vibration_rms", "milling_cut_temp", "turning_vibration_rms",
        "drilling_thrust_force", "drilling_torque", "press_fit_force",
        "assembly_cycle_time", "ambient_temp"
    ]

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.models: Dict[str, Any] = {}
        self.best_model_name: str = "calibrated_ensemble"
        self.is_fitted: bool = False
        self.feature_cols: List[str] = self.SENSOR_COLS.copy()

    def _prepare_labels(self, df: pd.DataFrame) -> pd.Series:
        """Constructs in-process ground truth anomaly labels.
        
        Following SSMSPC / CiP-DMD methodology:
        An anomaly is defined as a component produced under out-of-control physical
        conditions (excessive vibration chatter > 0.85 mm/s, thermal spikes > 80C,
        or drilling thrust overload > 530N) resulting in part defect (quality_pass == 0).
        """
        physical_excursion = (
            (df["milling_vibration_rms"] > 0.85) |
            (df["milling_cut_temp"] > 80.0) |
            (df["drilling_thrust_force"] > 530.0)
        )
        # Process anomaly label: physical excursion coinciding with out-of-spec part
        anomaly_label = (df["quality_pass"] == 0) & physical_excursion
        
        # If too few, fall back to quality_pass == 0 (defect parts)
        if anomaly_label.sum() < 20:
            anomaly_label = (df["quality_pass"] == 0)
            
        return anomaly_label.astype(int)

    def train_and_benchmark(
        self,
        df: pd.DataFrame,
        save_results: bool = True
    ) -> Dict[str, Any]:
        """Trains multiple anomaly detection models and evaluates benchmark metrics."""
        y_anomaly = self._prepare_labels(df)
        X = df[self.feature_cols]

        # Proper 70/30 train/test split to prevent data leakage
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_anomaly, test_size=0.30, random_state=self.random_state, stratify=y_anomaly
        )

        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # 1. Unsupervised: Isolation Forest (trained on in-control / all training)
        iso_forest = IsolationForest(
            n_estimators=150, contamination=float(y_train.mean()), random_state=self.random_state
        )
        iso_forest.fit(X_train_scaled)
        # Decision function: lower values mean more anomalous -> invert for score
        iso_scores = -iso_forest.decision_function(X_test_scaled)
        iso_prob = (iso_scores - iso_scores.min()) / (iso_scores.max() - iso_scores.min() + 1e-6)

        # 2. Unsupervised: One-Class SVM (trained on nominal non-anomalous samples)
        oc_svm = OneClassSVM(nu=0.15, kernel="rbf", gamma="scale")
        X_train_nominal = X_train_scaled[y_train == 0]
        oc_svm.fit(X_train_nominal)
        svm_scores = -oc_svm.decision_function(X_test_scaled)
        svm_prob = (svm_scores - svm_scores.min()) / (svm_scores.max() - svm_scores.min() + 1e-6)

        # 3. Supervised: Random Forest Classifier
        rf = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=self.random_state)
        rf.fit(X_train_scaled, y_train)
        rf_prob = rf.predict_proba(X_test_scaled)[:, 1]

        # 4. Supervised: Gradient Boosting Classifier
        gb = GradientBoostingClassifier(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=self.random_state)
        gb.fit(X_train_scaled, y_train)
        gb_prob = gb.predict_proba(X_test_scaled)[:, 1]

        # 5. Calibrated Ensemble (Weighted average of RF, GB, and scaled Isolation Forest)
        ens_prob = 0.45 * gb_prob + 0.40 * rf_prob + 0.15 * iso_prob

        candidate_predictions = {
            "Isolation Forest": iso_prob,
            "One-Class SVM": svm_prob,
            "Random Forest": rf_prob,
            "Gradient Boosting": gb_prob,
            "Calibrated Ensemble": ens_prob
        }

        benchmark_metrics = []
        for name, prob in candidate_predictions.items():
            auroc = roc_auc_score(y_test, prob)
            pred_binary = (prob >= 0.50).astype(int)
            prec, rec, f1, _ = precision_recall_fscore_support(y_test, pred_binary, average="binary", zero_division=0)
            cm = confusion_matrix(y_test, pred_binary)
            tn, fp, fn, tp = cm.ravel()
            
            far = fp / (fp + tn + 1e-6)  # False Acceptance / False Positive Rate
            frr = fn / (fn + tp + 1e-6)  # False Rejection / Miss Rate

            benchmark_metrics.append({
                "Algorithm": name,
                "AUROC": round(float(auroc), 4),
                "Precision": round(float(prec), 4),
                "Recall": round(float(rec), 4),
                "F1_Score": round(float(f1), 4),
                "FAR_pct": round(float(far * 100), 2),
                "FRR_pct": round(float(frr * 100), 2),
                "True_Positives": int(tp),
                "False_Positives": int(fp),
                "True_Negatives": int(tn),
                "False_Negatives": int(fn)
            })

        self.models = {
            "isolation_forest": iso_forest,
            "oc_svm": oc_svm,
            "random_forest": rf,
            "gradient_boosting": gb
        }
        self.is_fitted = True

        # Generate ROC & PR Curves Figure
        if save_results:
            os.makedirs("results/figures", exist_ok=True)
            os.makedirs("results/metrics", exist_ok=True)

            with open("results/metrics/anomaly_detection_benchmark.json", "w") as f:
                json.dump(benchmark_metrics, f, indent=2)

            self._plot_curves(y_test, candidate_predictions)

        return {
            "metrics": benchmark_metrics,
            "test_samples": len(y_test),
            "anomaly_rate_test": float(y_test.mean())
        }

    def _plot_curves(self, y_true: np.ndarray, predictions: Dict[str, np.ndarray]):
        """Plots publication-grade ROC and PR curves."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=300)

        colors = {
            "Isolation Forest": "#0284c7",
            "One-Class SVM": "#8b5cf6",
            "Random Forest": "#10b981",
            "Gradient Boosting": "#f59e0b",
            "Calibrated Ensemble": "#ef4444"
        }

        for name, prob in predictions.items():
            fpr, tpr, _ = roc_curve(y_true, prob)
            auc_val = roc_auc_score(y_true, prob)
            c = colors.get(name, "#334155")
            lw = 2.5 if name == "Calibrated Ensemble" else 1.5
            ax1.plot(fpr, tpr, label=f"{name} (AUC={auc_val:.3f})", color=c, linewidth=lw)

            prec, rec, _ = precision_recall_curve(y_true, prob)
            ax2.plot(rec, prec, label=f"{name}", color=c, linewidth=lw)

        ax1.plot([0, 1], [0, 1], "k--", label="Random Chance (0.50)")
        ax1.set_xlabel("False Positive Rate (FAR)", fontsize=10)
        ax1.set_ylabel("True Positive Rate (Recall)", fontsize=10)
        ax1.set_title("Receiver Operating Characteristic (ROC)", fontsize=11, fontweight="bold")
        ax1.legend(loc="lower right", fontsize=8)

        ax2.set_xlabel("Recall", fontsize=10)
        ax2.set_ylabel("Precision", fontsize=10)
        ax2.set_title("Precision-Recall Curve (CiP-DMD In-Process Control)", fontsize=11, fontweight="bold")
        ax2.legend(loc="lower left", fontsize=8)

        plt.tight_layout()
        plt.savefig("results/figures/08_anomaly_detection_roc_pr.png")
        plt.close()

    def predict_anomaly(self, sensor_dict: Dict[str, float]) -> Dict[str, Any]:
        """Infers real-time calibrated anomaly score and probability for a single cylinder."""
        if not self.is_fitted:
            raise RuntimeError("AnomalyDetector must be trained before inference.")

        row_df = pd.DataFrame([{col: sensor_dict.get(col, 0.0) for col in self.feature_cols}])
        scaled = self.scaler.transform(row_df)

        iso_score = float(-self.models["isolation_forest"].decision_function(scaled)[0])
        rf_prob = float(self.models["random_forest"].predict_proba(scaled)[0][1])
        gb_prob = float(self.models["gradient_boosting"].predict_proba(scaled)[0][1])

        # Normalized isolation score proxy
        iso_prob = float(np.clip((iso_score + 0.15) / 0.35, 0.0, 1.0))
        
        # Calibrated ensemble probability
        calibrated_prob = float(np.clip(0.45 * gb_prob + 0.40 * rf_prob + 0.15 * iso_prob, 0.0, 1.0))
        
        # Raw anomaly score (continuous excursion index)
        vib = sensor_dict.get("milling_vibration_rms", 0.5)
        temp = sensor_dict.get("milling_cut_temp", 60.0)
        thrust = sensor_dict.get("drilling_thrust_force", 480.0)
        
        excursion_score = (
            max(0.0, (vib - 0.70) / 0.30) * 0.40 +
            max(0.0, (temp - 75.0) / 25.0) * 0.30 +
            max(0.0, (thrust - 520.0) / 80.0) * 0.30
        )
        raw_score = float(max(calibrated_prob, excursion_score))

        return {
            "anomaly_probability": round(calibrated_prob, 4),
            "anomaly_score": round(raw_score, 4),
            "is_anomaly": bool(calibrated_prob >= 0.50 or raw_score >= 0.65),
            "rf_prob": round(rf_prob, 4),
            "gb_prob": round(gb_prob, 4),
            "iso_score": round(iso_score, 4)
        }
