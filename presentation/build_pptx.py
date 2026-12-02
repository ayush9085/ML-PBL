"""Build a 15-slide, visually rich, technically defensible capstone presentation strictly grounded in codebase outputs."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN


# ==============================================================================
# Semantic Color Palette (Consistent Across Entire Deck)
# ==============================================================================
BG_DARK = RGBColor(0x0D, 0x13, 0x22)
CARD_BG = RGBColor(0x14, 0x1C, 0x30)
CARD_ALT = RGBColor(0x1A, 0x24, 0x3D)
BORDER_DIM = RGBColor(0x2B, 0x3B, 0x5E)

CYAN = RGBColor(0x38, 0xBD, 0xF8)      # ML / Prediction
PURPLE = RGBColor(0xA8, 0x55, 0xF7)    # Uncertainty Quantification
ORANGE = RGBColor(0xF9, 0x73, 0x16)    # Causal Analysis
GREEN = RGBColor(0x10, 0xB9, 0x81)     # Optimization & Control
RED = RGBColor(0xEF, 0x44, 0x44)       # Failures / Warnings
AMBER = RGBColor(0xF5, 0x9E, 0x0B)

WHITE = RGBColor(0xF8, 0xFA, 0xFC)
SLATE = RGBColor(0xAD, 0xBC, 0xD0)
MUTED = RGBColor(0x64, 0x74, 0x8B)
PURE_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_UI = "Avenir Next"
FONT_MONO = "Menlo"

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "results" / "figures"
ASSET_DIR = Path(__file__).resolve().parent / "assets"
OUT_PPTX = Path(__file__).resolve().parent / "Manufacturing_Process_Intelligence_Deck.pptx"


def new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_slide_base(prs: Presentation, num: int, total: int, kicker: str,
                   title: str, subtitle: str = "", accent: RGBColor = CYAN):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG_DARK

    # Semantic top accent stripe
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    if num > 1:
        ktb = slide.shapes.add_textbox(Inches(0.60), Inches(0.24), Inches(10.0), Inches(0.28))
        ktf = ktb.text_frame
        ktf.margin_left = ktf.margin_top = ktf.margin_bottom = 0
        kp = ktf.paragraphs[0]
        kr = kp.add_run()
        kr.text = kicker.upper()
        kr.font.name = FONT_MONO
        kr.font.size = Pt(10)
        kr.font.bold = True
        kr.font.color.rgb = accent

        ttb = slide.shapes.add_textbox(Inches(0.60), Inches(0.52), Inches(12.1), Inches(0.50))
        ttf = ttb.text_frame
        ttf.word_wrap = True
        ttf.margin_left = ttf.margin_top = ttf.margin_bottom = 0
        tp = ttf.paragraphs[0]
        tr = tp.add_run()
        tr.text = title
        tr.font.name = FONT_UI
        tr.font.size = Pt(24)
        tr.font.bold = True
        tr.font.color.rgb = WHITE

        if subtitle:
            stb = slide.shapes.add_textbox(Inches(0.60), Inches(1.03), Inches(12.1), Inches(0.35))
            stf = stb.text_frame
            stf.word_wrap = True
            stf.margin_left = stf.margin_top = stf.margin_bottom = 0
            sp = stf.paragraphs[0]
            sr = sp.add_run()
            sr.text = subtitle
            sr.font.name = FONT_UI
            sr.font.size = Pt(13)
            sr.font.color.rgb = SLATE

        # Footer
        ftb = slide.shapes.add_textbox(Inches(0.60), Inches(7.12), Inches(10.5), Inches(0.25))
        fp = ftb.text_frame.paragraphs[0]
        fr = fp.add_run()
        fr.text = "Manufacturing Process Intelligence  •  Ayush Pandey & Dhruv Jha  •  Prediction -> UQ -> Causality -> Optimization -> Digital Twin"
        fr.font.name = FONT_UI
        fr.font.size = Pt(9.5)
        fr.font.color.rgb = MUTED

        ntb = slide.shapes.add_textbox(Inches(11.6), Inches(7.12), Inches(1.13), Inches(0.25))
        np_ = ntb.text_frame.paragraphs[0]
        np_.alignment = PP_ALIGN.RIGHT
        nr = np_.add_run()
        nr.text = f"{num:02d} / {total:02d}"
        nr.font.name = FONT_MONO
        nr.font.size = Pt(10)
        nr.font.bold = True
        nr.font.color.rgb = accent

    return slide


def card(slide, x: float, y: float, w: float, h: float,
         bg: RGBColor = CARD_BG, border: RGBColor = BORDER_DIM, top_accent: RGBColor | None = None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = border
    sh.line.width = Pt(1.2)
    if top_accent is not None:
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.14), Inches(y), Inches(w - 0.28), Inches(0.05))
        strip.fill.solid()
        strip.fill.fore_color.rgb = top_accent
        strip.line.fill.background()
    return sh


def txt(slide, x: float, y: float, w: float, h: float,
        paras: list[tuple[str, float, RGBColor, bool, str]],
        align=PP_ALIGN.LEFT, spacing=1.20, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, (content, size, color, bold, font) in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = content
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.bold = bold
        r.font.name = font
    return tb


def rich(slide, x: float, y: float, w: float, h: float,
         items: list[list[tuple[str, float, RGBColor, bool, str]]],
         spacing=1.20, space_after=7):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, runs in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        for content, size, color, bold, font in runs:
            r = p.add_run()
            r.text = content
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.bold = bold
            r.font.name = font
    return tb


def place_image(slide, path: Path, x: float, y: float, max_w: float, max_h: float,
                caption: str = "", frame_bg: RGBColor | None = CARD_BG, frame_border: RGBColor = BORDER_DIM):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / ih
    frame_h = max_h - (0.28 if caption else 0.0)
    pad = 0.14 if frame_bg is not None else 0.0
    w = max_w - pad
    h = w / ratio
    if h > frame_h - pad:
        h = frame_h - pad
        w = h * ratio

    if frame_bg is not None:
        fr = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(max_w), Inches(frame_h))
        fr.adjustments[0] = 0.03
        fr.fill.solid()
        fr.fill.fore_color.rgb = frame_bg
        fr.line.color.rgb = frame_border
        fr.line.width = Pt(1.2)

    slide.shapes.add_picture(
        str(path),
        Inches(x + (max_w - w) / 2.0),
        Inches(y + (frame_h - h) / 2.0),
        Inches(w),
        Inches(h),
    )
    if caption:
        txt(slide, x, y + frame_h + 0.03, max_w, 0.25,
            [(caption, 9.8, SLATE, False, FONT_UI)], align=PP_ALIGN.CENTER, space_after=0)


def build_deck():
    prs = new_deck()
    TOTAL = 16

    # ==========================================================================
    # SLIDE 1 — TITLE (Minimal Hero Image + Dark Overlay)
    # ==========================================================================
    s1 = add_slide_base(prs, 1, TOTAL, "", "", accent=CYAN)
    s1.shapes.add_picture(str(ASSET_DIR / "hero_cnc_twin.jpg"), 0, 0, prs.slide_width, prs.slide_height)

    # Subtle left dark veil card so title text pops with high contrast
    veil = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.15), Inches(6.95), Inches(5.15))
    veil.adjustments[0] = 0.03
    veil.fill.solid()
    veil.fill.fore_color.rgb = BG_DARK
    veil.line.color.rgb = BORDER_DIM
    veil.line.width = Pt(1.0)

    txt(s1, 0.90, 1.48, 6.25, 0.35, [
        ("MACHINE LEARNING PBL  •  FINAL PRESENTATION", 10.5, CYAN, True, FONT_MONO),
    ])
    txt(s1, 0.90, 1.95, 6.30, 1.65, [
        ("Manufacturing Process\nIntelligence", 38, WHITE, True, FONT_UI),
    ], spacing=1.08)
    txt(s1, 0.90, 3.65, 6.25, 0.90, [
        ("From Quality Prediction to a Closed-Loop CNC Digital Twin", 19, ORANGE, True, FONT_UI),
    ], spacing=1.2)
    txt(s1, 0.90, 4.78, 6.35, 1.30, [
        ("Ayush Pandey & Dhruv Jha", 16.5, WHITE, True, FONT_UI),
        ("Machine Learning PBL", 12, CYAN, True, FONT_UI),
        ("Synthetic Causal Manufacturing Benchmark Inspired by TU Darmstadt CiP-DMD | N = 847", 10.5, SLATE, False, FONT_UI),
    ], spacing=1.28, space_after=4)

    # ==========================================================================
    # SLIDE 2 — THE INDUSTRIAL PROBLEM
    # ==========================================================================
    s2 = add_slide_base(
        prs, 2, TOTAL,
        "02 / THE INDUSTRIAL PROBLEM",
        "Predicting Failure After the Cut Isn't Enough",
        "Traditional ML follows Sensors → ML → Quality Score, leaving three critical gaps on the shop floor.",
        accent=RED,
    )

    # Top: Traditional vs Missing Questions
    card(s2, 0.60, 1.50, 12.13, 0.72, bg=CARD_ALT, border=BORDER_DIM)
    txt(s2, 0.85, 1.67, 11.6, 0.42, [
        ("Standard ML Flow:   CNC Sensors  →  Regression Model  →  Point Score (ŷ)      ❌ Stops before action!", 14, WHITE, True, FONT_UI),
    ], align=PP_ALIGN.CENTER)

    # Left: Industrial CNC Production Line Illustration
    place_image(
        s2, ASSET_DIR / "cnc_problem_line.jpg",
        0.60, 2.38, 7.25, 4.50,
        "Defective cylinders accumulate as tool wear progresses when parameters remain static.",
        frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    # Right: 3 Failure Pillars
    problems = [
        ("1. Prediction Uncertainty", "Is ŷ = 81.8% safe or scrap?", PURPLE,
         "Point estimates hide error risk near tolerance boundaries (82.0%)."),
        ("2. Correlation ≠ Intervention", "Don't confuse symptoms with dials", ORANGE,
         "Cutting temperature strongly predicts defects, yet cannot be dialed directly."),
        ("3. Open-Loop Disconnect", "No feedback to Cylinder N+1", RED,
         "In unmanaged runs, static settings crash yield to 30.4% over 500 cylinders."),
    ]
    for i, (p_h, p_sub, col, p_b) in enumerate(problems):
        y = 2.38 + i * 1.52
        card(s2, 8.08, y, 4.65, 1.38, bg=CARD_BG, border=col, top_accent=col)
        txt(s2, 8.28, y + 0.14, 4.25, 1.15, [
            (p_h, 13.5, col, True, FONT_UI),
            (p_sub, 11.5, WHITE, True, FONT_UI),
            (p_b, 11, SLATE, False, FONT_UI),
        ], spacing=1.18, space_after=3)

    # ==========================================================================
    # SLIDE 3 — OUR IDEA / RESEARCH OBJECTIVE
    # ==========================================================================
    s3 = add_slide_base(
        prs, 3, TOTAL,
        "03 / RESEARCH OBJECTIVE & SYSTEM ARCHITECTURE",
        "Predict → Quantify Risk → Find Cause → Optimize → Correct Next Cycle",
        "Moving from passive regression to a closed-loop cyber-physical decision pipeline.",
        accent=CYAN,
    )

    place_image(
        s3, ASSET_DIR / "diagram_system_pipeline.png",
        0.60, 1.52, 12.13, 3.92,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    # Scientific Distinction Strip (Critical!)
    dist_cards = [
        ("OBSERVED BENCHMARK DATA", "847 synthetic-causal cylinders modeled on CiP-DMD; 5-fold CV & holdout tests.", CYAN),
        ("MODEL / CAUSAL ESTIMATES", "Split-conformal bounds (88.82% cov), DoWhy ATE (-0.03215), grid recommendations.", ORANGE),
        ("DIGITAL-TWIN SIMULATION", "Sequential 500-part factory runs (3 seeds); NOT physical CNC deployment.", GREEN),
    ]
    for i, (d_t, d_b, col) in enumerate(dist_cards):
        x = 0.60 + i * 4.10
        card(s3, x, 5.62, 3.93, 1.25, bg=CARD_ALT, border=col)
        txt(s3, x + 0.16, 5.74, 3.61, 1.05, [
            (d_t, 9.8, col, True, FONT_MONO),
            (d_b, 11.2, WHITE, False, FONT_UI),
        ], spacing=1.2)

    # ==========================================================================
    # SLIDE 4 — DATASET & MANUFACTURING PROCESS
    # ==========================================================================
    s4 = add_slide_base(
        prs, 4, TOTAL,
        "04 / DATASET & PROCESS TRACEABILITY",
        "Benchmark Process: 4-Stage Pneumatic Cylinder Manufacturing",
        "847 cylinders generated by CiPDataLoader mirroring the TU Darmstadt CiP-DMD multi-stage line.",
        accent=CYAN,
    )

    stages = [
        ("RAW BILLET", "Material & Shopfloor", "ambient_temp (°C)\ntool_wear_index\n(0.05 – 0.95)", SLATE),
        ("1. CNC MILLING", "Rough & Finish Cut", "milling_feed_rate\nspindle_speed_milling\nvibration_rms, cut_temp", CYAN),
        ("2. CNC TURNING", "Cylindrical OD", "turning_feed\nturning_cutting_speed\nturning_vibration_rms", CYAN),
        ("3. DRILLING", "Boring & Ports", "drilling_thrust_force\ndrilling_torque", ORANGE),
        ("4. ASSEMBLY & QA", "Quality Target", "press_fit_force, cycle_time\nquality_score (64.9–93.0)\nPass ≥ 82.0 (55.0%)", GREEN),
    ]
    for i, (s_k, s_h, s_b, col) in enumerate(stages):
        x = 0.60 + i * 2.48
        card(s4, x, 1.58, 2.24, 2.85, bg=CARD_BG, border=col, top_accent=col)
        txt(s4, x + 0.14, 1.78, 1.96, 2.50, [
            (s_k, 10, col, True, FONT_MONO),
            (s_h, 13.5, WHITE, True, FONT_UI),
            (s_b, 10.5, SLATE, False, FONT_MONO),
        ], spacing=1.25, space_after=6)
        if i < 4:
            txt(s4, x + 2.24, 2.75, 0.24, 0.4, [("→", 18, SLATE, True, FONT_UI)], align=PP_ALIGN.CENTER)

    # Bottom verification summary cards
    card(s4, 0.60, 4.70, 5.95, 2.15, bg=CARD_ALT, border=BORDER_DIM, top_accent=CYAN)
    txt(s4, 0.84, 4.82, 5.45, 1.92, [
        ("DATASET & TARGET VERIFICATION (cip_dmd_processed.csv)", 10, CYAN, True, FONT_MONO),
        ("• Shape: 847 cylinders × 16 dataset columns | 13 predictive raw signals.", 11.4, WHITE, False, FONT_UI),
        ("• 3 Non-Predictive Columns: part_id (ID), quality_score (target), quality_pass (label).", 11.4, CYAN, True, FONT_UI),
        ("• Target: quality_score ∈ [45.0, 99.5] (64.88–92.98 obs., mean 81.85; 55.0% pass ≥ 82).", 11.4, WHITE, False, FONT_UI),
    ], spacing=1.16, space_after=3)

    card(s4, 6.78, 4.70, 5.95, 2.15, bg=CARD_ALT, border=BORDER_DIM, top_accent=ORANGE)
    txt(s4, 7.02, 4.84, 5.45, 1.88, [
        ("SCIENTIFIC NOTE ON DATA ORIGIN", 10, ORANGE, True, FONT_MONO),
        ("• Synthetic causal benchmark generated by CiPDataLoader(seed=42), inspired by TU Darmstadt CiP-DMD.", 11.6, WHITE, False, FONT_UI),
        ("• Retains known ground-truth confounding (tool_wear_index) so causal backdoor recovery can be evaluated.", 11.6, SLATE, False, FONT_UI),
    ], spacing=1.20)

    # ==========================================================================
    # SLIDE 5 — DATA PREPARATION & PHYSICS FEATURE ENGINEERING
    # ==========================================================================
    s5 = add_slide_base(
        prs, 5, TOTAL,
        "05 / FEATURE ENGINEERING & DATA SPLITTING",
        "13 Predictive Raw Signals + 7 Physics Features = 20 Model Inputs",
        "16 CSV columns minus 3 non-predictive fields yield 13 raw signals; domain physics adds 7 mechanistic features.",
        accent=CYAN,
    )

    # Left: Feature Engineering Pipeline
    card(s5, 0.60, 1.55, 6.10, 5.30, bg=CARD_BG, border=BORDER_DIM, top_accent=CYAN)
    txt(s5, 0.84, 1.72, 5.65, 0.48, [
        ("16 COLS -> 13 RAW SIGNALS + 7 PHYSICS = 20 INPUTS", 10.2, CYAN, True, FONT_MONO),
    ])
    phys = [
        ("milling_cutting_power & specific_cutting_energy", "Speed × est. torque per feed — tracks shear load."),
        ("thermal_vibration_index", "milling_cut_temp × vibration_rms — heat-chatter coupling."),
        ("tool_stress_factor", "tool_wear_index × drilling_thrust — plunge overload."),
        ("feed_speed_ratio & turning_dynamic_pressure", "Cross-stage kinematic ratios across milling & turning."),
        ("assembly_impedance", "press_fit_force × assembly_cycle_time — press-fit energy."),
    ]
    for idx, (fn, fd) in enumerate(phys):
        y = 2.18 + idx * 0.72
        card(s5, 0.84, y, 5.62, 0.64, bg=CARD_ALT, border=BORDER_DIM)
        txt(s5, 0.98, y + 0.06, 5.34, 0.52, [
            (fn, 10.6, CYAN, True, FONT_MONO),
            (fd, 10.6, SLATE, False, FONT_UI),
        ], spacing=1.14, space_after=1)

    txt(s5, 0.84, 5.88, 5.62, 0.88, [
        ("Why Physics Features? Ablation indicates GBR fits non-linearities directly (0.9545 → 0.9549); physics features supply interpretable structure for causal adjustment & optimization.", 11.4, WHITE, False, FONT_UI),
    ], spacing=1.18)

    # Right: Split Visual & Leakage Lesson
    card(s5, 6.95, 1.55, 5.78, 5.30, bg=CARD_BG, border=PURPLE, top_accent=PURPLE)
    txt(s5, 7.18, 1.74, 5.3, 0.40, [("EXCHANGEABLE 60 / 20 / 20 SPLIT (N = 847)", 10.5, PURPLE, True, FONT_MONO)])

    # Horizontal proportional split bar
    splits_bar = [
        (7.18, 3.18, "60% TRAIN FIT\nn = 508", CYAN),
        (10.40, 1.06, "20% CAL\nn = 169", PURPLE),
        (11.50, 1.06, "20% TEST\nn = 170", GREEN),
    ]
    for bx, bw, blbl, bcol in splits_bar:
        sh = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(2.26), Inches(bw), Inches(0.82))
        sh.adjustments[0] = 0.08
        sh.fill.solid()
        sh.fill.fore_color.rgb = CARD_ALT
        sh.line.color.rgb = bcol
        sh.line.width = Pt(1.8)
        txt(s5, bx + 0.04, 2.38, bw - 0.08, 0.60, [(blbl, 10, bcol, True, FONT_MONO)], align=PP_ALIGN.CENTER, spacing=1.15)

    rich(s5, 7.18, 3.30, 5.32, 3.35, [
        [("Why Calibration MUST Be Independent:\n", 13.5, PURPLE, True, FONT_UI),
         ("Conformal prediction assumes new test residuals come from the same distribution as calibration residuals.", 12, WHITE, False, FONT_UI)],
        [("If you calibrate on training rows:\n", 13.5, RED, True, FONT_UI),
         ("The ensemble has memorized those points, shrinking residuals artificially. In our early bug check, calibrating on training rows collapsed real empirical coverage to 38.8%!", 12, WHITE, False, FONT_UI)],
        [("With Strict 3-Way Split (Unseen n = 169):\n", 13.5, GREEN, True, FONT_UI),
         ("Residuals reflect true generalization error, restoring empirical holdout coverage to 88.82% (89.41% in ablation).", 12, WHITE, False, FONT_UI)],
    ], spacing=1.22, space_after=8)

    # ==========================================================================
    # SLIDE 6 — MODEL EXPERIMENTS
    # ==========================================================================
    s6 = add_slide_base(
        prs, 6, TOTAL,
        "06 / MODEL EXPERIMENTS & SELECTION",
        "Which Model Performed Best — And Why Choose Stacking?",
        "Comparing Ridge, Random Forest, Gradient Boosting & Stacking across 5-Fold CV and 5-Tier Ablation.",
        accent=CYAN,
    )

    place_image(
        s6, ASSET_DIR / "chart_model_experiments.png",
        0.60, 1.52, 12.13, 4.30,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    # Bottom answer cards
    ans = [
        ("HOLDOUT SPLIT (n=170)", "Random Forest (0.9658) & Stacking (0.9657) tie closely; both clearly beat GBR (0.9610).", CYAN),
        ("5-FOLD CROSS-VALIDATION", "Stacking wins overall CV: R² = 0.9668 ± 0.0057, RMSE = 1.2747, MAE = 1.0231.", GREEN),
        ("WHY STACKING + RIDGE?", "Ridge (α=0.5) meta-learner weights diverse tree families (bagging + boosting) without overfitting 508 train rows.", ORANGE),
    ]
    for i, (a_t, a_b, col) in enumerate(ans):
        x = 0.60 + i * 4.10
        card(s6, x, 5.95, 3.93, 0.98, bg=CARD_ALT, border=col)
        txt(s6, x + 0.14, 6.03, 3.65, 0.84, [
            (a_t, 9.5, col, True, FONT_MONO),
            (a_b, 10.5, WHITE, False, FONT_UI),
        ], spacing=1.18, space_after=2)

    # ==========================================================================
    # SLIDE 7 — FINAL PREDICTIVE MODEL
    # ==========================================================================
    s7 = add_slide_base(
        prs, 7, TOTAL,
        "07 / FINAL PREDICTIVE ARCHITECTURE",
        "Stacking Super Learner: 4 Tree Families + Ridge Meta-Learner",
        "20 model inputs (13 raw + 7 physics) yield holdout R² = 0.9657 (MAE < 1 pt on a 100-point quality score).",
        accent=CYAN,
    )

    place_image(
        s7, ASSET_DIR / "diagram_stacking_arch.png",
        0.60, 1.52, 6.15, 3.65,
        "Implemented in ManufacturingPredictor.build_stacking_ensemble() (cv=5, HAS_XGB=True).",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    # Holdout metrics row
    metrics_7 = [
        ("HOLDOUT R²", "0.9657", CYAN),
        ("HOLDOUT RMSE", "1.2562", WHITE),
        ("HOLDOUT MAE", "0.9769", GREEN),
    ]
    for i, (m_l, m_v, col) in enumerate(metrics_7):
        x = 0.60 + i * 2.08
        card(s7, x, 5.32, 1.98, 1.48, bg=CARD_ALT, border=col, top_accent=col)
        txt(s7, x + 0.12, 5.50, 1.74, 1.15, [
            (m_l, 9.5, SLATE, True, FONT_MONO),
            (m_v, 22, col, True, FONT_MONO),
            ("n = 170 unseen", 9.5, MUTED, False, FONT_UI),
        ], align=PP_ALIGN.CENTER, spacing=1.2)

    # Right: Real Actual vs Predicted plot from project
    place_image(
        s7, FIG_DIR / "06_actual_vs_predicted_and_residuals.png",
        6.98, 1.52, 5.75, 5.28,
        "Real Project Plot (Ablation 80/20 Split R² = 0.9573): Tight 1:1 fit and unbiased residuals (μ = -0.046).",
        frame_bg=PURE_WHITE, frame_border=CYAN,
    )

    # ==========================================================================
    # SLIDE 8 — PREDICTION IS NOT ENOUGH: CONFORMAL UNCERTAINTY
    # ==========================================================================
    s8 = add_slide_base(
        prs, 8, TOTAL,
        "08 / UNCERTAINTY QUANTIFICATION (SPLIT CONFORMAL)",
        "Prediction Is Not Enough: Does Part CYL_0542 Actually Pass?",
        "Distribution-free finite-sample intervals flag borderline parts and automatically widen under tool wear drift.",
        accent=PURPLE,
    )

    place_image(
        s8, ASSET_DIR / "chart_conformal_cyl0542.png",
        0.60, 1.52, 5.95, 3.45,
        "", frame_bg=CARD_BG, frame_border=PURPLE,
    )

    card(s8, 0.60, 5.06, 5.95, 1.84, bg=CARD_ALT, border=BORDER_DIM, top_accent=PURPLE)
    rich(s8, 0.80, 5.20, 5.55, 1.62, [
        [("Why 90% Target Coverage? ", 12.5, PURPLE, True, FONT_UI),
         ("Captures 88.82% holdout coverage with a tight ±2.06 pt margin (mean width 4.1277).", 12, WHITE, False, FONT_UI)],
        [("Adaptive Shift Response (W > 0.65): ", 12.5, AMBER, True, FONT_UI),
         ("Nominal 90.83% (width 5.41) → Shifted 95.08% (width 6.09, +12.4% expansion).", 12, WHITE, False, FONT_UI)],
    ], spacing=1.20, space_after=6)

    place_image(
        s8, FIG_DIR / "02_conformal_coverage.png",
        6.78, 1.52, 5.95, 5.38,
        "Real Project Plot (First 40 Test Cylinders): Observed quality scores inside the 90% conformal envelope.",
        frame_bg=PURE_WHITE, frame_border=PURPLE,
    )

    # ==========================================================================
    # SLIDE 9 — EXPLAINABILITY ≠ CAUSALITY (SIGNATURE SLIDE)
    # ==========================================================================
    s9 = add_slide_base(
        prs, 9, TOTAL,
        "09 / CAUSAL INFERENCE (DOWHY BACKDOOR ADJUSTMENT)",
        "SHAP Tells Us What Predicts Failure. Causality Tells Us What to Change.",
        "Under the causal DAG, adjusting for confounders separates actionable CNC dials from thermal symptoms.",
        accent=ORANGE,
    )

    place_image(
        s9, ASSET_DIR / "diagram_causal_dag.png",
        0.60, 1.50, 6.05, 4.45,
        "Domain DAG from ManufacturingCausalEngine.get_domain_causal_graph()",
        frame_bg=CARD_BG, frame_border=ORANGE,
    )

    place_image(
        s9, FIG_DIR / "03_shap_vs_causal_correlation_trap.png",
        6.85, 1.50, 5.88, 3.25,
        "Real Project Plot: SHAP (Left) vs. DoWhy Backdoor ATE (Right)",
        frame_bg=PURE_WHITE, frame_border=ORANGE,
    )

    card(s9, 6.85, 4.90, 5.88, 1.98, bg=CARD_ALT, border=ORANGE)
    rich(s9, 7.05, 5.02, 5.48, 1.76, [
        [("The Symptom Trap: ", 12.5, RED, True, FONT_UI),
         ("SHAP ranks cutting temp #2 (1.118) — 3.8× above feed rate (0.297) — because heat co-varies with tool wear.", 11.8, WHITE, False, FONT_UI)],
        [("DoWhy Backdoor Estimate: ", 12.5, GREEN, True, FONT_UI),
         ("Adjusting for {tool_wear_index, ambient_temp} yields Feed ATE = −0.03215 pts/mm/min (refutation p = 1.000).", 11.8, WHITE, False, FONT_UI)],
    ], spacing=1.18, space_after=6)

    # Bottom causal takeaway bar on left
    card(s9, 0.60, 6.05, 6.05, 0.82, bg=CARD_ALT, border=BORDER_DIM)
    txt(s9, 0.78, 6.14, 5.70, 0.66, [
        ("DAG Assumption: Tool wear drives both operator feed/speed choices and surface quality — blocking the backdoor path removes confounding.", 11.2, SLATE, False, FONT_UI),
    ], spacing=1.16)

    # ==========================================================================
    # SLIDE 10 — HETEROGENEOUS EFFECT / TOOL WEAR (DOUBLE ML CATE)
    # ==========================================================================
    s10 = add_slide_base(
        prs, 10, TOTAL,
        "10 / HETEROGENEOUS CAUSAL EFFECTS (DOUBLE ML)",
        "Adaptive Control Rationale: Feed-Rate Sensitivity Under Tool Wear",
        "Robinson-style DML estimates conditional effects τ(x) in quality pts per +1 mm/min across 847 cylinders.",
        accent=ORANGE,
    )

    place_image(
        s10, ASSET_DIR / "chart_cate_regimes.png",
        0.60, 1.52, 6.25, 4.35,
        "HeterogeneousCausalEstimator.fit_dml_cate(): same unscaled units (pts per mm/min) & confounders W.",
        frame_bg=CARD_BG, frame_border=ORANGE,
    )

    # Right: Two-machine comparison + transparent Estimand Comparison note
    card(s10, 7.08, 1.52, 5.65, 1.80, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s10, 7.30, 1.66, 5.20, 1.58, [
        ("FRESH INSERT (W < 0.25, n = 196)", 10, GREEN, True, FONT_MONO),
        ("Mean CATE = +0.0328  |  Median = +0.0176 pts/(mm/min)", 13.5, WHITE, True, FONT_UI),
        ("Near nominal 195 mm/min on sharp tools, higher feed maintains quality while cutting cycle time.", 11.5, SLATE, False, FONT_UI),
    ], spacing=1.18, space_after=3)

    card(s10, 7.08, 3.44, 5.65, 1.92, bg=CARD_BG, border=RED, top_accent=RED)
    txt(s10, 7.30, 3.58, 5.20, 1.68, [
        ("WORN INSERT (W > 0.70, n = 234)  VS.  MID (n = 417)", 10, RED, True, FONT_MONO),
        ("Worn: Mean = −0.6702 | Median = −0.2738 pts/(mm/min)", 13.5, WHITE, True, FONT_UI),
        ("Mid (0.25–0.70): Median = +0.0413, while Mean = −0.6754 due to noisy 1/res_T ratio outliers.", 11.5, SLATE, False, FONT_UI),
    ], spacing=1.18, space_after=3)

    card(s10, 7.08, 5.48, 5.65, 1.38, bg=CARD_ALT, border=ORANGE)
    txt(s10, 7.28, 5.56, 5.25, 1.24, [
        ("ESTIMAND NOTE: WHY CATE DIFFERS FROM GLOBAL ATE (−0.03215)", 9.5, ORANGE, True, FONT_MONO),
        ("Global DoWhy ATE uses linear backdoor OLS (−0.03215). DML fits RF on per-sample ratios (res_Y / res_T), magnifying variance near res_T ≈ 0; medians & worn-regime drop remain directionally consistent.", 10.6, WHITE, False, FONT_UI),
    ], spacing=1.15, space_after=2)

    card(s10, 0.60, 5.98, 6.25, 0.88, bg=CARD_ALT, border=BORDER_DIM)
    txt(s10, 0.78, 6.08, 5.90, 0.68, [
        ("Takeaway: Static G-code cannot fit every wear state — worn tools (W > 0.70) require feed throttling.", 11.8, WHITE, True, FONT_UI),
    ], spacing=1.18)

    # ==========================================================================
    # SLIDE 11 — FROM PREDICTION TO ACTION (CONSTRAINED OPTIMIZER)
    # ==========================================================================
    s11 = add_slide_base(
        prs, 11, TOTAL,
        "11 / PRESCRIPTIVE OPTIMIZATION",
        "From Prediction to Action: Bounded Kinematic Search",
        "ProcessOptimizer evaluates 589 safe CNC settings to estimate improved parameters within machine bounds.",
        accent=GREEN,
    )

    place_image(
        s11, ASSET_DIR / "diagram_optimizer_workflow.png",
        0.60, 1.52, 5.65, 4.90,
        "", frame_bg=CARD_BG, frame_border=GREEN,
    )

    # Right top: Objective + Why Grid instead of Gradient Descent
    card(s11, 6.48, 1.52, 6.25, 2.32, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    rich(s11, 6.70, 1.66, 5.80, 2.08, [
        [("Multi-Objective Formulation:\n", 12, GREEN, True, FONT_UI),
         ("max_(f, s)  w_q · ŷ(f, s)  −  w_c · (195 / f)  −  0.0002 · [(f − f₀)² + 0.001(s − s₀)²]\n", 10.8, WHITE, True, FONT_MONO),
         ("Bounds: Feed ∈ [160, 220] mm/min  •  Spindle ∈ [2900, 3350] RPM", 11.4, SLATE, False, FONT_UI)],
        [("Why 589-Pt Grid Instead of Gradient Descent (L-BFGS-B)? ", 11.8, CYAN, True, FONT_UI),
         ("Tree ensembles have flat zero-gradient surfaces; a 31×19 grid finds the bounded optimum reliably.", 11.4, SLATE, False, FONT_UI)],
    ], spacing=1.18, space_after=6)

    # Right bottom: Model-Estimated Counterfactuals (Clearly labeled as model estimates!)
    card(s11, 6.48, 3.94, 6.25, 2.50, bg=CARD_ALT, border=BORDER_DIM, top_accent=CYAN)
    txt(s11, 6.70, 4.06, 5.80, 0.34, [("MODEL-ESTIMATED COUNTERFACTUAL CASES (HOLDOUT SET)", 10.2, CYAN, True, FONT_MONO)])
    rich(s11, 6.70, 4.42, 5.80, 1.90, [
        [("• CYL_0542 (W=0.55): ", 11.5, AMBER, True, FONT_UI),
         ("Feed 197.8 → 168.0, RPM 3081 → 2900  ⇒  Model Est. 81.80% → 82.73% (+0.93%)", 11.2, WHITE, False, FONT_UI)],
        [("• CYL_0014 (W=0.79): ", 11.5, RED, True, FONT_UI),
         ("Feed 209.5 → 160.0, RPM 3157 → 2900  ⇒  Model Est. 72.97% → 74.53% (+1.56%)", 11.2, WHITE, False, FONT_UI)],
        [("• CYL_0188 (W=0.135): ", 11.5, GREEN, True, FONT_UI),
         ("Feed 185.9 → 196.0, RPM 3196 → 3300  ⇒  Model Est. 90.45% → 90.65% (+0.21%)", 11.2, WHITE, False, FONT_UI)],
    ], spacing=1.15, space_after=4)

    txt(s11, 6.48, 6.52, 6.25, 0.34, [
        ("Counterfactual gains above are model-estimated outcomes under alternative setpoints, not physical cuts.", 10.2, MUTED, False, FONT_UI),
    ])

    # ==========================================================================
    # SLIDE 12 — CLOSED-LOOP DIGITAL TWIN (HERO ARCHITECTURE SLIDE)
    # ==========================================================================
    s12 = add_slide_base(
        prs, 12, TOTAL,
        "12 / CLOSED-LOOP DIGITAL TWIN ARCHITECTURE",
        "Sequential Cyber-Physical Simulation: Cylinder N → Cylinder N+1",
        "Stateful CNC machine, Taylor-like tool wear evolution, anomaly watchdog, virtual QA, and AI feedback.",
        accent=GREEN,
    )

    place_image(
        s12, ASSET_DIR / "diagram_closed_loop_twin.png",
        0.60, 1.48, 12.13, 4.30,
        "", frame_bg=CARD_BG, frame_border=GREEN,
    )

    # Bottom 4 engineering subsystem cards
    subsys = [
        ("Tool Wear Law", "0.0035·(RPM/3150)^1.2·(f/190)^0.8\nChatter spikes past W > 0.65", RED),
        ("Anomaly Watchdog", "0.45·GB + 0.40·RF + 0.15·IsoForest\nAUROC 0.9878, F1 0.9649, FAR 2.14%", AMBER),
        ("Auto Tool Swap", "If W ≥ 0.85, controller mandates\ntool swap (resets W ≈ 0.06–0.09)", GREEN),
        ("Energy Model", "Spindle (RPM·Torque/9550) + 2.2 kW\naux power integrated over cycle time", CYAN),
    ]
    for i, (st, sb, col) in enumerate(subsys):
        x = 0.60 + i * 3.08
        card(s12, x, 5.92, 2.90, 1.04, bg=CARD_ALT, border=col)
        txt(s12, x + 0.12, 5.98, 2.66, 0.92, [
            (st, 10.5, col, True, FONT_UI),
            (sb, 9.5, WHITE, False, FONT_MONO),
        ], spacing=1.18, space_after=2)

    # ==========================================================================
    # SLIDE 13 — DOES CLOSED-LOOP CONTROL ACTUALLY HELP?
    # ==========================================================================
    s13 = add_slide_base(
        prs, 13, TOTAL,
        "13 / DIGITAL-TWIN SIMULATION BENCHMARK",
        "500-Part Digital-Twin Simulation: Unmanaged Baseline vs. AI Control",
        "Simulated comparison across 100, 250, and 500 cylinders averaged over 3 random seeds (42, 101, 2024).",
        accent=GREEN,
    )

    # 4 Headline Simulated KPI Tiles
    sim_kpis = [
        ("500-PART YIELD", "30.4% → 72.1%", "+41.67 pp simulated gain", GREEN),
        ("500-PART SCRAP", "69.0% → 27.2%", "-41.80 pp scrap cut", CYAN),
        ("MEAN QUALITY", "76.94 → 86.55", "+9.61 pts average score", PURPLE),
        ("SIMULATED ENERGY", "66.8 → 50.6 kWh", "24.2% energy saved (2 swaps)", ORANGE),
    ]
    for i, (sk_l, sk_v, sk_s, col) in enumerate(sim_kpis):
        x = 0.60 + i * 3.08
        card(s13, x, 1.48, 2.90, 1.15, bg=CARD_ALT, border=col, top_accent=col)
        txt(s13, x + 0.14, 1.58, 2.62, 0.98, [
            (sk_l, 9.2, SLATE, True, FONT_MONO),
            (sk_v, 16.5, col, True, FONT_MONO),
            (sk_s, 10, WHITE, False, FONT_UI),
        ], spacing=1.15, space_after=1)

    place_image(
        s13, ASSET_DIR / "chart_dt_simulation_results.png",
        0.60, 2.75, 12.13, 3.88,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    txt(s13, 0.60, 6.72, 12.13, 0.30, [
        ("Scientific Note: Results above are from Digital-Twin Simulations (137.7 mean AI interventions & 2.0 proactive tool swaps at 500 parts), not physical CNC hardware runs.", 10.2, SLATE, False, FONT_UI),
    ], align=PP_ALIGN.CENTER)

    # ==========================================================================
    # SLIDE 14 — VALIDATION, LIMITATIONS & RESEARCH CONTEXT
    # ==========================================================================
    s14 = add_slide_base(
        prs, 14, TOTAL,
        "14 / VALIDATION, LIMITATIONS & LITERATURE CONTEXT",
        "Critical Evaluation: Verification Suite, Limits & Research Positioning",
        "Distinguishing same-process domain benchmarks from related methodological literature (no fabricated 1:1 claims).",
        accent=ORANGE,
    )

    # Left: Verification + Genuine Limitations
    card(s14, 0.60, 1.52, 5.85, 1.72, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s14, 0.82, 1.64, 5.4, 1.52, [
        ("AUTOMATED VERIFICATION PASSED", 10.2, GREEN, True, FONT_MONO),
        ("• verify_pipeline.py: 5 / 5 core ML, UQ, DoWhy & Optimizer checks passed.", 11.6, WHITE, False, FONT_UI),
        ("• verify_digital_twin.py: 15 / 15 factory & invariant checks passed.", 11.6, WHITE, False, FONT_UI),
        ("• Notebooks 01–08: Executed end-to-end with saved outputs.", 11.6, WHITE, False, FONT_UI),
    ], spacing=1.16, space_after=2)

    card(s14, 0.60, 3.40, 5.85, 3.45, bg=CARD_BG, border=RED, top_accent=RED)
    txt(s14, 0.82, 3.54, 5.4, 3.20, [
        ("GENUINE ENGINEERING LIMITATIONS", 10.2, RED, True, FONT_MONO),
        ("• Simulation vs. Physical CNC: Evaluated on synthetic benchmark & digital twin; shopfloor rollout needs OPC-UA / PLC wiring.", 11.4, WHITE, False, FONT_UI),
        ("• Sample Size (N = 847): Moderate size limits extreme-tail estimation.", 11.4, WHITE, False, FONT_UI),
        ("• Causal Assumptions: Relies on DAG validity & no unmeasured alloy batch confounders (future: IV estimation).", 11.4, WHITE, False, FONT_UI),
        ("• Abrupt Shift: Split conformal handles gradual wear (+12.4% width); sudden shocks need Adaptive Conformal (ACI).", 11.4, WHITE, False, FONT_UI),
    ], spacing=1.15, space_after=4)

    # Right: Apples-to-Apples Literature Table
    card(s14, 6.68, 1.52, 6.05, 5.33, bg=CARD_BG, border=BORDER_DIM, top_accent=ORANGE)
    txt(s14, 6.90, 1.66, 5.6, 0.36, [("RESEARCH CONTEXT & METHODOLOGICAL COMPARISON", 10.2, ORANGE, True, FONT_MONO)])
    lit = [
        ("Same Process Domain — CiP-DMD & SSMSPC",
         "Jourdan et al. (2023), Procedia CIRP: 847-part CiP-DMD benchmark. Note: Metrics are not 1:1 comparable since our work uses a synthetic-causal benchmark inspired by CiP-DMD.", CYAN),
        ("Predictive ML in Manufacturing",
         "Wuest et al. (2016); Chen & Guestrin (2016); Breiman (2001): Open-loop tree/boosting regressors without conformal risk bounds or causal actuation.", SLATE),
        ("Conformal Uncertainty Quantification",
         "Vovk et al. (2005); Angelopoulos & Bates (2021); Uddin et al. (2023): Distribution-free UQ; we add 3-way leakage control & wear-shift monitoring.", PURPLE),
        ("Causal Identification & Double ML",
         "Pearl (2009); Sharma & Kiciman (2020, DoWhy); Chernozhukov et al. (2018, DML): Separates SHAP symptom traps from CNC feed-rate control.", ORANGE),
    ]
    for idx, (l_t, l_b, col) in enumerate(lit):
        y = 2.10 + idx * 1.16
        card(s14, 6.90, y, 5.61, 1.06, bg=CARD_ALT, border=BORDER_DIM)
        txt(s14, 7.04, y + 0.06, 5.33, 0.94, [
            (l_t, 11, col, True, FONT_UI),
            (l_b, 10.5, WHITE, False, FONT_UI),
        ], spacing=1.14, space_after=2)

    # ==========================================================================
    # SLIDE 15 — VERIFIED END-TO-END MODEL RESULTS SCREENSHOT
    # ==========================================================================
    s_res = add_slide_base(
        prs, 15, TOTAL,
        "15 / VERIFIED MODEL EXECUTION & PIPELINE RESULTS",
        "End-to-End Pipeline Execution: Live Model Results Screenshot",
        "Captured directly from executing verify_pipeline.py across all 5 intelligence modules on N = 847 parts.",
        accent=CYAN,
    )

    place_image(
        s_res, ASSET_DIR / "model_results_screenshot.png",
        0.58, 1.52, 8.20, 5.20,
        "Terminal Capture: python3 verify_pipeline.py — All 5 Modules Verified Successfully",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    cards_res = [
        ("MODEL BENCHMARK [2/5]",
         "Random Forest R2 = 0.9658 (MAE 0.9768, RMSE 1.2540)\nSuper Learner R2 = 0.9657 | Linear R2 = 0.9650",
         CYAN),
        ("CONFORMAL UQ [3/5]",
         "90% Target -> 88.82% Empirical Coverage\nFixed Split Interval Width: +/- 2.06 (4.1277 total)",
         PURPLE),
        ("DOWHY CAUSAL [4/5]",
         "Feed Rate -> Quality ATE = -0.03215 pts/(mm/min)\nPlacebo Refutation p = 1.0 (robust identification)",
         ORANGE),
        ("CONSTRAINED OPTIMIZER [5/5]",
         "Sample Recommendation: 86.54 -> 86.79 (+0.25 pts)\nFeed 192.29->196.0 | RPM 3213.7->3175.0 | Valid: True",
         GREEN),
    ]
    for idx, (c_title, c_body, col) in enumerate(cards_res):
        y = 1.52 + idx * 1.34
        card(s_res, 8.98, y, 3.77, 1.22, bg=CARD_BG, border=BORDER_DIM, top_accent=col)
        txt(s_res, 9.14, y + 0.12, 3.45, 1.02, [
            (c_title, 10.2, col, True, FONT_MONO),
            (c_body, 10.8, WHITE, False, FONT_UI),
        ], spacing=1.18, space_after=3)

    # ==========================================================================
    # SLIDE 16 — LIVE DEMO + FINAL TAKEAWAY
    # ==========================================================================
    s15 = add_slide_base(
        prs, 16, TOTAL,
        "16 / LIVE STREAMLIT SCADA DEMO & CONCLUSION",
        "From Prediction to Closed-Loop Decision Intelligence",
        "Interactive 6-tab Streamlit HMI running locally on port 8501 (Live Digital Twin in Tab 6).",
        accent=GREEN,
    )

    # Left: Real screenshot of actual Streamlit app
    place_image(
        s15, ASSET_DIR / "streamlit_home.png",
        0.60, 1.50, 7.35, 4.65,
        "Actual Live Screenshot: dashboard/app.py running at http://localhost:8501",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    # Live Sequence Strip below screenshot
    card(s15, 0.60, 6.24, 7.35, 0.64, bg=CARD_ALT, border=GREEN)
    txt(s15, 0.72, 6.40, 7.11, 0.34, [
        ("Machine Cylinder -> Predict -> Detect Risk -> Adjust -> Machine Next Cylinder", 10.2, GREEN, True, FONT_MONO),
    ], align=PP_ALIGN.CENTER, space_after=0)

    # Right: Final Takeaway Card + Links
    card(s15, 8.18, 1.50, 4.55, 3.65, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s15, 8.40, 1.72, 4.10, 0.36, [("CORE CONCLUSION", 10.5, GREEN, True, FONT_MONO)])
    rich(s15, 8.40, 2.18, 4.10, 2.75, [
        [("The goal is not merely to predict defective parts.\n", 15, WHITE, True, FONT_UI)],
        [("It is to build an ML system that ", 13.5, SLATE, False, FONT_UI),
         ("knows when it is uncertain", 13.5, PURPLE, True, FONT_UI),
         (", understands ", 13.5, SLATE, False, FONT_UI),
         ("which controls are actionable", 13.5, ORANGE, True, FONT_UI),
         (", and uses those insights to ", 13.5, SLATE, False, FONT_UI),
         ("improve the next simulated manufacturing cycle.", 13.5, GREEN, True, FONT_UI)],
    ], spacing=1.28, space_after=10)

    card(s15, 8.18, 5.32, 4.55, 1.56, bg=CARD_ALT, border=CYAN)
    txt(s15, 8.40, 5.48, 4.10, 1.25, [
        ("PROJECT & DEMO LINKS", 10, CYAN, True, FONT_MONO),
        ("• Live SCADA App:  http://localhost:8501", 11.5, WHITE, True, FONT_UI),
        ("• GitHub Repo:  github.com/ayush9085/ML-PBL", 11.5, CYAN, True, FONT_UI),
        ("• Authors:  Ayush Pandey & Dhruv Jha (ML PBL)", 11, SLATE, False, FONT_UI),
    ], spacing=1.25, space_after=3)

    prs.save(str(OUT_PPTX))
    print(f"Built 16-slide engineering deck: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
