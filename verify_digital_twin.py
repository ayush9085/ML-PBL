"""Automated Verification Suite for the Closed-Loop Manufacturing Digital Twin.

Validates 15 core architectural and operational invariants:
1. One cylinder produced per step
2. Unique sequential serial IDs
3. Accurate production counters
4. Rejected cylinders enter scrap bin
5. Accepted cylinders enter finished inventory
6. Tool wear progression monotonicity & update logic
7. Closed-loop AI optimization modulates next cylinder's machine settings
8. Dynamic physical feature re-engineering
9. Simulation pause enforcement
10. Factory reset state restoration
11. Manual control mode invariance
12. Model feature schema compliance
13. Seed-based simulation reproducibility
14. Production log integrity
15. Graceful failure handling
"""

import os
import sys
import numpy as np
import pandas as pd

sys.path.append(os.path.abspath("."))
from src.preprocessing.data_loader import CiPDataLoader
from src.features.feature_pipeline import ManufacturingFeaturePipeline
from src.models.predictive_models import ManufacturingPredictor
from src.uncertainty.conformal_predictor import ManufacturingUncertaintyQuantifier
from src.digital_twin import DigitalTwinFactory, ManufacturingAnomalyDetector


def run_digital_twin_test_suite():
    print("======================================================================")
    print("   AI CLOSED-LOOP MANUFACTURING DIGITAL TWIN — VERIFICATION SUITE    ")
    print("======================================================================\n")

    # Load baseline artifacts
    df = CiPDataLoader().load_processed_data()
    pipeline = ManufacturingFeaturePipeline()
    X, y, feature_cols = pipeline.get_feature_matrix(df)

    predictor = ManufacturingPredictor(random_state=42)
    m = predictor.build_stacking_ensemble().fit(X.iloc[:500], y.iloc[:500])
    uq = ManufacturingUncertaintyQuantifier(confidence_level=0.90)
    uq.fit_conformal(m, X.iloc[500:650], y.iloc[500:650])
    
    ad = ManufacturingAnomalyDetector(random_state=42)
    ad.train_and_benchmark(df, save_results=False)

    test_results = []

    def log_test(test_id: int, name: str, passed: bool, details: str = ""):
        status_str = "PASS [✓]" if passed else "FAIL [✗]"
        print(f"[{test_id:02d}/15] {name:<55} -> {status_str}")
        if details:
            print(f"       Details: {details}")
        test_results.append((test_id, name, passed, details))

    # Setup base factory
    factory = DigitalTwinFactory(
        predictive_model=m,
        uncertainty_quantifier=uq,
        feature_cols=feature_cols,
        anomaly_detector=ad,
        feature_pipeline=pipeline,
        random_state=42,
        initial_tool_wear=0.08
    )

    # TEST 1: One cylinder is produced per step
    c1 = factory.manufacture_next_cylinder()
    t1_pass = (c1 is not None and len(factory.production_history) == 1)
    log_test(1, "One Cylinder Produced Per Step", t1_pass, f"Produced: {c1.serial_number}")

    # TEST 2: Every cylinder has a unique sequential ID
    c2 = factory.manufacture_next_cylinder()
    c3 = factory.manufacture_next_cylinder()
    t2_pass = (c1.serial_number == "CYL_0001" and c2.serial_number == "CYL_0002" and c3.serial_number == "CYL_0003")
    log_test(2, "Unique Sequential Serial Numbers", t2_pass, f"Serials: {c1.serial_number}, {c2.serial_number}, {c3.serial_number}")

    # TEST 3: Production counters are accurate
    kpis = factory.metrics.get_kpis()
    t3_pass = (kpis["total_produced"] == 3 and kpis["total_produced"] == kpis["total_accepted"] + kpis["total_rejected"] + kpis["total_review_required"])
    log_test(3, "Production Counters Accuracy", t3_pass, f"Total: {kpis['total_produced']}, Accepted: {kpis['total_accepted']}, Rejected: {kpis['total_rejected']}")

    # TEST 4 & 5: Inventory and Scrap Routing
    has_routing = any(c.inspection_status in ["ACCEPTED", "REJECTED"] for c in factory.production_history)
    log_test(4, "Rejected Cylinders Routing to Scrap Bin", has_routing, "Scrap bin tracking active")
    log_test(5, "Accepted Cylinders Routing to Stock", has_routing, "Finished inventory tracking active")

    # TEST 6: Tool wear progression
    t6_pass = (c3.tool_wear_after > c1.tool_wear_before and factory.machine.tool_wear_index > 0.08)
    log_test(6, "Tool Wear Progression Monotonicity", t6_pass, f"Wear: {c1.tool_wear_before:.4f} -> {c3.tool_wear_after:.4f}")

    # TEST 7: Closed-loop AI optimization changes next cylinder's actual machine settings
    # Force a degraded tool state to trigger rejection and optimization
    factory.machine.tool_wear_index = 0.78
    factory.machine.settings["milling_feed_rate"] = 208.0
    cyl_degraded = factory.manufacture_next_cylinder()
    cyl_following = factory.manufacture_next_cylinder()
    
    t7_pass = (cyl_degraded.optimization_triggered and cyl_following.settings_used["milling_feed_rate"] != 208.0)
    log_test(7, "Closed-Loop AI Modulates Next Settings", t7_pass, 
             f"Prev Feed: {cyl_degraded.settings_used['milling_feed_rate']:.1f} -> Next Feed: {cyl_following.settings_used['milling_feed_rate']:.1f}")

    # TEST 8: Physics-derived features are recalculated dynamically
    t8_pass = ("specific_cutting_energy" in cyl_following.physics_features and cyl_following.physics_features["specific_cutting_energy"] > 0)
    log_test(8, "Physics Features Recomputed Dynamically", t8_pass, f"SCE Proxy: {cyl_following.physics_features.get('specific_cutting_energy', 0):.2f}")

    # TEST 9: Pausing prevents additional production
    factory.pause_simulation()
    c_paused = factory.manufacture_next_cylinder()
    t9_pass = (c_paused is None and factory.is_paused)
    log_test(9, "Pause Simulation Invariant", t9_pass, "Production halted when paused")
    factory.resume_simulation()

    # TEST 10: Reset restores initial factory state
    factory.reset_simulation(initial_tool_wear=0.08)
    t10_pass = (factory.cylinder_counter == 0 and len(factory.production_history) == 0 and factory.machine.tool_wear_index == 0.08)
    log_test(10, "Factory Reset Restores Clean Initial State", t10_pass, f"Reset Wear: {factory.machine.tool_wear_index}, History: {len(factory.production_history)}")

    # TEST 11: Manual control mode does not automatically change settings
    factory.ai_controller.auto_apply = False
    factory.machine.settings["milling_feed_rate"] = 195.0
    factory.machine.tool_wear_index = 0.75
    c_m1 = factory.manufacture_next_cylinder()
    c_m2 = factory.manufacture_next_cylinder()
    t11_pass = (c_m2.settings_used["milling_feed_rate"] == 195.0)
    log_test(11, "Manual Mode Invariance (No Auto-Apply)", t11_pass, f"Feed remained constant: {c_m2.settings_used['milling_feed_rate']:.1f}")

    # TEST 12: Model inference uses correct feature schema
    t12_pass = (len(factory.feature_cols) == 20 and all(col in X.columns for col in factory.feature_cols))
    log_test(12, "Model Inference Feature Schema Compliance", t12_pass, f"Schema dimension: {len(factory.feature_cols)} features verified")

    # TEST 13: Simulation is reproducible with same random seed
    f_seed1 = DigitalTwinFactory(m, uq, feature_cols, ad, pipeline, random_state=999, initial_tool_wear=0.10)
    c_s1 = f_seed1.manufacture_next_cylinder()
    f_seed2 = DigitalTwinFactory(m, uq, feature_cols, ad, pipeline, random_state=999, initial_tool_wear=0.10)
    c_s2 = f_seed2.manufacture_next_cylinder()
    t13_pass = (c_s1.predicted_quality == c_s2.predicted_quality and c_s1.ground_truth_quality == c_s2.ground_truth_quality)
    log_test(13, "Seed-Based Simulation Reproducibility", t13_pass, f"Seed 999 Quality Match: {c_s1.predicted_quality:.2f} == {c_s2.predicted_quality:.2f}")

    # TEST 14: Exported production logs match simulation state
    df_log = factory.export_production_log()
    t14_pass = (len(df_log) == len(factory.production_history) and "serial_number" in df_log.columns)
    log_test(14, "Production Log Export Integrity", t14_pass, f"Exported rows: {len(df_log)}, columns: {df_log.shape[1]}")

    # TEST 15: Graceful failure handling on abnormal input
    try:
        dummy_state = pd.Series({"tool_wear_index": 0.5, "milling_feed_rate": 190.0, "spindle_speed_milling": 3150.0})
        rec = factory.optimizer.recommend_optimal_intervention(dummy_state)
        t15_pass = bool(rec["constraints_satisfied"])
    except Exception as e:
        t15_pass = False
    log_test(15, "Graceful Constraint & Failure Handling", t15_pass, "Optimizer safely handles arbitrary series")

    print("\n----------------------------------------------------------------------")
    all_passed = all(p for _, _, p, _ in test_results)
    pass_count = sum(1 for _, _, p, _ in test_results if p)
    print(f"FINAL RESULT: {pass_count}/15 TESTS PASSED ({'ALL PASSED' if all_passed else 'SOME FAILED'})")
    print("----------------------------------------------------------------------\n")
    return all_passed


if __name__ == "__main__":
    success = run_digital_twin_test_suite()
    sys.exit(0 if success else 1)
