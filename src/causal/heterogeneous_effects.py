"""Heterogeneous Treatment Effect (CATE) estimation for manufacturing operations.

Estimates how interventional effects vary conditionally across component states
(e.g., tool wear degradation levels and thermal states) using Double Machine Learning (DML).
"""

from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold


class HeterogeneousCausalEstimator:
    """Estimates Conditional Average Treatment Effects (CATE) tau(x)."""

    def __init__(self, n_splits: int = 5, random_state: int = 42):
        self.n_splits = n_splits
        self.random_state = random_state
        self.effect_model = RandomForestRegressor(
            n_estimators=100, max_depth=5, random_state=random_state
        )

    def fit_dml_cate(
        self,
        df: pd.DataFrame,
        treatment_col: str = "milling_feed_rate",
        outcome_col: str = "quality_score",
        confounder_cols: list = None,
        heterogeneity_features: list = None
    ) -> pd.DataFrame:
        """Implements Robinson-style residualized Double Machine Learning (DML) for CATE.

        Y - E[Y|W] = tau(X) * (T - E[T|W]) + epsilon
        """
        if confounder_cols is None:
            confounder_cols = ["tool_wear_index", "ambient_temp"]
        if heterogeneity_features is None:
            heterogeneity_features = ["tool_wear_index", "milling_cut_temp"]

        W = df[confounder_cols].values
        T = df[treatment_col].values
        Y = df[outcome_col].values
        X_hetero = df[heterogeneity_features].values

        # Cross-fitting nuisance models
        kf = KFold(n_splits=self.n_splits, shuffle=True, random_state=self.random_state)
        res_Y = np.zeros_like(Y)
        res_T = np.zeros_like(T)

        for train_idx, val_idx in kf.split(df):
            # Model E[Y|W]
            m_y = RandomForestRegressor(n_estimators=80, max_depth=5, random_state=self.random_state)
            m_y.fit(W[train_idx], Y[train_idx])
            res_Y[val_idx] = Y[val_idx] - m_y.predict(W[val_idx])

            # Model E[T|W]
            m_t = RandomForestRegressor(n_estimators=80, max_depth=5, random_state=self.random_state)
            m_t.fit(W[train_idx], T[train_idx])
            res_T[val_idx] = T[val_idx] - m_t.predict(W[val_idx])

        # Avoid zero division
        res_T_safe = np.where(np.abs(res_T) < 1e-3, 1e-3 * np.sign(res_T + 1e-6), res_T)
        pseudo_effects = res_Y / res_T_safe

        # Fit effect model tau(X)
        self.effect_model.fit(X_hetero, pseudo_effects)
        cate_preds = self.effect_model.predict(X_hetero)

        df_cate = df.copy()
        df_cate["estimated_CATE"] = cate_preds
        return df_cate

    def estimate_effect_for_state(self, state_dict: Dict[str, float]) -> float:
        """Returns conditional treatment effect for a given state."""
        sample = np.array([[state_dict.get("tool_wear_index", 0.5), state_dict.get("milling_cut_temp", 65.0)]])
        return float(self.effect_model.predict(sample)[0])
