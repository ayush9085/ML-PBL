"""Build a clean, story-driven, image-rich 16-slide presentation strictly grounded in verified project outputs."""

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

CYAN = RGBColor(0x38, 0xBD, 0xF8)      # Prediction / ML
PURPLE = RGBColor(0xA8, 0x55, 0xF7)    # Conformal Uncertainty
ORANGE = RGBColor(0xF9, 0x73, 0x16)    # Causal Discovery
GREEN = RGBColor(0x10, 0xB9, 0x81)     # Optimization & Digital Twin
RED = RGBColor(0xEF, 0x44, 0x44)       # Problem / Scrap Risk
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

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    if num > 1:
        ktb = slide.shapes.add_textbox(Inches(0.60), Inches(0.24), Inches(10.0), Inches(0.28))
        ktf = ktb.text_frame
        ktf.margin_left = ktf.margin_top = ktf.margin_bottom = 0
        kr = ktf.paragraphs[0].add_run()
        kr.text = kicker.upper()
        kr.font.name = FONT_MONO
        kr.font.size = Pt(10.5)
        kr.font.bold = True
        kr.font.color.rgb = accent

        ttb = slide.shapes.add_textbox(Inches(0.60), Inches(0.52), Inches(12.1), Inches(0.50))
        ttf = ttb.text_frame
        ttf.word_wrap = True
        ttf.margin_left = ttf.margin_top = ttf.margin_bottom = 0
        tr = ttf.paragraphs[0].add_run()
        tr.text = title
        tr.font.name = FONT_UI
        tr.font.size = Pt(24)
        tr.font.bold = True
        tr.font.color.rgb = WHITE

        if subtitle:
            stb = slide.shapes.add_textbox(Inches(0.60), Inches(1.03), Inches(12.1), Inches(0.36))
            stf = stb.text_frame
            stf.word_wrap = True
            stf.margin_left = stf.margin_top = stf.margin_bottom = 0
            sr = stf.paragraphs[0].add_run()
            sr.text = subtitle
            sr.font.name = FONT_UI
            sr.font.size = Pt(13.5)
            sr.font.color.rgb = SLATE

        ftb = slide.shapes.add_textbox(Inches(0.60), Inches(7.12), Inches(10.6), Inches(0.25))
        fr = ftb.text_frame.paragraphs[0].add_run()
        fr.text = "Manufacturing Process Intelligence  •  Ayush Pandey & Dhruv Jha  •  Predict -> Doubt -> Cause -> Tune -> Digital Twin"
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
        align=PP_ALIGN.LEFT, spacing=1.22, space_after=5):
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
         spacing=1.22, space_after=7):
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
    # SLIDE 1 — TITLE (Minimal Hero Scene + Clean Typography)
    # ==========================================================================
    s1 = add_slide_base(prs, 1, TOTAL, "", "", accent=CYAN)
    s1.shapes.add_picture(str(ASSET_DIR / "hero_cnc_twin.jpg"), 0, 0, prs.slide_width, prs.slide_height)

    veil = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.15), Inches(6.95), Inches(5.15))
    veil.adjustments[0] = 0.03
    veil.fill.solid()
    veil.fill.fore_color.rgb = BG_DARK
    veil.line.color.rgb = BORDER_DIM
    veil.line.width = Pt(1.0)

    txt(s1, 0.90, 1.48, 6.25, 0.35, [
        ("MACHINE LEARNING PBL  •  STORY OF A SMART CNC LINE", 10.5, CYAN, True, FONT_MONO),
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
    # SLIDE 2 — STORY OPENER: IMAGINE THE SHOPFLOOR PROBLEM
    # ==========================================================================
    s2 = add_slide_base(
        prs, 2, TOTAL,
        "02 / CHAPTER 1: THE PROBLEM",
        "Imagine Walking Into a CNC Factory at Shift End...",
        "Today's AI works like a smoke alarm with no sprinkler — it flags bad parts only after metal is wasted.",
        accent=RED,
    )

    place_image(
        s2, ASSET_DIR / "cnc_problem_line.jpg",
        0.60, 1.52, 7.35, 5.28,
        "As cutters wear down under fixed G-code, defective cylinders pile up at the end of the line.",
        frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    story_gaps = [
        ("1. BLIND SCORE", "How sure are you?", PURPLE,
         "A model guesses 81.8 (barely under 82). Should an operator scrap the part or ship it?"),
        ("2. FAKE CULPRIT", "Heat is a fever, not the dial", ORANGE,
         "Hot cutting zones signal bad parts, yet operators can't directly dial temperature down."),
        ("3. NO FEEDBACK LOOP", "Yield drops to ~30%", RED,
         "Predicting failure after the cut doesn't save Cylinder #101 when the tool keeps wearing."),
    ]
    for i, (g_tag, g_h, col, g_b) in enumerate(story_gaps):
        y = 1.55 + i * 1.76
        card(s2, 8.18, y, 4.55, 1.56, bg=CARD_BG, border=col, top_accent=col)
        txt(s2, 8.40, y + 0.14, 4.10, 1.32, [
            (g_tag, 10, col, True, FONT_MONO),
            (g_h, 14.5, WHITE, True, FONT_UI),
            (g_b, 11.8, SLATE, False, FONT_UI),
        ], spacing=1.22, space_after=3)

    # ==========================================================================
    # SLIDE 3 — OUR SOLUTION: FIVE QUESTIONS BEFORE EVERY CUT
    # ==========================================================================
    s3 = add_slide_base(
        prs, 3, TOTAL,
        "03 / CHAPTER 2: OUR SOLUTION",
        "Five Questions That Turn Passive AI Into a Self-Correcting Loop",
        "Predict quality -> Measure doubt -> Find the true dial -> Search safer speeds -> Fix the next cycle.",
        accent=CYAN,
    )

    place_image(
        s3, ASSET_DIR / "diagram_system_pipeline.png",
        0.60, 1.54, 12.13, 4.00,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    reality_check = [
        ("BENCHMARK DATA", "847 synthetic-causal parts built around the TU Darmstadt CiP-DMD line.", CYAN),
        ("MODEL & CAUSAL ESTIMATES", "Safety bounds & speed fixes tested on unseen parts and DoWhy checks.", ORANGE),
        ("VIRTUAL FACTORY RUNS", "500-part closed-loop tests inside our Digital Twin (not real CNC hardware).", GREEN),
    ]
    for i, (r_t, r_b, col) in enumerate(reality_check):
        x = 0.60 + i * 4.10
        card(s3, x, 5.72, 3.93, 1.15, bg=CARD_ALT, border=col)
        txt(s3, x + 0.16, 5.84, 3.61, 0.94, [
            (r_t, 9.8, col, True, FONT_MONO),
            (r_b, 11.5, WHITE, False, FONT_UI),
        ], spacing=1.22)

    # ==========================================================================
    # SLIDE 4 — MEET THE 4-STAGE CYLINDER FACTORY (DATASET STORY)
    # ==========================================================================
    s4 = add_slide_base(
        prs, 4, TOTAL,
        "04 / CHAPTER 3: THE FACTORY & DATASET",
        "Inside the 4-Stage Pneumatic Cylinder Line",
        "Each cylinder travels through four CNC & assembly stations while 13 sensors listen in real time.",
        accent=CYAN,
    )

    place_image(
        s4, ASSET_DIR / "diagram_4stage_factory.png",
        0.60, 1.52, 12.13, 4.15,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    card(s4, 0.60, 5.82, 5.95, 1.08, bg=CARD_ALT, border=CYAN)
    txt(s4, 0.82, 5.93, 5.50, 0.88, [
        ("THE DATASET IN PLAIN WORDS", 10, CYAN, True, FONT_MONO),
        ("847 cylinders × 16 columns: 13 machine signals + ID, quality score (avg 81.9), and pass/fail label (pass >= 82).", 11.8, WHITE, False, FONT_UI),
    ], spacing=1.2)

    card(s4, 6.78, 5.82, 5.95, 1.08, bg=CARD_ALT, border=ORANGE)
    txt(s4, 7.00, 5.93, 5.50, 0.88, [
        ("WHY SYNTHETIC-CAUSAL BENCHMARK?", 10, ORANGE, True, FONT_MONO),
        ("Generated by CiPDataLoader(seed=42) inspired by CiP-DMD so we know ground-truth tool-wear confounding.", 11.8, WHITE, False, FONT_UI),
    ], spacing=1.2)

    # ==========================================================================
    # SLIDE 5 — TEACHING AI PHYSICS & KEEPING CONFIDENCE HONEST
    # ==========================================================================
    s5 = add_slide_base(
        prs, 5, TOTAL,
        "05 / CHAPTER 4: FEATURE PHYSICS & HONEST DATA LOCK",
        "Giving Sensors Physical Meaning — Without Cheating on Evaluation",
        "We add 7 physics clues to raw signals (20 inputs total) and lock away 20% strictly to keep bounds honest.",
        accent=PURPLE,
    )

    place_image(
        s5, ASSET_DIR / "diagram_physics_split.png",
        0.60, 1.50, 12.13, 4.35,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    card(s5, 0.60, 5.96, 5.95, 0.94, bg=CARD_ALT, border=CYAN)
    txt(s5, 0.82, 6.06, 5.50, 0.76, [
        ("WHY 7 PHYSICS CLUES?", 9.8, CYAN, True, FONT_MONO),
        ("Heat × chatter and cutting power translate raw sensor spikes into domain cues for causal tuning.", 11.5, WHITE, False, FONT_UI),
    ], spacing=1.18)

    card(s5, 6.78, 5.96, 5.95, 0.94, bg=CARD_ALT, border=PURPLE)
    txt(s5, 7.00, 6.06, 5.50, 0.76, [
        ("THE LEAKAGE LESSON", 9.8, PURPLE, True, FONT_MONO),
        ("Checking confidence on memorized training rows collapses coverage to ~39%; locking unseen calibration rows keeps ~89%.", 11.5, WHITE, False, FONT_UI),
    ], spacing=1.18)

    # ==========================================================================
    # SLIDE 6 — MODEL BAKE-OFF: WHO EARNED THE JOB?
    # ==========================================================================
    s6 = add_slide_base(
        prs, 6, TOTAL,
        "06 / CHAPTER 5: MODEL SELECTION",
        "Four Models Raced — Combining Diverse Trees Won Overall",
        "5-Fold cross-validation and ablation trials show ensemble stacking cuts error ~29% over a linear baseline.",
        accent=CYAN,
    )

    place_image(
        s6, ASSET_DIR / "chart_model_experiments.png",
        0.60, 1.52, 12.13, 4.32,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    card(s6, 0.60, 5.96, 5.95, 0.94, bg=CARD_ALT, border=CYAN)
    txt(s6, 0.82, 6.06, 5.50, 0.76, [
        ("STACKING LEADS CROSS-VALIDATION", 9.8, CYAN, True, FONT_MONO),
        ("Stacking leads 5-fold CV (R² ≈ 0.967) and ties Random Forest at the top on the unseen test split.", 11.5, WHITE, False, FONT_UI),
    ], spacing=1.18)

    card(s6, 6.78, 5.96, 5.95, 0.94, bg=CARD_ALT, border=GREEN)
    txt(s6, 7.00, 6.06, 5.50, 0.76, [
        ("WHY NOT BET ON ONE TREE MODEL?", 9.8, GREEN, True, FONT_MONO),
        ("A Ridge meta-learner blends bagging and boosting strengths smoothly without overfitting 508 training rows.", 11.5, WHITE, False, FONT_UI),
    ], spacing=1.18)

    # ==========================================================================
    # SLIDE 7 — INSIDE THE WINNING STACKING PREDICTOR
    # ==========================================================================
    s7 = add_slide_base(
        prs, 7, TOTAL,
        "07 / CHAPTER 6: PREDICTION ENGINE",
        "Inside the Super Learner: 4 Tree Experts + 1 Ridge Referee",
        "Achieving less than 1 point average error on a 100-point quality scale across unseen cylinders.",
        accent=CYAN,
    )

    place_image(
        s7, ASSET_DIR / "diagram_stacking_arch.png",
        0.60, 1.52, 6.15, 3.72,
        "Four diverse tree algorithms feed a Ridge meta-learner inside ManufacturingPredictor.",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    kpis_7 = [
        ("TEST ACCURACY", "0.966", "Holdout R²", CYAN),
        ("AVERAGE ERROR", "< 1 pt", "MAE 0.98 / 100", GREEN),
        ("UNSEEN EXAM", "170", "Held-out parts", WHITE),
    ]
    for i, (k_l, k_v, k_s, col) in enumerate(kpis_7):
        x = 0.60 + i * 2.08
        card(s7, x, 5.36, 1.98, 1.48, bg=CARD_ALT, border=col, top_accent=col)
        txt(s7, x + 0.10, 5.52, 1.78, 1.18, [
            (k_l, 9.5, SLATE, True, FONT_MONO),
            (k_v, 22, col, True, FONT_MONO),
            (k_s, 10.5, SLATE, False, FONT_UI),
        ], align=PP_ALIGN.CENTER, spacing=1.18)

    place_image(
        s7, FIG_DIR / "06_actual_vs_predicted_and_residuals.png",
        6.98, 1.52, 5.75, 5.32,
        "Real Project Plot: Tight 1:1 quality alignment with residuals centered near zero.",
        frame_bg=PURE_WHITE, frame_border=CYAN,
    )

    # ==========================================================================
    # SLIDE 8 — "WAIT... IS PART CYL_0542 SAFE?" (UNCERTAINTY)
    # ==========================================================================
    s8 = add_slide_base(
        prs, 8, TOTAL,
        "08 / CHAPTER 7: HONEST UNCERTAINTY",
        "\"Is Part CYL_0542 Safe?\" — Drawing a Confidence Band Around Every Guess",
        "Split Conformal Prediction warns operators whenever the pass/fail line (82.0) falls inside the error band.",
        accent=PURPLE,
    )

    place_image(
        s8, ASSET_DIR / "chart_conformal_cyl0542.png",
        0.60, 1.52, 5.95, 3.55,
        "", frame_bg=CARD_BG, frame_border=PURPLE,
    )

    card(s8, 0.60, 5.18, 5.95, 1.72, bg=CARD_ALT, border=BORDER_DIM, top_accent=PURPLE)
    rich(s8, 0.80, 5.32, 5.55, 1.48, [
        [("What the Operator Sees: ", 13, PURPLE, True, FONT_UI),
         ("Instead of just \"81.8\", AI reports [79.7, 83.9] — catching ~89% of unseen truths (90% target).", 12, WHITE, False, FONT_UI)],
        [("Smart Drift Warning: ", 13, AMBER, True, FONT_UI),
         ("When cutters wear heavily, intervals automatically widen by +12% so risk never hides.", 12, WHITE, False, FONT_UI)],
    ], spacing=1.22, space_after=6)

    place_image(
        s8, FIG_DIR / "02_conformal_coverage.png",
        6.78, 1.52, 5.95, 5.38,
        "Real Project Plot: Actual part quality scores tracking smoothly inside our 90% safety envelope.",
        frame_bg=PURE_WHITE, frame_border=PURPLE,
    )

    # ==========================================================================
    # SLIDE 9 — THE TEMPERATURE TRAP (SHAP VS CAUSALITY WITH VISUAL SCENE)
    # ==========================================================================
    s9 = add_slide_base(
        prs, 9, TOTAL,
        "09 / CHAPTER 8: THE CAUSAL DETECTIVE",
        "The Temperature Trap: Why SHAP Alone Can Fool Factory Engineers",
        "Heat rises whenever a worn blade rubs harder — so heat predicts failure, but Feed Rate is the dial you turn.",
        accent=ORANGE,
    )

    place_image(
        s9, ASSET_DIR / "temperature_trap_scene.jpg",
        0.60, 1.52, 5.95, 4.18,
        "Visual Contrast: Overheating worn tool (symptom) vs. adjusting the CNC feed dial (true lever).",
        frame_bg=CARD_BG, frame_border=ORANGE,
    )

    place_image(
        s9, FIG_DIR / "03_shap_vs_causal_correlation_trap.png",
        6.78, 1.52, 5.95, 4.18,
        "Real Project Plot: SHAP importance (Left) vs. DoWhy Backdoor Causal Effect (Right).",
        frame_bg=PURE_WHITE, frame_border=ORANGE,
    )

    card(s9, 0.60, 5.82, 5.95, 1.06, bg=CARD_ALT, border=RED)
    txt(s9, 0.80, 5.92, 5.55, 0.88, [
        ("SHAP'S ILLUSION", 9.8, RED, True, FONT_MONO),
        ("SHAP ranks cutting heat #2 (3.8× higher than feed rate) simply because heat mirrors tool wear.", 11.6, WHITE, False, FONT_UI),
    ], spacing=1.18)

    card(s9, 6.78, 5.82, 5.95, 1.06, bg=CARD_ALT, border=GREEN)
    txt(s9, 6.98, 5.92, 5.55, 0.88, [
        ("DOWHY'S CAUSAL ANSWER", 9.8, GREEN, True, FONT_MONO),
        ("Blocking tool wear & ambient heat confirms Feed Rate causally shifts quality (placebo check p = 1.0).", 11.6, WHITE, False, FONT_UI),
    ], spacing=1.18)

    # ==========================================================================
    # SLIDE 10 — FRESH BLADE VS WORN BLADE (DOUBLE ML STORY)
    # ==========================================================================
    s10 = add_slide_base(
        prs, 10, TOTAL,
        "10 / CHAPTER 9: ADAPTIVE CONTROL",
        "Same Speed Dial, Opposite Outcomes: Fresh Tool vs. Worn Tool",
        "Double Machine Learning proves why fixed G-code fails — high feed is fine early, dangerous late.",
        accent=ORANGE,
    )

    place_image(
        s10, ASSET_DIR / "chart_cate_regimes.png",
        0.60, 1.52, 6.45, 5.32,
        "Double ML CATE across 847 parts: quality sensitivity (pts per +1 mm/min feed) by tool wear.",
        frame_bg=CARD_BG, frame_border=ORANGE,
    )

    card(s10, 7.28, 1.52, 5.45, 1.65, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s10, 7.50, 1.66, 5.00, 1.40, [
        ("FRESH CUTTER (W < 0.25)", 10, GREEN, True, FONT_MONO),
        ("Safe to Run Fast  (+0.03 mean effect)", 14.5, WHITE, True, FONT_UI),
        ("A sharp tool slices cleanly, keeping quality steady while saving machining time.", 11.8, SLATE, False, FONT_UI),
    ], spacing=1.2, space_after=3)

    card(s10, 7.28, 3.30, 5.45, 1.75, bg=CARD_BG, border=RED, top_accent=RED)
    txt(s10, 7.50, 3.44, 5.00, 1.50, [
        ("WORN CUTTER (W > 0.70)", 10, RED, True, FONT_MONO),
        ("Slow Down or Scrap  (-0.67 mean / -0.27 med.)", 14.5, WHITE, True, FONT_UI),
        ("Pushing high feed on a dull blade amplifies chatter and causes severe quality drops.", 11.8, SLATE, False, FONT_UI),
    ], spacing=1.2, space_after=3)

    card(s10, 7.28, 5.18, 5.45, 1.66, bg=CARD_ALT, border=ORANGE)
    txt(s10, 7.48, 5.28, 5.05, 1.48, [
        ("WHY NOT JUST ONE AVERAGE NUMBER?", 9.8, ORANGE, True, FONT_MONO),
        ("Global DoWhy gives one factory-wide slope (-0.032), whereas Double ML uncovers how sharply that penalty spikes once tools wear past W > 0.70.", 11.4, WHITE, False, FONT_UI),
    ], spacing=1.2)

    # ==========================================================================
    # SLIDE 11 — FINDING A SAFER SPEED (PRESCRIPTIVE OPTIMIZER)
    # ==========================================================================
    s11 = add_slide_base(
        prs, 11, TOTAL,
        "11 / CHAPTER 10: TURNING INSIGHT INTO ACTION",
        "Searching 589 Safe Machine Settings to Rescue Borderline Parts",
        "Instead of blind gradient steps on flat tree surfaces, our optimizer checks bounded RPM & feed grids.",
        accent=GREEN,
    )

    place_image(
        s11, ASSET_DIR / "diagram_optimizer_workflow.png",
        0.60, 1.52, 5.85, 5.28,
        "", frame_bg=CARD_BG, frame_border=GREEN,
    )

    card(s11, 6.68, 1.52, 6.05, 1.98, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s11, 6.90, 1.68, 5.60, 1.72, [
        ("HOW THE OPTIMIZER THINKS", 10.2, GREEN, True, FONT_MONO),
        ("Balances higher predicted quality against fast cycle time and smooth dial changes inside safe limits (Feed 160–220 mm/min, RPM 2900–3350).", 12.2, WHITE, False, FONT_UI),
        ("Grid search cleanly beats gradient descent (L-BFGS-B) because tree predictions form flat step plateaus.", 11.2, SLATE, False, FONT_UI),
    ], spacing=1.2, space_after=4)

    card(s11, 6.68, 3.65, 6.05, 2.75, bg=CARD_ALT, border=CYAN, top_accent=CYAN)
    txt(s11, 6.90, 3.79, 5.60, 0.36, [("MODEL-ESTIMATED COUNTERFACTUAL RESCUES", 10, CYAN, True, FONT_MONO)])
    rich(s11, 6.90, 4.18, 5.60, 2.10, [
        [("• Borderline Part (CYL_0542):  ", 12, AMBER, True, FONT_UI),
         ("81.8  ->  82.7  (Crosses 82 pass line!)", 12, WHITE, True, FONT_UI)],
        [("• Heavy Wear Part (CYL_0014): ", 12, RED, True, FONT_UI),
         ("73.0  ->  74.5  (Throttles feed to 160)", 12, WHITE, False, FONT_UI)],
        [("• Fresh Tool Part (CYL_0188): ", 12, GREEN, True, FONT_UI),
         ("90.5  ->  90.7  (Faster cut, quality kept)", 12, WHITE, False, FONT_UI)],
    ], spacing=1.28, space_after=8)

    txt(s11, 6.68, 6.50, 6.05, 0.34, [
        ("Scientific Note: These are model-estimated outcomes under alternative settings, not physical CNC cuts.", 10.2, MUTED, False, FONT_UI),
    ])

    # ==========================================================================
    # SLIDE 12 — MEET THE CLOSED-LOOP DIGITAL TWIN
    # ==========================================================================
    s12 = add_slide_base(
        prs, 12, TOTAL,
        "12 / CHAPTER 11: CLOSING THE LOOP",
        "Every Cut Teaches the Next: Inside the Closed-Loop Digital Twin",
        "A virtual replica tracks wear, catches anomalies early, and tunes RPM & feed automatically between cycles.",
        accent=GREEN,
    )

    place_image(
        s12, ASSET_DIR / "digital_twin_hologram.jpg",
        0.60, 1.52, 5.15, 3.68,
        "Cyber-physical CNC mirror updating wear state every cycle.",
        frame_bg=CARD_BG, frame_border=GREEN,
    )

    card(s12, 0.60, 5.42, 5.15, 1.44, bg=CARD_ALT, border=CYAN)
    txt(s12, 0.80, 5.52, 4.75, 1.26, [
        ("FOUR GUARDRAILS RUNNING EVERY CYCLE", 9.8, CYAN, True, FONT_MONO),
        ("• Wear Law & Auto Tool Swap when wear >= 0.85\n• Anomaly Watchdog (0.988 AUROC) + Energy Tracker", 11.8, WHITE, False, FONT_UI),
    ], spacing=1.22, space_after=3)

    place_image(
        s12, ASSET_DIR / "diagram_closed_loop_twin.png",
        5.95, 1.52, 6.78, 5.34,
        "9-step stateful loop from Cylinder N to Cylinder N+1 without data leakage.",
        frame_bg=CARD_BG, frame_border=GREEN,
    )

    # ==========================================================================
    # SLIDE 13 — DIGITAL-TWIN RESULTS: STATIC LINE VS AI FACTORY
    # ==========================================================================
    s13 = add_slide_base(
        prs, 13, TOTAL,
        "13 / CHAPTER 12: VIRTUAL FACTORY RESULTS",
        "500-Part Digital-Twin Showdown: Static G-Code vs. AI Control",
        "Averaged over 3 random seeds: proactive feed tuning & tool swaps keep yield high as blades age.",
        accent=GREEN,
    )

    sim_kpis = [
        ("SIMULATED YIELD", "30% -> 72%", "+41.7 pp gain", GREEN),
        ("SIMULATED SCRAP", "69% -> 27%", "-41.8 pp less waste", CYAN),
        ("MEAN QUALITY", "77 -> 87", "+9.6 pts higher", PURPLE),
        ("ENERGY SAVED", "24% Less", "66.8 -> 50.6 kWh", ORANGE),
    ]
    for i, (sk_l, sk_v, sk_s, col) in enumerate(sim_kpis):
        x = 0.60 + i * 3.08
        card(s13, x, 1.48, 2.90, 1.15, bg=CARD_ALT, border=col, top_accent=col)
        txt(s13, x + 0.14, 1.58, 2.62, 0.98, [
            (sk_l, 9.5, SLATE, True, FONT_MONO),
            (sk_v, 18, col, True, FONT_MONO),
            (sk_s, 10.5, WHITE, False, FONT_UI),
        ], spacing=1.15, space_after=1)

    place_image(
        s13, ASSET_DIR / "chart_dt_simulation_results.png",
        0.60, 2.74, 12.13, 3.92,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    txt(s13, 0.60, 6.72, 12.13, 0.30, [
        ("Scientific Note: Results come from closed-loop Digital-Twin simulations (137.7 mean AI interventions & 2 proactive swaps at 500 parts), not physical CNC trials.", 10.2, SLATE, False, FONT_UI),
    ], align=PP_ALIGN.CENTER)

    # ==========================================================================
    # SLIDE 14 — RESEARCH COMPARISON & NOVELTY (DEDICATED CLEAR SLIDE)
    # ==========================================================================
    s14 = add_slide_base(
        prs, 14, TOTAL,
        "14 / CHAPTER 13: RESEARCH COMPARISON & NOVELTY",
        "How Our System Compares to Prior Research — And What Is New",
        "Prior papers tackle accuracy, uncertainty, or causality in silos; we unify all five into closed-loop control.",
        accent=ORANGE,
    )

    place_image(
        s14, ASSET_DIR / "diagram_paper_comparison.png",
        0.60, 1.50, 12.13, 4.35,
        "", frame_bg=CARD_BG, frame_border=BORDER_DIM,
    )

    card(s14, 0.60, 5.96, 5.95, 0.94, bg=CARD_ALT, border=ORANGE)
    txt(s14, 0.82, 6.06, 5.50, 0.76, [
        ("*HONEST DOMAIN COMPARISON (CIP-DMD)", 9.6, ORANGE, True, FONT_MONO),
        ("Jourdan et al. (2023) studies real 847-part CiP-DMD lines; numbers aren't 1:1 comparable since ours uses a synthetic-causal benchmark.", 11.2, WHITE, False, FONT_UI),
    ], spacing=1.18)

    card(s14, 6.78, 5.96, 5.95, 0.94, bg=CARD_ALT, border=GREEN)
    txt(s14, 7.00, 6.06, 5.50, 0.76, [
        ("OUR CORE ENGINEERING NOVELTY", 9.6, GREEN, True, FONT_MONO),
        ("First unified framework here linking Stacking + Leak-Free Conformal + DoWhy/DML + Grid Optimizer + Sequential Digital Twin.", 11.2, WHITE, False, FONT_UI),
    ], spacing=1.18)

    # ==========================================================================
    # SLIDE 15 — VERIFIED PIPELINE OUTPUT & HONEST LIMITATIONS
    # ==========================================================================
    s15 = add_slide_base(
        prs, 15, TOTAL,
        "15 / CHAPTER 14: VERIFIED EXECUTION & HONEST LIMITS",
        "Running Proof: All 5 Intelligence Modules Verified End-to-End",
        "Captured directly from running verify_pipeline.py, paired with clear boundaries before factory rollout.",
        accent=CYAN,
    )

    place_image(
        s15, ASSET_DIR / "model_results_screenshot.png",
        0.58, 1.52, 8.05, 5.25,
        "Live Terminal Run: python3 verify_pipeline.py — 5 / 5 intelligence modules verified.",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    card(s15, 8.85, 1.52, 3.88, 2.35, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s15, 9.05, 1.66, 3.48, 2.10, [
        ("VERIFICATION SUITE PASSED", 10, GREEN, True, FONT_MONO),
        ("• 5 / 5 core ML, Conformal, DoWhy & Optimizer tests pass\n• 15 / 15 Digital Twin checks pass\n• Notebooks 01–08 executed cleanly", 11.8, WHITE, False, FONT_UI),
    ], spacing=1.25, space_after=4)

    card(s15, 8.85, 4.04, 3.88, 2.72, bg=CARD_BG, border=RED, top_accent=RED)
    txt(s15, 9.05, 4.18, 3.48, 2.45, [
        ("HONEST LIMITS & NEXT STEPS", 10, RED, True, FONT_MONO),
        ("• Simulated twin vs real machine: next step is OPC-UA / PLC deployment\n• N = 847 synthetic-causal data\n• Sudden shocks need Adaptive Conformal Inference (ACI)", 11.6, WHITE, False, FONT_UI),
    ], spacing=1.22, space_after=4)

    # ==========================================================================
    # SLIDE 16 — LIVE STREAMLIT SCADA DEMO & CLOSING STORY
    # ==========================================================================
    s16 = add_slide_base(
        prs, 16, TOTAL,
        "16 / EPILOGUE: LIVE SCADA DEMO & CONCLUSION",
        "From Predicting Failures to Steering the Next Cut",
        "6-tab interactive industrial HMI running live on port 8501 (Live Digital Twin in Tab 6).",
        accent=GREEN,
    )

    place_image(
        s16, ASSET_DIR / "streamlit_home.png",
        0.60, 1.50, 7.35, 4.65,
        "Live App Screenshot: dashboard/app.py running locally at http://localhost:8501",
        frame_bg=CARD_BG, frame_border=CYAN,
    )

    card(s16, 0.60, 6.24, 7.35, 0.64, bg=CARD_ALT, border=GREEN)
    txt(s16, 0.72, 6.40, 7.11, 0.34, [
        ("Machine Cut -> Predict -> Check Risk -> Tune Speed -> Machine Next Part", 10.5, GREEN, True, FONT_MONO),
    ], align=PP_ALIGN.CENTER, space_after=0)

    card(s16, 8.18, 1.50, 4.55, 3.65, bg=CARD_BG, border=GREEN, top_accent=GREEN)
    txt(s16, 8.40, 1.72, 4.10, 0.36, [("THE TAKEAWAY", 10.5, GREEN, True, FONT_MONO)])
    rich(s16, 8.40, 2.18, 4.10, 2.75, [
        [("Great industrial AI doesn't just predict bad parts.\n", 15.5, WHITE, True, FONT_UI)],
        [("It ", 13.8, SLATE, False, FONT_UI),
         ("knows when to doubt", 13.8, PURPLE, True, FONT_UI),
         (", spots the ", 13.8, SLATE, False, FONT_UI),
         ("real machine lever", 13.8, ORANGE, True, FONT_UI),
         (", and uses a digital twin to ", 13.8, SLATE, False, FONT_UI),
         ("improve the next simulated cycle.", 13.8, GREEN, True, FONT_UI)],
    ], spacing=1.30, space_after=10)

    card(s16, 8.18, 5.32, 4.55, 1.56, bg=CARD_ALT, border=CYAN)
    txt(s16, 8.40, 5.48, 4.10, 1.25, [
        ("PROJECT & TEAM", 10, CYAN, True, FONT_MONO),
        ("• Live SCADA App:  http://localhost:8501", 11.5, WHITE, True, FONT_UI),
        ("• GitHub Repo:  github.com/ayush9085/ML-PBL", 11.5, CYAN, True, FONT_UI),
        ("• Authors:  Ayush Pandey & Dhruv Jha (ML PBL)", 11.2, SLATE, False, FONT_UI),
    ], spacing=1.25, space_after=3)

    prs.save(str(OUT_PPTX))
    print(f"Built 16-slide story-driven engineering deck: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
