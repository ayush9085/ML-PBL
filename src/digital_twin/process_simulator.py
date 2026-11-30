"""Physical process simulation for discrete machining and assembly stages."""

from typing import Dict, Any, Tuple
import numpy as np
from src.digital_twin.cnc_machine import CNCMachine


class ProcessSimulator:
    """Simulates physical sensor measurements, tool degradation, and ground truth outcomes."""

    def __init__(self, random_state: int = 42):
        self.rng = np.random.default_rng(random_state)
        self.base_wear_rate = 0.0035  # Tool lasts ~150-200 cylinders before reaching 0.80+

    def simulate_machining_cycle(
        self,
        machine: CNCMachine,
        cycle_index: int
    ) -> Tuple[Dict[str, float], float, float, float]:
        """Simulates one complete cylinder manufacturing pass.
        
        Returns:
            Tuple of:
            - sensor_readings dict
            - ground_truth_quality float
            - cycle_time_seconds float
            - estimated_energy_kwh float
        """
        settings = machine.settings
        wear_before = machine.tool_wear_index
        
        feed = settings["milling_feed_rate"]
        speed = settings["spindle_speed_milling"]
        t_feed = settings["turning_feed"]
        t_speed = settings["turning_cutting_speed"]

        # 1. Ambient temperature drift (circadian shopfloor cycle + noise)
        ambient_temp = 21.5 + 1.5 * np.sin(2 * np.pi * cycle_index / 250.0) + self.rng.normal(0, 0.4)
        machine.ambient_temp = ambient_temp

        # 2. Tool degradation increment based on cutting conditions
        # Taylor-like wear acceleration: higher speed & feed accelerate wear
        speed_factor = (speed / 3150.0) ** 1.2
        feed_factor = (feed / 190.0) ** 0.8
        wear_increment = self.base_wear_rate * speed_factor * feed_factor * self.rng.uniform(0.85, 1.15)
        wear_after = float(np.clip(wear_before + wear_increment, 0.01, 1.0))
        machine.tool_wear_index = wear_after
        machine.cylinders_on_current_tool += 1
        machine.total_cylinders_manufactured += 1

        # 3. Stage 1 (Milling) sensor responses
        # High wear + high feed generates severe non-linear chatter
        chatter_boost = 0.0
        if wear_after > 0.65:
            chatter_boost = 0.15 * ((wear_after - 0.65) / 0.35) * (feed / 190.0)

        milling_vibration = (
            0.45
            + 0.80 * wear_after
            + 0.002 * (feed - 180.0)
            + chatter_boost
            + self.rng.normal(0, 0.035)
        )
        milling_vibration = max(0.20, float(milling_vibration))
        machine.milling_vibration_rms = milling_vibration

        milling_temp = (
            55.0
            + 0.50 * ambient_temp
            + 35.0 * wear_after
            + 0.04 * (feed - 190.0)
            + self.rng.normal(0, 2.0)
        )
        milling_temp = float(milling_temp)
        machine.milling_cut_temp = milling_temp

        # 4. Stage 2 (Turning) responses
        turning_feed_actual = float(t_feed + self.rng.normal(0, 0.005))
        turning_speed_actual = float(t_speed + self.rng.normal(0, 4.0))
        turning_vibration = float(0.35 + 0.50 * wear_after + self.rng.normal(0, 0.025))

        # 5. Stage 3 (Drilling & Boring) responses
        drilling_thrust = float(450.0 + 120.0 * wear_after + self.rng.normal(0, 12.0))
        drilling_torque = float(14.5 + 4.2 * wear_after + self.rng.normal(0, 0.7))

        # 6. Stage 4 (Press-fit & Assembly)
        press_fit_force = float(12.5 + self.rng.normal(0, 0.8))
        
        # Cycle time: Inverse relationship with feed rate, plus wear slowdown
        base_machining_time = (195.0 / feed) * 14.0
        assembly_time = 28.0 + 8.0 * wear_after + self.rng.normal(0, 1.5)
        cycle_time = float(base_machining_time + assembly_time)

        # 7. Energy consumption estimation (Power x time)
        # Cutting power proxy ~ (Torque * Speed) / 9550
        milling_torque_est = wear_after * 18.0 + feed * 0.05
        spindle_power_kw = (speed * milling_torque_est) / 9550.0
        auxiliary_power_kw = 2.2  # Hydraulics, CNC controller, coolant pump
        total_power_kw = spindle_power_kw + auxiliary_power_kw
        energy_kwh = float((total_power_kw * cycle_time) / 3600.0)

        # 8. Physical Ground Truth Quality (Simulated shopfloor inspection target)
        # Mechanistic deterioration model matching CiP-DMD benchmark formulation
        base_quality = 92.0
        wear_penalty = 12.0 * (wear_after ** 1.8)
        vib_penalty = 8.5 * (np.maximum(0, milling_vibration - 0.7) ** 1.4)
        feed_milling_penalty = 0.08 * np.abs(feed - 195.0)
        temp_penalty = 0.15 * np.maximum(0, milling_temp - 75.0)
        force_penalty = 0.02 * np.maximum(0, drilling_thrust - 520.0)

        quality_ground_truth = (
            base_quality
            - wear_penalty
            - vib_penalty
            - feed_milling_penalty
            - temp_penalty
            - force_penalty
            + self.rng.normal(0, 1.1)
        )
        quality_ground_truth = float(np.clip(quality_ground_truth, 45.0, 99.5))

        sensor_readings = {
            "ambient_temp": round(ambient_temp, 2),
            "tool_wear_index": round(wear_after, 4),
            "milling_feed_rate": round(feed, 2),
            "spindle_speed_milling": round(speed, 1),
            "milling_vibration_rms": round(milling_vibration, 3),
            "milling_cut_temp": round(milling_temp, 2),
            "turning_feed": round(turning_feed_actual, 3),
            "turning_cutting_speed": round(turning_speed_actual, 1),
            "turning_vibration_rms": round(turning_vibration, 3),
            "drilling_thrust_force": round(drilling_thrust, 2),
            "drilling_torque": round(drilling_torque, 2),
            "press_fit_force": round(press_fit_force, 2),
            "assembly_cycle_time": round(cycle_time, 2)
        }

        return sensor_readings, quality_ground_truth, cycle_time, energy_kwh
