"""CNC Machine digital twin maintaining physical and operating state."""

from typing import Dict, Any, Tuple
import numpy as np


class CNCMachine:
    """Stateful digital twin of the CNC multi-stage machining station."""

    # Industrial machine kinematic bounds (derived from CiP-DMD specifications)
    BOUNDS = {
        "milling_feed_rate": (160.0, 220.0),
        "spindle_speed_milling": (2900.0, 3350.0),
        "turning_feed": (0.16, 0.24),
        "turning_cutting_speed": (195.0, 245.0)
    }

    # Nominal baseline factory setpoints
    NOMINAL_SETTINGS = {
        "milling_feed_rate": 192.0,
        "spindle_speed_milling": 3150.0,
        "turning_feed": 0.20,
        "turning_cutting_speed": 220.0
    }

    TOOL_WEAR_CRITICAL_THRESHOLD = 0.85
    TOOL_WEAR_WARNING_THRESHOLD = 0.70

    def __init__(self, initial_tool_wear: float = 0.08, random_state: int = 42):
        self.rng = np.random.default_rng(random_state)
        
        # Controllable process settings
        self.settings: Dict[str, float] = self.NOMINAL_SETTINGS.copy()
        
        # Tool wear state
        self.initial_tool_wear = float(initial_tool_wear)
        self.tool_wear_index: float = float(initial_tool_wear)
        
        # Environmental and state telemetry
        self.ambient_temp: float = 21.5
        self.milling_cut_temp: float = 58.0
        self.milling_vibration_rms: float = 0.52
        
        # Machine operational counters
        self.total_cylinders_manufactured: int = 0
        self.cylinders_on_current_tool: int = 0
        self.tool_replacements_count: int = 0
        
        # Status
        self.status: str = "IDLE"  # RUNNING, IDLE, MAINTENANCE_REQUIRED, TOOL_REPLACED

    def apply_settings(self, new_settings: Dict[str, float]) -> Dict[str, Tuple[float, float]]:
        """Safely updates machine parameter setpoints within kinematic bounds.
        
        Returns:
            Dictionary mapping parameter names to (previous_val, clamped_new_val).
        """
        changes = {}
        for param, val in new_settings.items():
            if param in self.BOUNDS:
                prev_val = self.settings[param]
                low_b, high_b = self.BOUNDS[param]
                clamped_val = float(np.clip(val, low_b, high_b))
                self.settings[param] = clamped_val
                changes[param] = (prev_val, clamped_val)
        return changes

    def replace_tool(self, fresh_wear: float = 0.06) -> Dict[str, Any]:
        """Performs scheduled or emergency tool replacement, resetting wear to fresh insert."""
        prev_wear = self.tool_wear_index
        wear_val = float(fresh_wear + self.rng.uniform(0.0, 0.03))
        self.tool_wear_index = wear_val
        self.cylinders_on_current_tool = 0
        self.tool_replacements_count += 1
        self.status = "TOOL_REPLACED"
        
        return {
            "previous_tool_wear": prev_wear,
            "new_tool_wear": wear_val,
            "tool_replacement_number": self.tool_replacements_count
        }

    def check_maintenance_needed(self) -> Tuple[bool, str]:
        """Evaluates whether machine degradation requires tool maintenance."""
        if self.tool_wear_index >= self.TOOL_WEAR_CRITICAL_THRESHOLD:
            return True, f"CRITICAL: Tool wear {self.tool_wear_index:.3f} exceeds threshold ({self.TOOL_WEAR_CRITICAL_THRESHOLD}). Tool replacement mandatory."
        if self.tool_wear_index >= self.TOOL_WEAR_WARNING_THRESHOLD:
            return False, f"WARNING: Tool wear {self.tool_wear_index:.3f} approaching end of life ({self.TOOL_WEAR_CRITICAL_THRESHOLD})."
        return False, "HEALTHY: Tool wear within nominal operating envelope."

    def get_state(self) -> Dict[str, Any]:
        """Returns snapshot of current machine state."""
        needs_maint, maint_msg = self.check_maintenance_needed()
        return {
            "status": self.status,
            "settings": self.settings.copy(),
            "tool_wear_index": round(self.tool_wear_index, 4),
            "cylinders_on_current_tool": self.cylinders_on_current_tool,
            "total_cylinders_manufactured": self.total_cylinders_manufactured,
            "tool_replacements_count": self.tool_replacements_count,
            "ambient_temp": round(self.ambient_temp, 2),
            "cutting_temp": round(self.milling_cut_temp, 2),
            "vibration_rms": round(self.milling_vibration_rms, 3),
            "maintenance_required": needs_maint,
            "maintenance_message": maint_msg
        }
