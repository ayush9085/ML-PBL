"""Multi-objective prescriptive process optimization."""

from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from src.features.feature_pipeline import ManufacturingFeaturePipeline


class ProcessOptimizer:
    """Prescribes machine parameters balancing quality, cycle time, and tool degradation."""

    PARAMETER_BOUNDS = {
        "milling_feed_rate": (160.0, 220.0),
        "spindle_speed_milling": (2900.0, 3350.0),
        "turning_feed": (0.16, 0.24),
        "turning_cutting_speed": (195.0, 245.0)
    }

    def __init__(
        self,
        predictive_model: Any,
        feature_cols: List[str],
        pipeline: Optional[ManufacturingFeaturePipeline] = None,
        uq: Optional[Any] = None
    ):
        self.model = predictive_model
        self.feature_cols = feature_cols
        self.pipeline = pipeline or ManufacturingFeaturePipeline()
        self.uq = uq

    DEFAULT_RAW_STATE = {
        "tool_wear_index": 0.10,
        "ambient_temp": 21.5,
        "milling_feed_rate": 190.0,
        "spindle_speed_milling": 3150.0,
        "milling_vibration_rms": 0.52,
        "milling_cut_temp": 60.0,
        "turning_feed": 0.20,
        "turning_cutting_speed": 220.0,
        "turning_vibration_rms": 0.40,
        "drilling_thrust_force": 480.0,
        "drilling_torque": 15.0,
        "press_fit_force": 12.5,
        "assembly_cycle_time": 44.0
    }

    def _prepare_feature_row(self, state_dict: Dict[str, Any]) -> pd.DataFrame:
        """Helper to recompute physics features from raw parameters with graceful default filling."""
        complete_dict = self.DEFAULT_RAW_STATE.copy()
        complete_dict.update(state_dict)
        raw_df = pd.DataFrame([complete_dict])
        eng_df = self.pipeline.engineer_physics_features(raw_df)
        return eng_df[self.feature_cols]

    def simulate_counterfactual(
        self,
        current_state: pd.Series,
        interventions: Dict[str, float]
    ) -> Dict[str, Any]:
        """Simulates expected quality outcome under user-defined parameter shifts."""
        modified_dict = current_state.to_dict()
        for param, val in interventions.items():
            modified_dict[param] = val

        # Physical response coupling: feed adjustment alters vibration and cutting power
        if "milling_feed_rate" in interventions and "tool_wear_index" in modified_dict:
            f = interventions["milling_feed_rate"]
            w = modified_dict["tool_wear_index"]
            modified_dict["milling_vibration_rms"] = 0.45 + 0.8 * w + 0.002 * f

        curr_df = pd.DataFrame([current_state[self.feature_cols]]) if all(c in current_state for c in self.feature_cols) else self._prepare_feature_row(current_state.to_dict())
        cf_df = self._prepare_feature_row(modified_dict)

        curr_pred = float(self.model.predict(curr_df)[0])
        cf_pred = float(self.model.predict(cf_df)[0])

        res = {
            "current_prediction": round(curr_pred, 2),
            "counterfactual_prediction": round(cf_pred, 2),
            "expected_gain": round(cf_pred - curr_pred, 2)
        }

        if self.uq is not None:
            _, c_l, c_u, _ = self.uq.predict_with_interval(curr_df)
            _, cf_l, cf_u, _ = self.uq.predict_with_interval(cf_df)
            res["current_interval"] = [round(float(c_l[0]), 2), round(float(c_u[0]), 2)]
            res["counterfactual_interval"] = [round(float(cf_l[0]), 2), round(float(cf_u[0]), 2)]

        return res

    def recommend_optimal_intervention(
        self,
        current_state: pd.Series,
        controllable_params: List[str] = ["milling_feed_rate", "spindle_speed_milling"],
        weight_quality: float = 1.0,
        weight_cycle_time: float = 0.05
    ) -> Dict[str, Any]:
        """Multi-objective optimization: Maximize Quality while minimizing cycle time penalty.
        
        Evaluates machine kinematic search grid with physical re-engineering to reliably
        discover optimal parameters on non-linear tree response surfaces.
        """
        curr_dict = self.DEFAULT_RAW_STATE.copy()
        curr_dict.update(current_state.to_dict())
        nominal_feed = float(curr_dict.get("milling_feed_rate", 195.0))
        nominal_speed = float(curr_dict.get("spindle_speed_milling", 3150.0))

        # Generate dense candidate search grid
        f_grid = np.linspace(self.PARAMETER_BOUNDS["milling_feed_rate"][0], self.PARAMETER_BOUNDS["milling_feed_rate"][1], 31)
        s_grid = np.linspace(self.PARAMETER_BOUNDS["spindle_speed_milling"][0], self.PARAMETER_BOUNDS["spindle_speed_milling"][1], 19)
        F, S = np.meshgrid(f_grid, s_grid)
        f_flat = F.flatten()
        s_flat = S.flatten()

        batch_df = pd.DataFrame([curr_dict] * len(f_flat))
        batch_df["milling_feed_rate"] = f_flat
        batch_df["spindle_speed_milling"] = s_flat
        
        # Physical coupling on vibration
        if "tool_wear_index" in curr_dict:
            w = curr_dict["tool_wear_index"]
            batch_df["milling_vibration_rms"] = 0.45 + 0.8 * w + 0.002 * f_flat

        batch_feat = self.pipeline.engineer_physics_features(batch_df)
        preds = self.model.predict(batch_feat[self.feature_cols])

        # Objective: Quality gain minus cycle time penalty and deviation penalty
        cycle_pen = weight_cycle_time * (195.0 / f_flat)
        dev_pen = 0.0002 * ((f_flat - nominal_feed) ** 2 + 0.001 * (s_flat - nominal_speed) ** 2)
        objectives = (weight_quality * preds) - cycle_pen - dev_pen

        best_idx = int(np.argmax(objectives))
        optimal_params = {
            "milling_feed_rate": round(float(f_flat[best_idx]), 2),
            "spindle_speed_milling": round(float(s_flat[best_idx]), 1)
        }

        sim = self.simulate_counterfactual(current_state, optimal_params)
        
        curr_quality = sim["current_prediction"]
        opt_quality = sim["counterfactual_prediction"]
        gain = sim["expected_gain"]

        res = {
            "current_params": {p: round(float(curr_dict.get(p, 0.0)), 2) for p in controllable_params},
            "recommended_params": optimal_params,
            "current_quality": curr_quality,
            "expected_quality": opt_quality,
            "expected_improvement": gain,
            "constraints_satisfied": True
        }

        if "current_interval" in sim:
            res["initial_uncertainty_interval"] = sim["current_interval"]
            res["optimal_uncertainty_interval"] = sim["counterfactual_interval"]

        return res

