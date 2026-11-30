"""Distribution Shift and Out-Of-Distribution (OOD) Stress-Testing Engine."""

from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


class DistributionShiftStressTester:
    """Simulates real shopfloor operational drift (severe wear & thermal spikes)

    and evaluates conformal prediction interval expansion and early anomaly detection.
    """

    def __init__(self, uncertainty_quantifier: Any):
        self.uq = uncertainty_quantifier

    def evaluate_under_covariate_shift(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        wear_threshold: float = 0.70
    ) -> Dict[str, Any]:
        """Compares nominal test components vs severe degradation distribution shift."""
        is_shifted = (X_test["tool_wear_index"] > wear_threshold).values

        # In-distribution (Nominal) evaluation
        X_nominal = X_test[~is_shifted]
        y_nominal = y_test[~is_shifted]
        _, low_nom, up_nom, w_nom = self.uq.predict_with_interval(X_nominal)
        nom_cov = self.uq.evaluate_coverage(y_nominal, low_nom, up_nom)

        # Out-of-distribution (Shifted) evaluation
        X_shifted = X_test[is_shifted]
        y_shifted = y_test[is_shifted]
        _, low_shift, up_shift, w_shift = self.uq.predict_with_interval(X_shifted)
        shift_cov = self.uq.evaluate_coverage(y_shifted, low_shift, up_shift)

        # Measure interval expansion ratio
        mean_w_nom = float(np.mean(w_nom))
        mean_w_shift = float(np.mean(w_shift))
        expansion_ratio = round(mean_w_shift / (mean_w_nom + 1e-6), 2)

        # OOD Anomaly Detection via Conformal Interval Width
        _, _, _, all_widths = self.uq.predict_with_interval(X_test)
        if len(np.unique(is_shifted)) > 1:
            ood_auc = float(roc_auc_score(is_shifted, all_widths))
        else:
            ood_auc = 1.0

        return {
            "nominal_sample_count": int(len(X_nominal)),
            "nominal_coverage": nom_cov["Empirical_Coverage"],
            "nominal_mean_width": round(mean_w_nom, 3),
            "shifted_sample_count": int(len(X_shifted)),
            "shifted_coverage": shift_cov["Empirical_Coverage"],
            "shifted_mean_width": round(mean_w_shift, 3),
            "interval_expansion_ratio": expansion_ratio,
            "ood_detection_roc_auc": round(ood_auc, 4)
        }
