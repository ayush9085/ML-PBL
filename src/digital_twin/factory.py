"""Master Digital Twin Factory and Simulation Engine orchestrating closed-loop manufacturing."""

from typing import Dict, Any, List, Optional, Tuple
import os
import time
import pandas as pd
import numpy as np

from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.optimization.counterfactual_optimizer import ProcessOptimizer
from src.digital_twin.cylinder import ManufacturedCylinder
from src.digital_twin.cnc_machine import CNCMachine
from src.digital_twin.process_simulator import ProcessSimulator
from src.digital_twin.anomaly_detector import ManufacturingAnomalyDetector
from src.digital_twin.inspection import VirtualInspectionStation
from src.digital_twin.ai_controller import AIClosedLoopController
from src.digital_twin.maintenance import MaintenanceManager
from src.digital_twin.metrics import FactoryMetricsTracker


class DigitalTwinFactory:
    """End-to-end discrete manufacturing digital twin simulation engine."""

    def __init__(
        self,
        predictive_model: Any,
        uncertainty_quantifier: Any,
        feature_cols: List[str],
        anomaly_detector: Optional[ManufacturingAnomalyDetector] = None,
        feature_pipeline: Optional[ManufacturingFeaturePipeline] = None,
        random_state: int = 42,
        initial_tool_wear: float = 0.08,
        quality_threshold: float = 82.0,
        anomaly_threshold: float = 0.60,
        enable_ai_controller: bool = True,
        auto_apply_interventions: bool = True
    ):
        self.random_state = random_state
        self.rng = np.random.default_rng(random_state)
        
        # ML model references
        self.predictive_model = predictive_model
        self.uq = uncertainty_quantifier
        self.feature_cols = feature_cols
        self.pipeline = feature_pipeline or ManufacturingFeaturePipeline()
        self.anomaly_detector = anomaly_detector
        
        # Configurable thresholds
        self.quality_threshold = float(quality_threshold)
        self.anomaly_threshold = float(anomaly_threshold)
        
        # State components
        self.machine = CNCMachine(initial_tool_wear=initial_tool_wear, random_state=random_state)
        self.simulator = ProcessSimulator(random_state=random_state)
        self.inspection_station = VirtualInspectionStation(
            quality_threshold=quality_threshold,
            anomaly_threshold=anomaly_threshold
        )
        self.optimizer = ProcessOptimizer(
            predictive_model=self.predictive_model,
            feature_cols=self.feature_cols,
            pipeline=self.pipeline,
            uq=self.uq
        )
        self.ai_controller = AIClosedLoopController(
            optimizer=self.optimizer,
            enabled=enable_ai_controller,
            auto_apply=auto_apply_interventions
        )
        self.maintenance = MaintenanceManager()
        self.metrics = FactoryMetricsTracker()

        # Operational logs
        self.production_history: List[ManufacturedCylinder] = []
        self.is_paused: bool = False
        self.cylinder_counter: int = 0

    def reset_simulation(self, initial_tool_wear: float = 0.08):
        """Restores factory to clean initial state."""
        self.machine = CNCMachine(initial_tool_wear=initial_tool_wear, random_state=self.random_state)
        self.simulator = ProcessSimulator(random_state=self.random_state)
        self.maintenance = MaintenanceManager()
        self.metrics.reset()
        self.production_history.clear()
        self.cylinder_counter = 0
        self.is_paused = False

    def pause_simulation(self):
        """Pauses automated sequential production."""
        self.is_paused = True
        self.machine.status = "IDLE"

    def resume_simulation(self):
        """Resumes automated sequential production."""
        self.is_paused = False
        self.machine.status = "RUNNING"

    def replace_tool(self, fresh_wear: float = 0.06) -> Dict[str, Any]:
        """Manually triggers cutting tool replacement on the CNC machine."""
        prev_wear = self.machine.tool_wear_index
        res = self.machine.replace_tool(fresh_wear=fresh_wear)
        self.maintenance.log_tool_replacement(
            cycle_index=self.cylinder_counter,
            reason="OPERATOR_SCHEDULED_REPLACEMENT",
            wear_before=prev_wear,
            wear_after=self.machine.tool_wear_index
        )
        self.metrics.tool_replacements_count += 1
        return res

    def simulate_sensor_readings(self, cycle_index: int) -> Tuple[Dict[str, float], float, float, float]:
        """Step 1: Simulates physical sensor signals and wear increment."""
        return self.simulator.simulate_machining_cycle(self.machine, cycle_index)

    def predict_quality(self, sensor_readings: Dict[str, float]) -> Tuple[float, List[float], Dict[str, float]]:
        """Step 2: Re-computes physics features and predicts quality via Stacking Model + UQ."""
        raw_df = pd.DataFrame([sensor_readings])
        eng_df = self.pipeline.engineer_physics_features(raw_df)
        X_eval = eng_df[self.feature_cols]

        pred_q = float(self.predictive_model.predict(X_eval)[0])
        
        interval = [pred_q - 2.06, pred_q + 2.06]
        if self.uq is not None:
            try:
                _, l, u, _ = self.uq.predict_with_interval(X_eval)
                interval = [float(l[0]), float(u[0])]
            except Exception:
                pass

        physics_features = {c: float(eng_df[c].iloc[0]) for c in eng_df.columns if c not in sensor_readings}
        return pred_q, interval, physics_features

    def detect_anomaly(self, sensor_readings: Dict[str, float]) -> Dict[str, Any]:
        """Step 3: Evaluates in-process anomaly detection."""
        if self.anomaly_detector and self.anomaly_detector.is_fitted:
            return self.anomaly_detector.predict_anomaly(sensor_readings)
        
        # Fallback heuristic if anomaly model not loaded
        vib = sensor_readings.get("milling_vibration_rms", 0.5)
        temp = sensor_readings.get("milling_cut_temp", 60.0)
        risk = float(np.clip(max(0, (vib - 0.70) / 0.35) * 0.6 + max(0, (temp - 75) / 25) * 0.4, 0.0, 1.0))
        return {
            "anomaly_probability": round(risk, 4),
            "anomaly_score": round(risk, 4),
            "is_anomaly": bool(risk >= 0.50)
        }

    def inspect_cylinder(self, cylinder: ManufacturedCylinder) -> Dict[str, Any]:
        """Step 4: Evaluates acceptance, scrap, and compliance."""
        return self.inspection_station.inspect_cylinder(cylinder)

    def optimize_next_settings(self, cylinder: ManufacturedCylinder) -> Dict[str, Any]:
        """Step 5: Computes closed-loop AI prescription if rejected."""
        return self.ai_controller.evaluate_and_respond(cylinder, self.machine)

    def manufacture_next_cylinder(self) -> Optional[ManufacturedCylinder]:
        """Executes one complete closed-loop manufacturing and inspection pass."""
        if self.is_paused:
            return None

        self.cylinder_counter += 1
        cycle_idx = self.cylinder_counter
        serial_no = f"CYL_{cycle_idx:04d}"
        
        # Snapshot state before machining
        wear_before = float(self.machine.tool_wear_index)
        settings_before = self.machine.settings.copy()

        # 1. Physical Simulation
        self.machine.status = "RUNNING"
        sensor_readings, gt_quality, cycle_time, energy_kwh = self.simulate_sensor_readings(cycle_idx)
        wear_after = float(self.machine.tool_wear_index)
        self.maintenance.record_cycle_wear(wear_after)

        # 2. Quality Prediction with Conformal UQ
        pred_quality, pred_interval, physics_feats = self.predict_quality(sensor_readings)

        # 3. Anomaly Detection
        anom_res = self.detect_anomaly(sensor_readings)

        # 4. Construct Cylinder Object
        cylinder = ManufacturedCylinder(
            serial_number=serial_no,
            cycle_index=cycle_idx,
            timestamp=time.time(),
            settings_used=settings_before,
            tool_wear_before=wear_before,
            tool_wear_after=wear_after,
            sensor_readings=sensor_readings,
            physics_features=physics_feats,
            predicted_quality=pred_quality,
            predicted_interval=pred_interval,
            ground_truth_quality=gt_quality,
            anomaly_score=anom_res["anomaly_score"],
            anomaly_probability=anom_res["anomaly_probability"],
            is_anomaly=anom_res["is_anomaly"],
            cycle_time_seconds=cycle_time,
            estimated_energy_kwh=energy_kwh
        )

        # 5. Virtual Inspection Station
        inspection_res = self.inspect_cylinder(cylinder)

        # 6. Closed-Loop AI Prescription (Affects Cylinder N+1!)
        intervention_res = self.optimize_next_settings(cylinder)

        # Automatic tool replacement if recommended by controller
        if intervention_res.get("action") == "TOOL_REPLACEMENT_REQUIRED" and self.ai_controller.auto_apply:
            self.replace_tool()

        # 7. Update Factory Metrics & Inventory
        self.metrics.update(cylinder, inspection_res, intervention_res)
        self.production_history.append(cylinder)
        self.machine.status = "IDLE"

        return cylinder

    def export_production_log(self) -> pd.DataFrame:
        """Exports complete tabular history of all manufactured cylinders."""
        if not self.production_history:
            return pd.DataFrame()
        return pd.DataFrame([cyl.to_dict() for cyl in self.production_history])

    def get_factory_summary(self) -> Dict[str, Any]:
        """Returns comprehensive real-time status of factory, machine, and KPIs."""
        machine_state = self.machine.get_state()
        kpis = self.metrics.get_kpis()
        rul_info = self.maintenance.estimate_remaining_useful_life(self.machine.tool_wear_index)
        
        last_cylinder = self.production_history[-1].to_dict() if self.production_history else None
        
        return {
            "machine": machine_state,
            "kpis": kpis,
            "rul": rul_info,
            "last_cylinder": last_cylinder,
            "total_produced": len(self.production_history),
            "ai_controller_enabled": self.ai_controller.enabled,
            "auto_apply_interventions": self.ai_controller.auto_apply
        }
