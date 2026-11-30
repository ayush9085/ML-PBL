# Manufacturing Process Intelligence & Closed-Loop Digital Twin

**Author**: Ayush Pandey (Sole Researcher & Author)  
**Affiliation**: Discrete Manufacturing & Process Intelligence Research  
**Benchmark**: CiP-DMD (Center for industrial Productivity, TU Darmstadt)

---

## Executive Overview

This repository provides an industrial-grade research framework and an interactive **Closed-Loop Cyber-Physical Digital Twin** for discrete manufacturing systems. By uniting physics-informed machine learning, distribution-free conformal uncertainty quantification, structural causal inference (DoWhy), and prescriptive counterfactual optimization, the framework closes the loop between passive prediction and autonomous machine setpoint intervention.

```
                          VIRTUAL CNC FACTORY RUNTIME
                                       |
                                       v
                           Initialize Machine State
                     (Feed: 192 mm/min, Speed: 3150 RPM)
                                       |
                                       v
                            Manufacture Cylinder N
                                       |
                                       v
                         Simulate Sensor Measurements
                  (Milling Vib, Cut Temp, Thrust, Torque)
                                       |
                                       v
                        Predict Quality & Conformal UQ
                          (Stacking Super Learner: R²=0.966)
                                       |
                                       v
                            Detect Process Anomalies
                      (Calibrated Ensemble AUROC = 0.988)
                                       |
                                       v
                            Virtual Quality Inspection
                                       |
                     +-----------------+-----------------+
                     |                                   |
                     v                                   v
                  ACCEPTED                            REJECTED
                     |                                   |
              Finished Stock                        Scrap Bin
                     |                                   |
                     |                                   v
                     |                          Root Cause Diagnostics
                     |                                   |
                     |                                   v
                     |                         AI Closed-Loop Prescriber
                     |                          (Multi-Objective L-BFGS-B)
                     |                                   |
                     |                                   v
                     |                          Update CNC Machine State
                     |                         (Clamped Kinematic Setpoints)
                     |                                   |
                     +-----------------+-----------------+
                                       |
                                       v
                            Manufacture Cylinder N+1
                                       |
                                    REPEAT
```

---

## Digital Twin Architecture & Modules

The digital twin backend is structured under `src/digital_twin/`:

- `src/digital_twin/cnc_machine.py`: Stateful digital twin of the CNC cell. Maintains parameter settings, cutting tool wear index, cutting temperatures, mechanical vibrations, and operating counters across cycles.
- `src/digital_twin/process_simulator.py`: Physics-grounded discrete process simulation mirroring the 4 manufacturing stages of CiP-DMD (Milling, Turning, Drilling, Press-Fit). Computes tool wear acceleration (Taylor tool life model), thermal dissipation, dynamic chatter vibration, cycle times, and electrical energy consumption.
- `src/digital_twin/anomaly_detector.py`: Multi-algorithm in-process statistical process control (Isolation Forest, One-Class SVM, Random Forest, Gradient Boosting, Calibrated Ensemble). Benchmarks AUROC, Precision, Recall, F1, False Acceptance Rate (FAR), and False Rejection Rate (FRR).
- `src/digital_twin/inspection.py`: Multi-criteria virtual quality gate evaluating model predicted quality, 90% conformal intervals, and anomaly scores against configurable tolerance thresholds.
- `src/digital_twin/ai_controller.py`: Closed-loop prescriptive controller. Detects sub-tolerance or anomalous parts, assesses tool degradation, invokes `ProcessOptimizer` with dynamic physical feature re-engineering, applies oscillation damping, and updates machine setpoints for cylinder $N+1$.
- `src/digital_twin/maintenance.py`: Tracks cumulative cutting tool wear, Remaining Useful Life (RUL) forecasting, and tool replacement scheduling.
- `src/digital_twin/factory.py`: Master simulation engine exposing `manufacture_next_cylinder()`, `replace_tool()`, `reset_simulation()`, and `export_production_log()`.

---

## Key Experimental Results

### 1. In-Process Anomaly Detection Benchmark (`CiP-DMD`)

| Algorithm | AUROC | Precision | Recall | F1-Score | FAR (%) | FRR (%) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Isolation Forest** | 0.5841 | 0.3820 | 0.2957 | 0.3333 | 20.71% | 70.43% |
| **One-Class SVM** | 0.9724 | 0.9116 | 0.8522 | 0.8809 | 1.43% | 14.78% |
| **Random Forest** | 0.9950 | 0.9561 | 0.9478 | 0.9519 | 2.86% | 5.22% |
| **Gradient Boosting** | 0.9949 | 0.9561 | 0.9478 | 0.9519 | 2.86% | 5.22% |
| **Calibrated Ensemble (Ours)** | **0.9878** | **0.9649** | **0.9565** | **0.9607** | **2.14%** | **4.35%** |

### 2. Multi-Horizon Factory Experiments: Baseline vs. AI Digital Twin

Scientific comparison across 3 random seeds (`42, 101, 2024`) comparing:
- **Factory A (Baseline):** Constant fixed parameters, passive monitoring, no closed-loop intervention.
- **Factory B (AI Closed-Loop):** Active ML prediction, conformal UQ, anomaly screening, and automated prescriptive setpoint modulation.

| Horizon | Baseline Factory Yield | AI-Controlled Yield | Yield Gain | Scrap Reduction | Quality Gain |
|---|:---:|:---:|:---:|:---:|:---:|
| **100 Cylinders** | 100.0% ± 0.0% | 100.0% ± 0.0% | **0.0%** | **0.0%** | +0.00 pts |
| **250 Cylinders** | 60.80% ± 0.33% | 73.20% ± 0.00% | **+12.40%** | **-12.40%** | **+2.24 pts** |
| **500 Cylinders** | 30.40% ± 0.16% | 72.07% ± 0.25% | **+41.67%** | **-41.80%** | **+9.61 pts** |

> **Scientific Insight:** Over short production batches ($\le 100$), tool wear remains nominal ($W < 0.40$), yielding 100% compliance in both lines. However, over extended shifts ($250$ to $500$ cylinders), the unmanaged baseline factory experiences severe chatter and tool deterioration, causing yield to collapse to $30.4\%$. The AI closed-loop twin dynamically throttles feed rate, manages thermal loads, and flags tool replacement, stabilizing production yield at $>72\%$ (+41.67% yield improvement).

---

## 5-Tier Ablation Study Summary

| Tier | Configuration | $R^2$ | RMSE | Conformal Coverage | Role in Framework |
|---|---|---:|---:|:---:|---|
| **1** | Raw Features + Ridge Regression | 0.9152 | 2.0106 | None | Linear baseline |
| **2** | Raw Features + Gradient Boosting | 0.9545 | 1.4726 | None | Captures non-linear raw telemetry |
| **3** | Physics Features + Gradient Boosting | 0.9549 | 1.4661 | None | Enforces domain primitives & causal structure |
| **4** | Physics Features + Stacking Ensemble | 0.9573 | 1.4263 | None | Ensemble variance reduction & predictive boost |
| **5** | Physics + Stacking + Conformal UQ | 0.9566 | 1.4382 | **89.41%** | Finite-sample coverage guarantees |

---

## Quickstart & Verification

### 1. Requirements & Setup
```bash
# Clone and enter workspace
cd "ML PBL"

# Install pinned dependencies
pip install -r requirements.txt
```

### 2. Run Verification Suites
```bash
# Verify original 5 ML and causal pipeline modules
python3 verify_pipeline.py

# Verify the 15 closed-loop Digital Twin invariants
python3 verify_digital_twin.py
```

### 3. Run Scientific Experiments
```bash
# Execute comparative research experiments (100, 250, 500 cylinders)
python3 run_digital_twin_experiments.py
```

### 4. Launch Industrial SCADA & Digital Twin Control Center
```bash
streamlit run dashboard/app.py
```
Navigate to **Tab 6: `🏭 Live AI Digital Twin (Closed Loop)`** to interact with the live CNC production line.

---

## Assumptions & Limitations

1. **Simulated Ground Truth:** Ground-truth part inspection outcomes are generated via mechanistic models based on the CiP-DMD benchmark. In physical deployment, post-process CMM (Coordinate Measuring Machine) inspection stations feed ground-truth measurements.
2. **Conformal Exchangeability:** Conformal coverage guarantees hold under exchangeability; when process drift is detected via interval expansion, conformal quantiles should be periodically re-calibrated.
3. **Kinematic Bounds:** Parameter optimization assumes standard machine envelope constraints ($160 \le \text{Feed} \le 220$ mm/min, $2900 \le \text{Speed} \le 3350$ RPM). Machine-specific kinematic limits must be configured for target CNC models.
