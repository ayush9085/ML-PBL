"""Causal Graph Definition and Treatment Effect Estimation using DoWhy."""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from dowhy import CausalModel


class ManufacturingCausalEngine:
    """Manages structural causal models (SCMs), graph definition, and causal effect estimation."""

    @staticmethod
    def get_domain_causal_graph() -> str:
        """Returns domain-informed DAG for the multi-stage cylinder manufacturing process."""
        return """
        digraph {
            tool_wear_index -> milling_feed_rate;
            tool_wear_index -> spindle_speed_milling;
            tool_wear_index -> milling_vibration_rms;
            tool_wear_index -> milling_cut_temp;
            tool_wear_index -> drilling_thrust_force;
            tool_wear_index -> quality_score;

            ambient_temp -> milling_cut_temp;

            milling_feed_rate -> milling_vibration_rms;
            milling_feed_rate -> milling_cut_temp;
            milling_feed_rate -> quality_score;

            spindle_speed_milling -> milling_cut_temp;
            spindle_speed_milling -> quality_score;

            milling_vibration_rms -> quality_score;
            milling_cut_temp -> quality_score;
            drilling_thrust_force -> quality_score;
        }
        """

    def estimate_treatment_effect(
        self,
        df: pd.DataFrame,
        treatment: str = "milling_feed_rate",
        outcome: str = "quality_score",
        common_causes: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Estimates causal treatment effect controlling for confounders."""
        if common_causes is None:
            common_causes = ["tool_wear_index", "ambient_temp"]

        model = CausalModel(
            data=df,
            treatment=treatment,
            outcome=outcome,
            common_causes=common_causes
        )

        identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)

        estimate = model.estimate_effect(
            identified_estimand,
            method_name="backdoor.linear_regression"
        )

        refutation = model.refute_estimate(
            identified_estimand,
            estimate,
            method_name="random_common_cause"
        )

        return {
            "treatment": treatment,
            "outcome": outcome,
            "causal_effect_value": float(estimate.value),
            "refutation_p_value": getattr(refutation, "p_value", 1.0)
        }
