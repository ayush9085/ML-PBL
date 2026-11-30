"""Cylinder entity representing an individual manufactured component."""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional, List
import time


@dataclass
class ManufacturedCylinder:
    """Represents a discrete pneumatic cylinder manufactured in the digital twin."""

    serial_number: str
    cycle_index: int
    timestamp: float = field(default_factory=time.time)
    
    # Machine parameters used for this cylinder
    settings_used: Dict[str, float] = field(default_factory=dict)
    
    # Tool wear state
    tool_wear_before: float = 0.0
    tool_wear_after: float = 0.0
    
    # Raw process sensor readings
    sensor_readings: Dict[str, float] = field(default_factory=dict)
    
    # Physics-engineered features
    physics_features: Dict[str, float] = field(default_factory=dict)
    
    # Quality prediction from trained ML model
    predicted_quality: float = 0.0
    predicted_interval: List[float] = field(default_factory=lambda: [0.0, 0.0])
    
    # Simulated physical ground truth quality (independent of model prediction)
    ground_truth_quality: float = 0.0
    
    # Anomaly detection results
    anomaly_score: float = 0.0
    anomaly_probability: float = 0.0
    is_anomaly: bool = False
    
    # Virtual inspection outcome
    inspection_status: str = "PENDING"  # ACCEPTED, REJECTED, REVIEW_REQUIRED
    rejection_reason: Optional[str] = None
    
    # Prescriptive AI optimization details
    optimization_triggered: bool = False
    optimization_action: Optional[Dict[str, Any]] = None
    recommended_next_settings: Optional[Dict[str, float]] = None
    
    # Environmental & operational metrics
    cycle_time_seconds: float = 0.0
    estimated_energy_kwh: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Flattens cylinder record for DataFrame display and export."""
        rec = {
            "serial_number": self.serial_number,
            "cycle_index": self.cycle_index,
            "timestamp": self.timestamp,
            "tool_wear_before": round(self.tool_wear_before, 4),
            "tool_wear_after": round(self.tool_wear_after, 4),
            "predicted_quality": round(self.predicted_quality, 2),
            "predicted_lower": round(self.predicted_interval[0], 2) if len(self.predicted_interval) >= 2 else 0.0,
            "predicted_upper": round(self.predicted_interval[1], 2) if len(self.predicted_interval) >= 2 else 0.0,
            "ground_truth_quality": round(self.ground_truth_quality, 2),
            "anomaly_score": round(self.anomaly_score, 4),
            "anomaly_probability": round(self.anomaly_probability, 4),
            "is_anomaly": self.is_anomaly,
            "inspection_status": self.inspection_status,
            "rejection_reason": self.rejection_reason or "None",
            "optimization_triggered": self.optimization_triggered,
            "cycle_time_s": round(self.cycle_time_seconds, 2),
            "energy_kwh": round(self.estimated_energy_kwh, 4)
        }
        # Add settings used
        for k, v in self.settings_used.items():
            rec[f"setting_{k}"] = round(v, 2)
        # Add key sensor readings
        for k in ["milling_vibration_rms", "milling_cut_temp", "drilling_thrust_force", "ambient_temp"]:
            if k in self.sensor_readings:
                rec[f"sensor_{k}"] = round(self.sensor_readings[k], 2)
        return rec
