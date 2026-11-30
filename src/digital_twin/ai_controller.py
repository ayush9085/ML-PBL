"""AI Closed-Loop Process Controller integrating causal guidance and counterfactual optimization."""

from typing import Dict, Any, Optional, Tuple, List
import numpy as np
import pandas as pd
from src.optimization.counterfactual_optimizer import ProcessOptimizer
from src.digital_twin.cnc_machine import CNCMachine
from src.digital_twin.cylinder import ManufacturedCylinder


class AIClosedLoopController:
    """Intelligently modulates machine settings or requests tool replacement on defect detection."""

    def __init__(
        self,
        optimizer: ProcessOptimizer,
        enabled: bool = True,
        auto_apply: bool = True,
        oscillation_damping_window: int = 5
    ):
        self.optimizer = optimizer
        self.enabled = bool(enabled)
        self.auto_apply = bool(auto_apply)
        self.oscillation_damping_window = int(oscillation_damping_window)
        
        # History of interventions
        self.intervention_history: List[Dict[str, Any]] = []
        self.last_applied_settings: Dict[str, float] = {}

    def evaluate_and_respond(
        self,
        cylinder: ManufacturedCylinder,
        machine: CNCMachine
    ) -> Dict[str, Any]:
        """Evaluates cylinder outcome and computes closed-loop control prescription.
        
        Safety Hierarchy:
        1. If controller disabled -> PASSIVE MONITORING
        2. If cylinder ACCEPTED -> NO INTERVENTION
        3. If tool wear critical (W >= 0.85) -> RECOMMEND TOOL REPLACEMENT
        4. If rejected/anomalous and tool salvageable -> SOLVE COUNTERFACTUAL OPTIMIZATION
        """
        if not self.enabled:
            return {"action": "DISABLED", "message": "AI closed-loop controller is disabled."}

        # If cylinder is compliant, maintain steady setpoints
        if cylinder.inspection_status == "ACCEPTED":
            return {"action": "NO_ACTION", "message": "Component compliant. Machine setpoints stable."}

        # Check safety threshold: if tool wear is severe, changing feed cannot rescue the part
        if machine.tool_wear_index >= machine.TOOL_WEAR_CRITICAL_THRESHOLD:
            return {
                "action": "TOOL_REPLACEMENT_REQUIRED",
                "reason": f"Tool wear ({machine.tool_wear_index:.3f}) exceeds critical limit ({machine.TOOL_WEAR_CRITICAL_THRESHOLD}). Kinematic adjustment cannot guarantee quality.",
                "tool_wear": machine.tool_wear_index,
                "recommended_action": "Execute Tool Replacement before next cylinder."
            }

        # Prepare current sample dictionary with physics features for optimizer
        sample_dict = cylinder.sensor_readings.copy()
        for k, v in cylinder.settings_used.items():
            sample_dict[k] = v
        sample_dict["tool_wear_index"] = machine.tool_wear_index
        sample_series = pd.Series(sample_dict)

        # Execute multi-objective optimization within physical bounds
        opt_res = self.optimizer.recommend_optimal_intervention(sample_series)
        recommended = opt_res["recommended_params"]
        expected_gain = opt_res["expected_improvement"]

        # Oscillation Damping: check if proposed settings are nearly identical to last applied
        is_oscillating = False
        if self.last_applied_settings:
            feed_diff = abs(recommended.get("milling_feed_rate", 0) - self.last_applied_settings.get("milling_feed_rate", 0))
            speed_diff = abs(recommended.get("spindle_speed_milling", 0) - self.last_applied_settings.get("spindle_speed_milling", 0))
            if feed_diff < 1.0 and speed_diff < 15.0 and expected_gain < 0.20:
                is_oscillating = True

        controller_action = "SETTINGS_PRESCRIBED"
        if is_oscillating:
            controller_action = "DAMPED_MAINTAIN_CURRENT"

        # Apply settings if auto_apply enabled and not damped
        settings_applied = False
        changes = {}
        if self.auto_apply and not is_oscillating:
            changes = machine.apply_settings(recommended)
            self.last_applied_settings = recommended.copy()
            settings_applied = True
            controller_action = "SETTINGS_APPLIED_AUTOMATICALLY"

        intervention_record = {
            "cycle_index": cylinder.cycle_index,
            "serial_number": cylinder.serial_number,
            "trigger_reason": cylinder.rejection_reason or "Sub-tolerance Quality",
            "previous_settings": opt_res["current_params"],
            "recommended_settings": recommended,
            "current_quality_pred": opt_res["current_quality"],
            "expected_quality_pred": opt_res["expected_quality"],
            "expected_gain": expected_gain,
            "initial_interval": opt_res.get("initial_uncertainty_interval", []),
            "optimal_interval": opt_res.get("optimal_uncertainty_interval", []),
            "action": controller_action,
            "applied": settings_applied,
            "parameter_changes": changes
        }

        self.intervention_history.append(intervention_record)
        cylinder.optimization_triggered = True
        cylinder.optimization_action = intervention_record
        cylinder.recommended_next_settings = recommended

        return intervention_record
