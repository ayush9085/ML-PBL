"""Conformal Prediction and Uncertainty Quantification for Manufacturing."""

from typing import Tuple, Dict, Any, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


class ManufacturingUncertaintyQuantifier:
    """Provides finite-sample valid conformal prediction intervals with coverage guarantees."""

    def __init__(self, confidence_level: float = 0.90, adaptive: bool = False):
        self.confidence_level = confidence_level
        self.alpha = 1.0 - confidence_level
        self.adaptive = adaptive
        self.base_estimator: Optional[Any] = None
        self.dispersion_estimator: Optional[Any] = None
        self.conformal_quantile: Optional[float] = None

    def fit_conformal(
        self,
        base_estimator: Any,
        X_calib: pd.DataFrame,
        y_calib: pd.Series
    ) -> Any:
        """Calibrates conformal predictor with distribution-free finite sample guarantees."""
        self.base_estimator = base_estimator
        X_calib_arr = np.asarray(X_calib)
        y_calib_arr = np.asarray(y_calib).ravel()

        preds_calib = np.asarray(base_estimator.predict(X_calib_arr)).ravel()
        raw_residuals = np.abs(y_calib_arr - preds_calib)

        if self.adaptive:
            # Split calibration: train dispersion on first half, calibrate on second
            half = len(raw_residuals) // 2
            self.dispersion_estimator = RandomForestRegressor(
                n_estimators=50, max_depth=4, random_state=42
            )
            self.dispersion_estimator.fit(X_calib_arr[:half], np.log(raw_residuals[:half] + 1e-4))
            pred_disp = np.exp(self.dispersion_estimator.predict(X_calib_arr[half:]))
            pred_disp = np.maximum(pred_disp, 0.2)
            scores = raw_residuals[half:] / pred_disp
        else:
            scores = raw_residuals

        # Finite-sample conformal quantile: ceil((n+1)(1-alpha)) / n
        n = len(scores)
        q_idx = int(np.ceil((n + 1) * (1.0 - self.alpha))) - 1
        q_idx = min(n - 1, max(0, q_idx))
        self.conformal_quantile = float(np.sort(scores)[q_idx])

        return self

    def predict_with_interval(
        self,
        X_test: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Returns predictions, lower bounds, upper bounds, and interval widths."""
        X_test_arr = np.asarray(X_test)
        y_pred = np.asarray(self.base_estimator.predict(X_test_arr)).ravel()

        if self.adaptive and self.dispersion_estimator is not None:
            pred_disp = np.exp(self.dispersion_estimator.predict(X_test_arr))
            pred_disp = np.maximum(pred_disp, 0.2)
            margin = self.conformal_quantile * pred_disp
        else:
            margin = self.conformal_quantile

        lower_bound = y_pred - margin
        upper_bound = y_pred + margin
        interval_width = upper_bound - lower_bound

        return y_pred, lower_bound, upper_bound, interval_width

    def evaluate_coverage(
        self,
        y_true: pd.Series,
        lower_bound: np.ndarray,
        upper_bound: np.ndarray
    ) -> Dict[str, float]:
        """Calculates exact empirical coverage and interval efficiency."""
        y_true_arr = np.asarray(y_true).ravel()
        covered = (y_true_arr >= lower_bound) & (y_true_arr <= upper_bound)
        empirical_coverage = float(np.mean(covered))
        mean_width = float(np.mean(upper_bound - lower_bound))
        median_width = float(np.median(upper_bound - lower_bound))

        return {
            "Target_Coverage": self.confidence_level,
            "Empirical_Coverage": round(empirical_coverage, 4),
            "Mean_Interval_Width": round(mean_width, 4),
            "Median_Interval_Width": round(median_width, 4)
        }
