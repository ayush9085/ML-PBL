"""Data loader and benchmark generator for the CiP-DMD manufacturing process."""

import os
from typing import Dict, Tuple, Optional
import numpy as np
import pandas as pd


class CiPDataLoader:
    """Handles loading, preprocessing, and synthetic benchmarking for CiP-DMD."""

    def __init__(self, raw_dir: str = "data/raw", processed_dir: str = "data/processed"):
        self.raw_dir = raw_dir
        self.processed_dir = processed_dir

    def generate_benchmark_dataset(
        self,
        n_samples: int = 847,
        random_state: int = 42,
        save: bool = True
    ) -> pd.DataFrame:
        """Generates a realistic benchmark mirroring the CiP-DMD manufacturing process.

        Models multi-stage cylinder-bottom machining operations (milling, turning, drilling, boring),
        true underlying causal relations, non-linear confounding, and inspection quality score.
        """
        rng = np.random.default_rng(random_state)
        part_ids = [f"CYL_{i:04d}" for i in range(1, n_samples + 1)]

        # Latent machine degradation / tool wear state (confounder)
        tool_wear_index = rng.uniform(0.05, 0.95, size=n_samples)
        ambient_temp = rng.normal(21.5, 1.8, size=n_samples)

        # Stage 1: Milling parameters
        milling_feed_rate = 180.0 + 35.0 * tool_wear_index + rng.normal(0, 5.0, size=n_samples)
        spindle_speed_milling = 3200.0 - 150.0 * tool_wear_index + rng.normal(0, 40.0, size=n_samples)
        milling_vibration_rms = 0.45 + 0.8 * tool_wear_index + 0.002 * milling_feed_rate + rng.normal(0, 0.04, size=n_samples)
        milling_cut_temp = 55.0 + 0.5 * ambient_temp + 35.0 * tool_wear_index + rng.normal(0, 2.5, size=n_samples)

        # Stage 2: Turning parameters
        turning_feed = 0.18 + 0.04 * rng.uniform(0, 1, size=n_samples)
        turning_cutting_speed = 220.0 + rng.normal(0, 12.0, size=n_samples)
        turning_vibration_rms = 0.35 + 0.5 * tool_wear_index + rng.normal(0, 0.03, size=n_samples)

        # Stage 3: Drilling / Boring
        drilling_thrust_force = 450.0 + 120.0 * tool_wear_index + rng.normal(0, 15.0, size=n_samples)
        drilling_torque = 14.5 + 4.2 * tool_wear_index + rng.normal(0, 0.8, size=n_samples)

        # Stage 4: Assembly & Press-fit
        press_fit_force = 12.5 + rng.normal(0, 0.9, size=n_samples)
        assembly_cycle_time = 42.0 + 8.0 * tool_wear_index + rng.normal(0, 2.0, size=n_samples)

        # Quality Metric: Continuous Quality Index (0-100)
        # Structural causal ground-truth formulation
        base_quality = 92.0
        wear_penalty = 12.0 * (tool_wear_index ** 1.8)
        vib_penalty = 8.5 * (np.maximum(0, milling_vibration_rms - 0.7) ** 1.4)
        feed_milling_penalty = 0.08 * np.abs(milling_feed_rate - 195.0)
        temp_penalty = 0.15 * np.maximum(0, milling_cut_temp - 75.0)
        force_penalty = 0.02 * np.maximum(0, drilling_thrust_force - 520.0)

        quality_score = (
            base_quality
            - wear_penalty
            - vib_penalty
            - feed_milling_penalty
            - temp_penalty
            - force_penalty
            + rng.normal(0, 1.2, size=n_samples)
        )
        quality_score = np.clip(quality_score, 45.0, 99.5)

        # Binary specification outcome: Pass vs Defect
        quality_pass = (quality_score >= 82.0).astype(int)

        df = pd.DataFrame({
            "part_id": part_ids,
            "tool_wear_index": np.round(tool_wear_index, 3),
            "ambient_temp": np.round(ambient_temp, 2),
            "milling_feed_rate": np.round(milling_feed_rate, 2),
            "spindle_speed_milling": np.round(spindle_speed_milling, 1),
            "milling_vibration_rms": np.round(milling_vibration_rms, 3),
            "milling_cut_temp": np.round(milling_cut_temp, 2),
            "turning_feed": np.round(turning_feed, 3),
            "turning_cutting_speed": np.round(turning_cutting_speed, 1),
            "turning_vibration_rms": np.round(turning_vibration_rms, 3),
            "drilling_thrust_force": np.round(drilling_thrust_force, 2),
            "drilling_torque": np.round(drilling_torque, 2),
            "press_fit_force": np.round(press_fit_force, 2),
            "assembly_cycle_time": np.round(assembly_cycle_time, 2),
            "quality_score": np.round(quality_score, 2),
            "quality_pass": quality_pass
        })

        if save:
            os.makedirs(self.processed_dir, exist_ok=True)
            output_path = os.path.join(self.processed_dir, "cip_dmd_processed.csv")
            df.to_csv(output_path, index=False)

        return df

    def load_processed_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
        """Loads processed dataset from disk or creates benchmark if missing."""
        path = file_path or os.path.join(self.processed_dir, "cip_dmd_processed.csv")
        if not os.path.exists(path):
            return self.generate_benchmark_dataset()
        return pd.read_csv(path)
