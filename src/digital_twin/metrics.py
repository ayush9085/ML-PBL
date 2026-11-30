"""Factory KPI calculations, production metrics, and comparative evaluation."""

from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from src.digital_twin.cylinder import ManufacturedCylinder


class FactoryMetricsTracker:
    """Calculates production, quality, yield, and financial KPIs for the digital twin."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.total_produced: int = 0
        self.total_accepted: int = 0
        self.total_rejected: int = 0
        self.total_review_required: int = 0
        
        self.quality_scores: List[float] = []
        self.predicted_qualities: List[float] = []
        self.cycle_times: List[float] = []
        self.energy_consumptions: List[float] = []
        self.anomaly_scores: List[float] = []
        
        self.false_acceptances: int = 0
        self.false_rejections: int = 0
        self.ai_interventions_count: int = 0
        self.tool_replacements_count: int = 0

    def update(
        self,
        cylinder: ManufacturedCylinder,
        inspection_result: Dict[str, Any],
        intervention_result: Optional[Dict[str, Any]] = None
    ):
        """Updates cumulative counters with results from newly manufactured cylinder."""
        self.total_produced += 1
        
        status = cylinder.inspection_status
        if status == "ACCEPTED":
            self.total_accepted += 1
        elif status == "REJECTED":
            self.total_rejected += 1
        else:
            self.total_review_required += 1

        self.quality_scores.append(cylinder.ground_truth_quality)
        self.predicted_qualities.append(cylinder.predicted_quality)
        self.cycle_times.append(cylinder.cycle_time_seconds)
        self.energy_consumptions.append(cylinder.estimated_energy_kwh)
        self.anomaly_scores.append(cylinder.anomaly_score)

        if inspection_result.get("is_false_acceptance", False):
            self.false_acceptances += 1
        if inspection_result.get("is_false_rejection", False):
            self.false_rejections += 1

        if intervention_result and intervention_result.get("action") in ["SETTINGS_APPLIED_AUTOMATICALLY", "SETTINGS_PRESCRIBED"]:
            self.ai_interventions_count += 1

    def get_kpis(self) -> Dict[str, Any]:
        """Returns comprehensive production KPI summary."""
        n = max(1, self.total_produced)
        yield_pct = (self.total_accepted / n) * 100.0
        scrap_pct = (self.total_rejected / n) * 100.0

        avg_qual = float(np.mean(self.quality_scores)) if self.quality_scores else 0.0
        std_qual = float(np.std(self.quality_scores)) if self.quality_scores else 0.0
        avg_pred = float(np.mean(self.predicted_qualities)) if self.predicted_qualities else 0.0

        avg_cycle = float(np.mean(self.cycle_times)) if self.cycle_times else 0.0
        tot_energy = float(np.sum(self.energy_consumptions)) if self.energy_consumptions else 0.0

        far_pct = (self.false_acceptances / n) * 100.0
        frr_pct = (self.false_rejections / n) * 100.0

        return {
            "total_produced": self.total_produced,
            "total_accepted": self.total_accepted,
            "total_rejected": self.total_rejected,
            "total_review_required": self.total_review_required,
            "production_yield_pct": round(yield_pct, 2),
            "scrap_rate_pct": round(scrap_pct, 2),
            "average_quality": round(avg_qual, 2),
            "quality_std": round(std_qual, 3),
            "average_predicted_quality": round(avg_pred, 2),
            "average_cycle_time_s": round(avg_cycle, 2),
            "total_energy_kwh": round(tot_energy, 3),
            "ai_interventions": self.ai_interventions_count,
            "tool_replacements": self.tool_replacements_count,
            "false_acceptance_rate_pct": round(far_pct, 2),
            "false_rejection_rate_pct": round(frr_pct, 2)
        }
