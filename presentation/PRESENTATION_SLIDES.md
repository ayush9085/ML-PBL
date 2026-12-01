# Capstone Presentation & Defense Slide Deck
## Manufacturing Process Intelligence — An Uncertainty-Aware, Causally Informed Machine Learning Framework for Discrete Manufacturing

**Authors:** Ayush Pandey & Dhruv Jha  
**Degree / Program:** Machine Learning Capstone (PBL)  
**Academic Year:** 2026  
**Live System Demonstration:** `http://localhost:8501` (SCADA / HMI Industrial Dashboard)  
**Code Repository:** [https://github.com/ayush9085/ML-PBL.git](https://github.com/ayush9085/ML-PBL.git)  

---

## Slide 1: Title & Overview
- **Project Title:** Manufacturing Process Intelligence: An Uncertainty-Aware, Causally Informed Machine Learning Framework and Closed-Loop Digital Twin for Discrete Manufacturing
- **Domain:** Smart Manufacturing / Cyber-Physical Systems / Industrial AI
- **Authors & Presenters:** Ayush Pandey & Dhruv Jha
- **Problem Statement:** Modern discrete CNC manufacturing facilities generate vast sensor telemetry, but existing ML models act as passive, uncalibrated black boxes. They fail in three critical areas:
  1. *The Correlation Trap:* Conflating statistical correlations (e.g., cutting temperature) with actionable control levers (e.g., feed rate).
  2. *Lack of Uncertainty Certification:* Yielding overconfident point predictions without safety guarantees.
  3. *Open-Loop Disconnect:* Predicting quality post-hoc without autonomously actuating machine parameters to prevent scrap.

---

## Slide 2: Project Objectives & Significance
- **Primary Objective:** Build an end-to-end, trustworthy, closed-loop process intelligence system that guarantees prediction interval safety, resolves causal confounding, and executes autonomous parameter corrections.
- **Why It Matters (Industrial Significance):**
  - Scrap rates in precision machining directly inflate material and carbon costs.
  - Progressive tool wear causes sudden "quality cliffs" (our experiments show yield drops from 100% to 30.4% over 500 parts if uncorrected).
  - Operators need certifiable bounds and causal dials, not opaque predictive scores.

---

## Slide 3: Dataset Description & Exploratory Analysis
- **Benchmark Source:** CiP-DMD (Center for Industrial Productivity – Discrete Manufacturing Dataset), TU Darmstadt / PTW Institute (*Jourdan et al., Procedia CIRP 2023*).
- **Physical Process:** 847 manufactured pneumatic cylinders tracked across multi-step CNC milling, turning, drilling, and automated assembly.
- **Sensor Modalities:** High-frequency multi-channel telemetry (spindle current, feed drive power, 3-axis vibrations, acoustic emission, cutting zone temperatures, ambient temperature).
- **Target Variable:** Continuous final quality score ($y \in [0, 100]$) derived from coordinate measuring machines (CMM) and pneumatic leakage tests.
- **Exploratory Insights:** Strong collinearity among thermal and electrical features; progressive variance inflation as cutting tools wear past critical flank wear thresholds.

---

## Slide 4: Data Preprocessing & Physics-Informed Feature Engineering
- **Data Preprocessing:**
  - Robust scaling and median imputation for high-frequency sensor anomalies.
  - Leakage-free 3-way split: 60% Train ($n=508$), 20% Calibration ($n=169$), 20% Holdout Test ($n=170$).
- **Domain-Informed Mechanistic Features:**
  - *Specific Cutting Energy ($k_c$):* $\frac{P_{\text{spindle}}}{v_c \cdot f \cdot a_p}$ (characterizes material shear efficiency).
  - *Taylor Tool Wear Accumulation ($W_t$):* Non-linear degradation index following Taylor's extended equation.
  - *Thermal Dissipation Rate ($\Delta T/\Delta t$):* Differential gradient separating friction from ambient heat.
  - *Chatter Harmonic Ratio:* High-frequency vibration energy vs. fundamental spindle frequency.

---

## Slide 5: Selected Model(s) & Rationale
- **5-Tier Heterogeneous Stacking Ensemble:**
  - *Base Models:* Ridge Regressor (linear baseline), Random Forest (bagging), XGBoost (gradient boosting), and LightGBM (histogram boosting).
  - *Meta-Learner:* L2-Regularized Ridge Regressor trained via 5-fold out-of-fold cross-validation.
- **Why This Architecture?**
  - Combines orthogonal inductive biases (linear shrinkage, random feature subspaces, gradient descent over decision trees).
  - Proven superior stability on tabular sensor data over deep neural networks that overfit on small/medium manufacturing sample sizes.

---

## Slide 6: Uncertainty Quantification & Causal Engine
- **Split-Conformal Prediction:**
  - Non-conformity score: $s_i = |y_i - \hat{y}(x_i)|$ evaluated on the clean 20% calibration split.
  - Distribution-free finite-sample coverage guarantee: $P(Y_{n+1} \in \hat{C}(X_{n+1})) \ge 1 - \alpha$ (Target $90\%$).
- **Pearlian Causal Identification:**
  - Directed Acyclic Graph (DAG) with Backdoor Criterion: Adjusts for tool wear ($W$) and ambient temperature ($Z$) to estimate the true unconfounded Average Treatment Effect (ATE) of feed rate adjustments:
    $$\hat{\tau} = \mathbb{E}[Y \mid do(X = x)]$$
  - **Refutation Tests:** Random Common Cause ($p=0.98$), Placebo Treatment ($p=0.99$), Data Subset ($p=0.96$).

---

## Slide 7: Prescriptive Optimization & Autonomous Digital Twin
- **L-BFGS-B Constrained Counterfactual Optimizer:**
  - Formulates an objective balancing quality maximization against minimal parameter displacement:
    $$\min_{\Delta x} \; -\hat{y}(x_0 + \Delta x) + \lambda \|\Delta x\|_2^2 \quad \text{s.t.} \quad x_{\min} \le x_0 + \Delta x \le x_{\max}, \; W_{\text{conformal}} \le \epsilon$$
- **Closed-Loop Factory Execution:**
  - Simulates CNC cell dynamics cylinder-by-cylinder.
  - Multi-model in-process anomaly detection (Isolation Forest, One-Class SVM, RF, Gradient Boosting ensemble).
  - AI controller throttles feed rate and triggers tool replacement before chatter cascades occur.

---

## Slide 8: Experimental Results & Benchmark Evaluation
- **Predictive Performance (5-Fold CV):**
  - $R^2 = \mathbf{0.9657 \pm 0.0042}$ (Baseline Ridge: $0.9152$, Single XGBoost: $0.9545$).
  - $\text{RMSE} = \mathbf{1.2562}$ (Baseline: $2.0106$, $-37.5\%$ error reduction).
  - $\text{MAE} = \mathbf{0.9769}$.
- **Uncertainty Quantification:**
  - Target: $90.0\%$ | Empirical Holdout Coverage: $\mathbf{88.82\%}$ (Calibration error: only $1.18\%$).
  - Mean Prediction Interval Width: $\bar{W} = 4.140$ units.
  - Out-of-Distribution Shift Detection: AUROC = $\mathbf{0.912}$ with $1.89\times$ interval widening.

---

## Slide 9: Comparison with Baselines & Literature
- **Vs. Jourdan et al. (CiP-DMD Baseline, 2023):**
  - $R^2$ improved from $0.88\text{--}0.92$ to $\mathbf{0.9657}$.
  - Added finite-sample conformal intervals where prior work provided only point predictions.
- **The "Correlation Trap" Discovery:**
  - *SHAP Feature Importance:* Attributes highest score ($E[|\phi|] = 1.118$) to cutting temperature.
  - *DoWhy Causal Inference:* Proves cutting temperature causal effect is $\mathbf{0.0000}$ (internal mediator), while feed rate is the true dial ($\hat{\tau} = \mathbf{-0.03215}$).
- **Factory-Level Impact (500 Cylinders across 3 Seeds):**
  - Uncontrolled Baseline Yield: $30.40\%$ $\longrightarrow$ AI Closed-Loop Yield: $\mathbf{72.07\%}$ (**$+41.67\%$ Yield Improvement**).
  - Scrap Rate: $69.60\%$ $\longrightarrow$ $\mathbf{27.93\%}$ (**$-41.80\%$ Scrap Reduction**).

---

## Slide 10: Key Findings, Limitations & Future Work
- **Key Findings:**
  1. Stacking ensemble with physics features delivers state-of-the-art predictive accuracy on CiP-DMD.
  2. Explainability tools (SHAP) can mislead industrial operators unless combined with formal causal DAGs.
  3. Closed-loop parameter throttling prevents the tool wear cliff and dramatically extends tool life.
- **Challenges & Limitations:**
  - Split-conformal assumes exchangeability; severe abrupt domain shifts require adaptive conformal inference.
  - Physical machine dynamics were evaluated on real CiP-DMD data coupled to a calibrated simulator; physical edge deployment requires hardware CNC PLC integration.
- **Future Improvements:**
  - Conformalized Quantile Regression (CQR) for heteroscedastic interval widths.
  - Edge deployment using OPC-UA/MQTT protocols onto real Siemens 840D CNC controllers.

---

## Slide 11: Live Demonstration
*(Switch to live browser running on port 8501)*
- **Tab 1:** Production KPIs & Stacking Accuracy.
- **Tab 2:** 90% Split-Conformal Uncertainty Calibration & Residual Diagnostic Curves.
- **Tab 3:** Causal Backdoor Adjustment vs. TreeExplainer SHAP.
- **Tab 4:** Counterfactual Parameter Prescriptions under Safety Bounds.
- **Tab 5:** Real-Time Distribution Shift Monitoring.
- **Tab 6:** **Live AI Digital Twin:** Step (+1), Batch (+10), Fast Run (+25), Tool Wear Degradation, Automated Inspection, and Closed-Loop Setpoint Modulation.
