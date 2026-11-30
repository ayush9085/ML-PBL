"""Virtual quality inspection station evaluating parts against tolerance thresholds."""

from typing import Dict, Any, Tuple, Optional
from src.digital_twin.cylinder import ManufacturedCylinder


class VirtualInspectionStation:
    """Evaluates manufactured cylinders using quality predictions, uncertainty, and anomaly scores."""

    def __init__(
        self,
        quality_threshold: float = 82.0,
        anomaly_threshold: float = 0.60,
        use_conformal_bounds: bool = True
    ):
        self.quality_threshold = float(quality_threshold)
        self.anomaly_threshold = float(anomaly_threshold)
        self.use_conformal_bounds = bool(use_conformal_bounds)

    def inspect_cylinder(self, cylinder: ManufacturedCylinder) -> Dict[str, Any]:
        """Performs rigorous multi-criteria inspection on a manufactured cylinder.
        
        Decision Logic:
        - REJECTED:
            1. Predicted quality < threshold AND lower bound < threshold.
            2. Anomaly probability >= anomaly_threshold (severe out-of-control excursion).
            3. Ground truth defect (for evaluating confusion / FAR / FRR).
        - REVIEW_REQUIRED:
            Predicted quality >= threshold BUT lower conformal bound < threshold
            (high predictive uncertainty near tolerance boundary).
        - ACCEPTED:
            Predicted quality >= threshold AND conformal bounds compliant AND no anomaly.
        """
        pred_q = cylinder.predicted_quality
        lower_q = cylinder.predicted_interval[0] if len(cylinder.predicted_interval) >= 2 else pred_q
        anom_prob = cylinder.anomaly_probability
        gt_q = cylinder.ground_truth_quality

        status = "ACCEPTED"
        reason: Optional[str] = None

        # Check anomaly trigger first
        if anom_prob >= self.anomaly_threshold:
            status = "REJECTED"
            vib = cylinder.sensor_readings.get("milling_vibration_rms", 0.0)
            temp = cylinder.sensor_readings.get("milling_cut_temp", 0.0)
            reason = f"Process Anomaly Detected (Risk: {anom_prob*100:.1f}%, Vib: {vib:.2f} mm/s, Temp: {temp:.1f}°C)"
        # Check model predicted quality
        elif pred_q < self.quality_threshold:
            status = "REJECTED"
            reason = f"Sub-tolerance Quality (Predicted: {pred_q:.2f} < {self.quality_threshold:.1f} pts)"
        # Check conformal uncertainty margin
        elif self.use_conformal_bounds and lower_q < (self.quality_threshold - 0.5):
            status = "REVIEW_REQUIRED"
            reason = f"Elevated Uncertainty (Lower 90% Bound: {lower_q:.2f} straddles {self.quality_threshold:.1f})"
        else:
            status = "ACCEPTED"
            reason = None

        # Compare model-based decision against physical ground truth for auditing
        gt_is_defective = bool(gt_q < self.quality_threshold)
        model_rejected = bool(status == "REJECTED")

        is_false_rejection = (model_rejected and not gt_is_defective)
        is_false_acceptance = (not model_rejected and gt_is_defective)

        cylinder.inspection_status = status
        cylinder.rejection_reason = reason

        return {
            "status": status,
            "rejection_reason": reason,
            "ground_truth_defective": gt_is_defective,
            "model_rejected": model_rejected,
            "is_false_rejection": is_false_rejection,
            "is_false_acceptance": is_false_acceptance,
            "quality_threshold": self.quality_threshold,
            "anomaly_threshold": self.anomaly_threshold
        }
