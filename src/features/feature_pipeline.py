"""Advanced physics-informed feature engineering for discrete manufacturing."""

from typing import List, Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


class ManufacturingFeaturePipeline:
    """Extracts kinematic, thermal, and tribological features from process signals."""

    def __init__(self):
        self.scaler = StandardScaler()
        self.is_fitted = False

    def engineer_physics_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Constructs domain-informed physical descriptors of machining & assembly.

        Features:
        1. Specific Cutting Energy (SCE) Proxy: Power / Material Removal Rate
        2. Thermal-Mechanical Dissipation: Cut Temp * Vibration RMS
        3. Dynamic Spindle Load Factor: Spindle Speed * Feed / Thrust Force
        4. Tool Tribological Degradation Index: Non-linear wear interaction
        5. Cross-stage Kinematic Consistency: Ratio of turning to milling feed
        """
        feats = df.copy()

        # 1. Specific Cutting Energy Proxy
        # Power proxy ~ Spindle Speed * Torque / Feed
        milling_torque_est = feats["tool_wear_index"] * 18.0 + feats["milling_feed_rate"] * 0.05
        feats["milling_cutting_power"] = (feats["spindle_speed_milling"] * milling_torque_est) / 1000.0
        feats["specific_cutting_energy"] = feats["milling_cutting_power"] / (feats["milling_feed_rate"] + 1e-5)

        # 2. Thermal-Acoustic / Vibration Coupling
        feats["thermal_vibration_index"] = feats["milling_cut_temp"] * feats["milling_vibration_rms"]

        # 3. Dynamic Tool Stress (Wear x Thrust Force)
        feats["tool_stress_factor"] = feats["tool_wear_index"] * feats["drilling_thrust_force"]

        # 4. Multi-stage Kinematic Compatibility
        feats["feed_speed_ratio"] = feats["milling_feed_rate"] / (feats["spindle_speed_milling"] + 1e-5)
        feats["turning_dynamic_pressure"] = (feats["turning_cutting_speed"] * feats["turning_feed"]) / (feats["turning_vibration_rms"] + 1e-5)

        # 5. Assembly Impedance Indicator
        feats["assembly_impedance"] = feats["press_fit_force"] * feats["assembly_cycle_time"]

        return feats

    def get_feature_matrix(
        self,
        df: pd.DataFrame,
        target_col: str = "quality_score",
        fit_scaler: bool = False
    ) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
        """Returns engineered feature matrix X, target y, and feature column list."""
        df_eng = self.engineer_physics_features(df)
        exclude_cols = {"part_id", "quality_score", "quality_pass"}
        feature_cols = [c for c in df_eng.columns if c not in exclude_cols]

        X = df_eng[feature_cols]
        y = df_eng[target_col]

        if fit_scaler:
            X_scaled = self.scaler.fit_transform(X)
            self.is_fitted = True
            X = pd.DataFrame(X_scaled, columns=feature_cols, index=df.index)

        return X, y, feature_cols
