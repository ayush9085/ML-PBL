"""State-of-the-art predictive ML models and stacking ensembles."""

from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, ElasticNet
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    ExtraTreesRegressor,
    StackingRegressor
)
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

try:
    import xgboost as xgb
    HAS_XGB = True
except Exception:
    HAS_XGB = False


class ManufacturingPredictor:
    """Trains individual baselines and a high-performance Stacking Super Learner."""

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.models: Dict[str, Any] = {}

    def build_stacking_ensemble(self) -> StackingRegressor:
        """Constructs a multi-model cross-validated stacking regressor."""
        base_estimators = [
            ("rf", RandomForestRegressor(
                n_estimators=150, max_depth=10, min_samples_split=4, random_state=self.random_state, n_jobs=-1
            )),
            ("et", ExtraTreesRegressor(
                n_estimators=120, max_depth=10, min_samples_split=3, random_state=self.random_state, n_jobs=-1
            )),
            ("gbr", GradientBoostingRegressor(
                n_estimators=160, max_depth=4, learning_rate=0.05, subsample=0.85, random_state=self.random_state
            ))
        ]

        if HAS_XGB:
            try:
                base_estimators.append(
                    ("xgb", xgb.XGBRegressor(
                        n_estimators=150, max_depth=4, learning_rate=0.05, subsample=0.85, random_state=self.random_state
                    ))
                )
            except Exception:
                pass

        meta_learner = Ridge(alpha=0.5)
        return StackingRegressor(
            estimators=base_estimators,
            final_estimator=meta_learner,
            cv=5,
            n_jobs=-1
        )

    def train_regression_models(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_test: pd.DataFrame,
        y_test: pd.Series
    ) -> Tuple[Dict[str, Any], pd.DataFrame]:
        """Trains baselines, standalone ensembles, and the high-performance Stacking Regressor."""
        # Baseline model
        self.models["linear_baseline"] = Ridge(alpha=1.0)
        # Tree-based single models
        self.models["random_forest"] = RandomForestRegressor(
            n_estimators=120, max_depth=8, random_state=self.random_state, n_jobs=-1
        )
        self.models["gradient_boosting"] = GradientBoostingRegressor(
            n_estimators=140, max_depth=5, learning_rate=0.06, random_state=self.random_state
        )
        # Proposed Super Learner
        self.models["super_learner_stacking"] = self.build_stacking_ensemble()

        metrics_list = []
        for name, model in self.models.items():
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            mae = mean_absolute_error(y_test, preds)
            rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
            r2 = r2_score(y_test, preds)

            metrics_list.append({
                "Model": name,
                "MAE": np.round(mae, 4),
                "RMSE": np.round(rmse, 4),
                "R2_Score": np.round(r2, 4)
            })

        metrics_df = pd.DataFrame(metrics_list).sort_values(by="R2_Score", ascending=False)
        return self.models, metrics_df
