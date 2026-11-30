"""Maintenance controller tracking tool degradation and Remaining Useful Life (RUL)."""

from typing import Dict, Any, List, Optional
import time
import numpy as np


class MaintenanceManager:
    """Oversees CNC cutting insert wear, RUL forecasting, and maintenance logging."""

    WEAR_LIMIT = 0.85
    WEAR_WARNING = 0.70

    def __init__(self, wear_limit: float = 0.85):
        self.wear_limit = float(wear_limit)
        self.maintenance_log: List[Dict[str, Any]] = []
        self.wear_history: List[float] = []

    def record_cycle_wear(self, wear: float):
        """Records tool wear measurement for RUL forecasting."""
        self.wear_history.append(float(wear))

    def estimate_remaining_useful_life(self, current_wear: float) -> Dict[str, Any]:
        """Calculates Remaining Useful Life (RUL) in cylinders until critical wear limit."""
        if len(self.wear_history) < 2:
            avg_delta = 0.0035
        else:
            recent = self.wear_history[-20:]
            deltas = [recent[i] - recent[i-1] for i in range(1, len(recent)) if recent[i] >= recent[i-1]]
            avg_delta = float(np.mean(deltas)) if len(deltas) > 0 else 0.0035

        avg_delta = max(0.001, avg_delta)
        wear_left = max(0.0, self.wear_limit - current_wear)
        rul_cylinders = int(wear_left / avg_delta)

        if current_wear >= self.wear_limit:
            health = "CRITICAL"
        elif current_wear >= self.WEAR_WARNING:
            health = "DEGRADED"
        elif current_wear >= 0.40:
            health = "MODERATE"
        else:
            health = "EXCELLENT"

        return {
            "current_wear": round(current_wear, 4),
            "estimated_rul_cylinders": rul_cylinders,
            "average_wear_per_cylinder": round(avg_delta, 5),
            "health_status": health,
            "replacement_recommended": bool(current_wear >= self.wear_limit)
        }

    def log_tool_replacement(
        self,
        cycle_index: int,
        reason: str,
        wear_before: float,
        wear_after: float
    ):
        """Logs a tool maintenance intervention."""
        self.maintenance_log.append({
            "timestamp": time.time(),
            "cycle_index": cycle_index,
            "event": "TOOL_REPLACEMENT",
            "reason": reason,
            "wear_before": round(wear_before, 4),
            "wear_after": round(wear_after, 4)
        })
