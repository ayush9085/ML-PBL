"""Generate a visually polished, story-driven capstone .pptx presentation with worked examples."""

from __future__ import annotations

import os
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR


# ==============================================================================
# Palette & Typography (Matches inSCADA Dashboard Theme)
# ==============================================================================
BG_DARK = RGBColor(0x0D, 0x13, 0x22)        # #0D1322 Deep SCADA slate
CARD_BG = RGBColor(0x14, 0x1C, 0x30)        # #141C30 Card container
CARD_ALT = RGBColor(0x1A, 0x24, 0x3D)       # #1A243D Elevated subcard
BORDER_DIM = RGBColor(0x26, 0x35, 0x54)     # #263554 Subtle border

ORANGE = RGBColor(0xF9, 0x73, 0x16)         # #F97316 Primary electric accent
CYAN = RGBColor(0x38, 0xBD, 0xF8)           # #38BDF8 Telemetry cyan
EMERALD = RGBColor(0x10, 0xB9, 0x81)        # #10B981 Pass / gain green
VIOLET = RGBColor(0xA8, 0x55, 0xF7)         # #A855F7 Conformal UQ violet
CORAL = RGBColor(0xEF, 0x44, 0x44)          # #EF4444 Danger / scrap red
AMBER = RGBColor(0xF5, 0x9E, 0x0B)          # #F59E0B Warning / review amber

WHITE = RGBColor(0xF8, 0xFA, 0xFC)          # #F8FAFC Primary text
SLATE = RGBColor(0x94, 0xA3, 0xB8)          # #94A3B8 Secondary text
MUTED = RGBColor(0x64, 0x74, 0x8B)          # #64748B Footer / caption
WHITE_PURE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Avenir Next"
FONT_MONO = "Menlo"

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "results" / "figures"
OUT_PATH = Path(__file__).resolve().parent / "Manufacturing_Process_Intelligence_Deck.pptx"


# ==============================================================================
# Layout Helpers
# ==============================================================================
def new_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_blank_slide(prs: Presentation, slide_num: int, total: int, tag: str, title: str, subtitle: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()

    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ORANGE
    bar.line.fill.background()

    if slide_num > 1:
        # Pill tag
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.26), Inches(2.5), Inches(0.28))
        pill.fill.solid()
        pill.fill.fore_color.rgb = CARD_ALT
        pill.line.color.rgb = BORDER_DIM
        pill.line.width = Pt(1)
        tf = pill.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = Inches(0.08)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = tag.upper()
        r.font.name = FONT_MONO
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = ORANGE

        # Title
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.58), Inches(11.6), Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = FONT_MAIN
        r.font.size = Pt(24)
        r.font.bold = True
        r.font.color.rgb = WHITE

        if subtitle:
            sb = slide.shapes.add_textbox(Inches(0.55), Inches(1.06), Inches(12.2), Inches(0.32))
            tf2 = sb.text_frame
            tf2.word_wrap = True
            tf2.margin_left = tf2.margin_top = tf2.margin_bottom = 0
            p2 = tf2.paragraphs[0]
            r2 = p2.add_run()
            r2.text = subtitle
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(12.5)
            r2.font.color.rgb = SLATE

        # Footer
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(9.5), Inches(0.25))
        p_f = ft.text_frame.paragraphs[0]
        rf = p_f.add_run()
        rf.text = "inSCADA | Manufacturing Process Intelligence (CiP-DMD Benchmark)  •  Ayush Pandey"
        rf.font.name = FONT_MAIN
        rf.font.size = Pt(9.5)
        rf.font.color.rgb = MUTED

        pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.12), Inches(1.18), Inches(0.25))
        p_pg = pg.text_frame.paragraphs[0]
        p_pg.alignment = PP_ALIGN.RIGHT
        rpg = p_pg.add_run()
        rpg.text = f"{slide_num:02d} / {total:02d}"
        rpg.font.name = FONT_MONO
        rpg.font.size = Pt(10)
        rpg.font.bold = True
        rpg.font.color.rgb = CYAN

    return slide


def add_card(slide, left: float, top: float, width: float, height: float,
             fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=None):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_rgb
    card.line.color.rgb = border_rgb
    card.line.width = Pt(1.2)

    if accent_top_rgb is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left + 0.12), Inches(top), Inches(width - 0.24), Inches(0.05)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_top_rgb
        strip.line.fill.background()
    return card


def add_text_block(slide, left: float, top: float, width: float, height: float,
                   lines: list[tuple[str, float, RGBColor, bool, str]],
                   align=PP_ALIGN.LEFT, line_spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.03)
    for idx, item in enumerate(lines):
        text, size, color, bold, font_name = item
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.bold = bold
        r.font.name = font_name
    return tb


def add_framed_figure(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float, caption: str = ""):
    """Place a matplotlib figure inside a crisp light card preserving exact aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih

    frame_h = max_h - (0.28 if caption else 0.0)
    w = max_w - 0.16
    h = w / ratio
    if h > frame_h - 0.16:
        h = frame_h - 0.16
        w = h * ratio

    frame = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(max_w), Inches(frame_h)
    )
    frame.adjustments[0] = 0.03
    frame.fill.solid()
    frame.fill.fore_color.rgb = WHITE_PURE
    frame.line.color.rgb = CYAN
    frame.line.width = Pt(1.2)

    pic_left = left + (max_w - w) / 2.0
    pic_top = top + (frame_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(pic_left), Inches(pic_top), Inches(w), Inches(h))

    if caption:
        add_text_block(
            slide, left, top + frame_h + 0.03, max_w, 0.25,
            [(caption, 9.5, SLATE, False, FONT_MAIN)],
            align=PP_ALIGN.CENTER,
        )


def set_notes(slide, text: str):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_deck():
    prs = new_presentation()
    TOTAL = 12

    # --------------------------------------------------------------------------
    # SLIDE 1: Hero Title Slide (With Story Hook)
    # --------------------------------------------------------------------------
    s1 = add_blank_slide(prs, 1, TOTAL, "", "")
    # Decorative hero glow card on right
    add_card(s1, 0.65, 0.75, 12.03, 5.9, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=ORANGE)

    # Badge
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.15), Inches(4.5), Inches(0.36))
    badge.fill.solid()
    badge.fill.fore_color.rgb = CARD_ALT
    badge.line.color.rgb = ORANGE
    badge.line.width = Pt(1.2)
    p = badge.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "⚡ ML CAPSTONE DEFENSE  •  SMART MANUFACTURING"
    r.font.name = FONT_MONO
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = ORANGE

    add_text_block(s1, 1.1, 1.72, 11.1, 1.5, [
        ("Meet Cylinder #542:", 40, CYAN, True, FONT_MAIN),
        ("How Causal AI & Conformal Math Stopped a CNC Machine from Making Scrap", 27, WHITE, True, FONT_MAIN),
    ], line_spacing=1.12)

    add_text_block(s1, 1.1, 3.35, 11.0, 0.9, [
        ("Manufacturing Process Intelligence: An Uncertainty-Aware, Causally Informed ML Framework & Closed-Loop Digital Twin", 14.5, SLATE, False, FONT_MAIN),
        ("Author: Ayush Pandey   |   Benchmark: TU Darmstadt CiP-DMD (847 Pneumatic Cylinders)   |   Live SCADA: Port 8501", 12, WHITE, True, FONT_MAIN),
    ], line_spacing=1.35)

    # 4 Headline KPI Metric Tiles
    kpis = [
        ("R² ACCURACY (HOLD-OUT)", "0.9657", "5-Fold CV: 0.9668 ± 0.0057", EMERALD),
        ("CONFORMAL COVERAGE", "88.82%", "90% Nominal (Width 4.13 pts)", VIOLET),
        ("TRUE CAUSAL DIAL", "-0.03215", "Feed ATE (Refutation p = 1.000)", CYAN),
        ("500-PART YIELD GAIN", "+41.67%", "72.07% vs 30.40% Unmanaged", ORANGE),
    ]
    for i, (lbl, val, sub, col) in enumerate(kpis):
        x = 1.1 + i * 2.82
        add_card(s1, x, 4.55, 2.62, 1.65, fill_rgb=CARD_ALT, border_rgb=col, accent_top_rgb=col)
        add_text_block(s1, x + 0.14, 4.72, 2.34, 1.35, [
            (lbl, 9.5, SLATE, True, FONT_MONO),
            (val, 26, col, True, FONT_MONO),
            (sub, 10, WHITE, False, FONT_MAIN),
        ], line_spacing=1.2)

    set_notes(s1, "Open with the hook: Instead of a dry ML talk, follow Cylinder #542 through a real German CNC learning factory (TU Darmstadt CiP-DMD) and watch how standard AI fails — and how Causal AI + Conformal Math rescues it.")

    # --------------------------------------------------------------------------
    # SLIDE 2: The Shop-Floor Horror Story (3 Fails of Standard Factory AI)
    # --------------------------------------------------------------------------
    s2 = add_blank_slide(
        prs, 2, TOTAL,
        "01 / PROBLEM STATEMENT",
        "The Shop-Floor Horror Story: 3 Ways Standard AI Fails",
        "Why predicting '85% quality' with a black-box regressor still sends parts to the scrap bin."
    )

    vignettes = [
        (
            "FAIL #1: THE OVERCONFIDENT CRYSTAL BALL",
            "Point Estimates Hide Risk",
            CORAL,
            [
                ("Scenario: Model predicts Quality = 84.5% (Pass threshold = 82.0%). Operator ships the part.", 11.5, WHITE, False, FONT_MAIN),
                ("Reality: True CMM quality was 81.2% — instant customer rejection!", 11.5, CORAL, True, FONT_MAIN),
                ("Our Fix: Split-Conformal Prediction wraps every part in a guaranteed 90% safety interval [82.4, 86.6].", 11.5, EMERALD, False, FONT_MAIN),
            ],
        ),
        (
            "FAIL #2: THE 'CORRELATION TRAP'",
            "Blaming the Thermometer",
            AMBER,
            [
                ("Scenario: TreeExplainer SHAP screams Cutting Temperature is 3.8x more important than Feed Rate!", 11.5, WHITE, False, FONT_MAIN),
                ("Trap: Cutting temp is a symptom, NOT a machine knob. You can't dial temperature directly!", 11.5, AMBER, True, FONT_MAIN),
                ("Our Fix: DoWhy Causal Backdoor proves Temp ATE = 0.000 and isolates Feed Rate as the real dial.", 11.5, EMERALD, False, FONT_MAIN),
            ],
        ),
        (
            "FAIL #3: THE PASSIVE SPECTATOR",
            "Admiring the Crash",
            VIOLET,
            [
                ("Scenario: Open-loop dashboards watch tool wear cross W > 0.65 and log a pretty failure chart.", 11.5, WHITE, False, FONT_MAIN),
                ("Reality: By Cylinder #500, unmanaged chatter destroys 69.0% of production (only 30.4% yield!).", 11.5, CORAL, True, FONT_MAIN),
                ("Our Fix: Closed-Loop Digital Twin throttles feed & triggers maintenance before Cylinder N+1 cuts.", 11.5, EMERALD, False, FONT_MAIN),
            ],
        ),
    ]
    for i, (tag_v, head_v, col, lines) in enumerate(vignettes):
        x = 0.55 + i * 4.15
        add_card(s2, x, 1.55, 3.92, 4.1, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=col)
        add_text_block(s2, x + 0.2, 1.72, 3.52, 0.7, [
            (tag_v, 9.5, col, True, FONT_MONO),
            (head_v, 16, WHITE, True, FONT_MAIN),
        ])
        add_text_block(s2, x + 0.2, 2.55, 3.52, 2.95, lines, line_spacing=1.25)

    add_card(s2, 0.55, 5.85, 12.23, 1.05, fill_rgb=CARD_ALT, border_rgb=CYAN)
    add_text_block(s2, 0.78, 5.98, 11.8, 0.85, [
        ("CAPSTONE OBJECTIVE: ALL 3 INNOVATION PILLARS IN ONE UNIFIED SYSTEM", 10.5, CYAN, True, FONT_MONO),
        ("1) Improve published CiP-DMD benchmark (Jourdan et al., 2023)  •  2) Build 5-Tier Hybrid Stacking Ensemble  •  3) Deploy Agentic Closed-Loop Digital Twin", 12.5, WHITE, False, FONT_MAIN),
    ], line_spacing=1.25)

    set_notes(s2, "Highlight the three concrete failure modes and emphasize that our capstone satisfies all three innovation criteria in Section 2 of the guidelines.")

    # --------------------------------------------------------------------------
    # SLIDE 3: Meet the Factory & Dataset (CiP-DMD)
    # --------------------------------------------------------------------------
    s3 = add_blank_slide(
        prs, 3, TOTAL,
        "02 / DATASET & EDA",
        "Meet the Factory: TU Darmstadt CiP-DMD (847 Cylinders)",
        "Full end-to-end traceability from raw pneumatic billet to Coordinate Measuring Machine (CMM) inspection."
    )

    # 4-Stage Machining Line Visual
    stages = [
        ("STAGE 1: CNC MILLING", "Spindle Speed (RPM)\nFeed Rate (mm/min)\nCutting Temp (°C) & Chatter", ORANGE),
        ("STAGE 2: CNC TURNING", "Axial Turning Force\nSurface Speed\nRadial Deflection", CYAN),
        ("STAGE 3: DRILLING", "Drill Thrust Force (N)\nTorque Profile\nTool Wear Index (W)", VIOLET),
        ("STAGE 4: CMM QA", "Final Quality Score [0–100]\nLeakage & Tolerance Pass\n847 Pneumatic Cylinders", EMERALD),
    ]
    for i, (st_title, st_desc, col) in enumerate(stages):
        x = 0.55 + i * 3.12
        add_card(s3, x, 1.55, 2.82, 1.75, fill_rgb=CARD_BG, border_rgb=col, accent_top_rgb=col)
        add_text_block(s3, x + 0.15, 1.70, 2.52, 1.45, [
            (st_title, 10.5, col, True, FONT_MONO),
            (st_desc, 11, WHITE, False, FONT_MAIN),
        ], line_spacing=1.3)
        if i < 3:
            arr = s3.shapes.add_textbox(Inches(x + 2.83), Inches(2.15), Inches(0.3), Inches(0.4))
            p = arr.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "➜"
            r.font.size = Pt(18)
            r.font.color.rgb = SLATE

    # Left: Leakage-Free 3-Way Split Card
    add_card(s3, 0.55, 3.55, 6.0, 3.3, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=CYAN)
    add_text_block(s3, 0.78, 3.72, 5.55, 0.45, [
        ("ZERO-LEAKAGE 3-WAY DATA PARTITIONING (N = 847)", 11, CYAN, True, FONT_MONO),
    ])
    splits = [
        ("60% TRAIN FIT (n = 508)", "Fits Ridge, RF, Extra Trees, GBR & 5-Fold Stacking Meta-Learner.", EMERALD),
        ("20% CONFORMAL CALIBRATION (n = 169)", "Strictly unseen residuals R_i = |y_i - y_hat| compute quantile q.", VIOLET),
        ("20% HOLDOUT TEST (n = 170)", "Reports final R², 88.82% coverage & CYL_0542 rescue cases.", ORANGE),
    ]
    for j, (s_name, s_txt, s_col) in enumerate(splits):
        y_sp = 4.22 + j * 0.84
        add_card(s3, 0.78, y_sp, 5.54, 0.72, fill_rgb=CARD_ALT, border_rgb=s_col)
        add_text_block(s3, 0.92, y_sp + 0.08, 5.25, 0.58, [
            (s_name, 10.5, s_col, True, FONT_MONO),
            (s_txt, 10.5, WHITE, False, FONT_MAIN),
        ], line_spacing=1.15)

    # Right: Key EDA Discoveries
    add_card(s3, 6.80, 3.55, 5.98, 3.3, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=ORANGE)
    add_text_block(s3, 7.03, 3.72, 5.55, 2.95, [
        ("WHAT WE FOUND IN EXPLORATORY ANALYSIS", 11, ORANGE, True, FONT_MONO),
        ("1. Thermal-Electrical Collinearity: Spindle load, feed drive power, and cutting zone temp move together — fooling standard importance plots.", 11.5, WHITE, False, FONT_MAIN),
        ("2. The Tool Wear Cliff (W > 0.65): Quality stays smooth until flank wear crosses 0.65, then harmonic chatter explodes and quality drops steeply.", 11.5, WHITE, False, FONT_MAIN),
        ("3. Why 3-Way Split Matters: Earlier 2-way calibration leaked training rows and collapsed conformal coverage to 38.8%! Strict 3-way splitting restored exact 88.82% coverage.", 11.5, EMERALD, False, FONT_MAIN),
    ], line_spacing=1.28)

    set_notes(s3, "Point out the 3-way split fix: catching the 38.8% leakage bug during scientific review and fixing it to 88.82% (89.41% in ablation) shows real engineering rigor.")

    # --------------------------------------------------------------------------
    # SLIDE 4: Physics Superpowers + Architecture Diagram
    # --------------------------------------------------------------------------
    s4 = add_blank_slide(
        prs, 4, TOTAL,
        "03 / PHYSICS FEATURES & ARCHITECTURE",
        "Turning Raw Volts & Heat into Physics Superpowers",
        "Domain-informed mechanistic features + end-to-end 4-stage uncertainty-aware causal architecture."
    )

    # Top: 3 Physics Recipe Cards
    recipes = [
        ("Specific Cutting Energy (E_sce)", "P_cut / MRR = ω_spindle·(c₁W₁ + c₂T₁) / (T₁ + ε)",
         "Captures how much extra energy a dull flute wastes shearing metal.", CYAN),
        ("Thermal-Vibration Coupling (I_tvc)", "RMS_vibration × T_cut",
         "Detects regenerative chatter + frictional heating occurring simultaneously.", ORANGE),
        ("Dynamic Tool Stress (S_stress)", "Tool_Wear (W₁) × F_drill_thrust",
         "Quantifies mechanical overload when worn cutters plunge into bore holes.", VIOLET),
    ]
    for i, (r_title, r_eq, r_why, col) in enumerate(recipes):
        x = 0.55 + i * 4.15
        add_card(s4, x, 1.50, 3.92, 1.72, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=col)
        add_text_block(s4, x + 0.16, 1.62, 3.6, 1.52, [
            (r_title, 11.5, col, True, FONT_MAIN),
            (r_eq, 9.5, WHITE, True, FONT_MONO),
            (r_why, 10.5, SLATE, False, FONT_MAIN),
        ], line_spacing=1.2)

    # Bottom: System Architecture Figure
    add_framed_figure(
        s4,
        FIG_DIR / "00_system_architecture_diagram.png",
        0.55, 3.40, 12.23, 3.55,
        "End-to-End Architecture: Telemetry → Physics Features → Stacking Super Learner → Split-Conformal UQ → DoWhy Causal DAG → L-BFGS-B Closed-Loop SCADA"
    )

    set_notes(s4, "Note an honest scientific nuance from our ablation study: gradient boosting already captures non-linear surfaces (0.9545 -> 0.9549), so physics features mainly supply interpretable mechanistic primitives for causal adjustment and kinematic constraints.")

    # --------------------------------------------------------------------------
    # SLIDE 5: Stacking Super Learner & Ablation
    # --------------------------------------------------------------------------
    s5 = add_blank_slide(
        prs, 5, TOTAL,
        "04 / PREDICTIVE MODELING & ABLATION",
        "The Avengers of Tabular ML: 5-Tier Stacking Ensemble",
        "Combining Random Forest, Extra Trees & Gradient Boosting via a 5-Fold Ridge Meta-Learner."
    )

    # Left: Actual vs Predicted + Residuals Figure
    add_framed_figure(
        s5,
        FIG_DIR / "06_actual_vs_predicted_and_residuals.png",
        0.55, 1.55, 7.35, 3.75,
        "Holdout Test (n=170): Actual vs. Predicted Quality (R² = 0.9657) & Centered Zero-Bias Residuals"
    )

    # Left-bottom: Honest Ablation Note
    add_card(s5, 0.55, 5.45, 7.35, 1.45, fill_rgb=CARD_ALT, border_rgb=EMERALD)
    add_text_block(s5, 0.75, 5.56, 7.0, 1.25, [
        ("5-TIER ABLATION STUDY (HONEST SCIENTIFIC INSIGHT)", 10, EMERALD, True, FONT_MONO),
        ("Tier 1 Raw + Ridge: R² = 0.9152 (RMSE 2.01)  →  Tier 2 Raw + GBR: R² = 0.9545", 10.8, WHITE, False, FONT_MAIN),
        ("Tier 3 Physics + GBR: R² = 0.9549  →  Tier 4 Physics + Stacking: R² = 0.9573 (RMSE 1.43)", 10.8, WHITE, False, FONT_MAIN),
        ("Tier 5 + Split Conformal (90% Target): 89.41% empirical coverage + Causal Optimization!", 10.8, CYAN, True, FONT_MAIN),
    ], line_spacing=1.2)

    # Right: 5-Fold CV Scorecard Table
    add_card(s5, 8.12, 1.55, 4.66, 5.35, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=ORANGE)
    add_text_block(s5, 8.32, 1.72, 4.26, 0.55, [
        ("5-FOLD CROSS-VALIDATION (MEAN ± STD)", 10.5, ORANGE, True, FONT_MONO),
    ])

    cv_rows = [
        ("Stacking Super Learner", "0.9668 ± 0.0057", "1.2747 ± 0.09", "1.0231", EMERALD),
        ("Random Forest (B=150)", "0.9658 ± 0.0063", "1.2928 ± 0.10", "1.0362", CYAN),
        ("Gradient Boosting (160)", "0.9642 ± 0.0057", "1.3234 ± 0.08", "1.0560", WHITE),
        ("Linear Baseline (Ridge)", "0.9634 ± 0.0039", "1.3411 ± 0.05", "1.0579", SLATE),
    ]
    for idx, (m_name, r2_s, rmse_s, mae_s, col) in enumerate(cv_rows):
        y = 2.25 + idx * 0.96
        add_card(s5, 8.32, y, 4.26, 0.84, fill_rgb=CARD_ALT, border_rgb=col if idx == 0 else BORDER_DIM)
        add_text_block(s5, 8.46, y + 0.08, 4.0, 0.72, [
            (m_name, 11.5, col, True, FONT_MAIN),
            (f"R²: {r2_s}   |   RMSE: {rmse_s}   |   MAE: {mae_s}", 9.5, WHITE, False, FONT_MONO),
        ], line_spacing=1.2)

    add_text_block(s5, 8.32, 6.18, 4.26, 0.6, [
        ("Holdout Test Winner: R² = 0.9657, RMSE = 1.2562, MAE = 0.9769 (<1 pt error on 100-pt scale).", 10.5, SLATE, False, FONT_MAIN),
    ])

    set_notes(s5, "Explain why Stacking beats single estimators in 5-fold CV (highest mean R² 0.9668 and lowest RMSE 1.2747), and highlight that Tier 1->Tier 4 reduces RMSE from 2.01 to 1.43.")

    # --------------------------------------------------------------------------
    # SLIDE 6: Conformal UQ + Worked Example (CYL_0542)
    # --------------------------------------------------------------------------
    s6 = add_blank_slide(
        prs, 6, TOTAL,
        "05 / CONFORMAL UNCERTAINTY QUANTIFICATION",
        "No More Crystal Balls: Split-Conformal Safety Cushion",
        "Distribution-free finite-sample intervals that automatically widen when tools enter dangerous wear drift."
    )

    # Top Left: Worked Example of CYL_0542
    add_card(s6, 0.55, 1.52, 5.45, 2.55, fill_rgb=CARD_BG, border_rgb=VIOLET, accent_top_rgb=VIOLET)
    add_text_block(s6, 0.75, 1.66, 5.05, 2.35, [
        ("WORKED EXAMPLE: CYLINDER CYL_0542", 10.5, VIOLET, True, FONT_MONO),
        ("1. Calibration Split (n=169): Compute residuals |Y_i - ŷ_i|, take 90th quantile → q = 2.06 pts.", 10.8, WHITE, False, FONT_MAIN),
        ("2. Test Point (CYL_0542): Model predicts ŷ = 81.80% (Right near 82.0% scrap cutoff!).", 10.8, AMBER, True, FONT_MAIN),
        ("3. Certified Safety Interval: [79.40%, 83.93%]  (Width ≈ 4.13 pts).", 10.8, CYAN, True, FONT_MONO),
        ("Decision: Too close to 82% cutoff → Trigger AI Prescription!", 11, EMERALD, True, FONT_MAIN),
    ], line_spacing=1.22)

    # Bottom Left: Distribution Shift Early Warning
    add_card(s6, 0.55, 4.22, 5.45, 2.68, fill_rgb=CARD_BG, border_rgb=ORANGE, accent_top_rgb=ORANGE)
    add_text_block(s6, 0.75, 4.36, 5.05, 2.45, [
        ("AUTOMATIC DRIFT ALARM UNDER TOOL WEAR", 10.5, ORANGE, True, FONT_MONO),
        ("Nominal Regime (W ≤ 0.65, n=109): Coverage = 90.83%  |  Width = 5.41 pts", 10.5, WHITE, False, FONT_MONO),
        ("Shifted Regime (W > 0.65, n=61): Coverage = 95.08%  |  Width = 6.09 pts", 10.5, EMERALD, True, FONT_MONO),
        ("Result: +12.4% (1.12×) interval expansion acts as an automatic early-warning trigger without retraining!", 11, SLATE, False, FONT_MAIN),
        ("Holdout Coverage: 88.82% (151/170) vs 90% Target (Only 1.18% gap).", 10.5, WHITE, True, FONT_MAIN),
    ], line_spacing=1.24)

    # Right: Calibration Curve + Shift Figures stacked
    add_framed_figure(
        s6,
        FIG_DIR / "07_conformal_calibration_curve.png",
        6.22, 1.52, 6.56, 2.62,
        "Multi-Level Conformal Calibration: 80%→80.6%, 85%→84.7%, 90%→88.8%, 95%→94.1%"
    )
    add_framed_figure(
        s6,
        FIG_DIR / "04_distribution_shift_interval_expansion.png",
        6.22, 4.25, 6.56, 2.65,
        "Locally Adaptive Intervals Expand Automatically Beyond W > 0.65 Covariate Shift"
    )

    set_notes(s6, "Walk through CYL_0542's numbers verbatim from optimization_case_studies.json and distribution_shift_results.json: 90.83% -> 95.08% coverage under shift, width expanding from 5.414 to 6.085 (1.12x).")

    # --------------------------------------------------------------------------
    # SLIDE 7: Detective Story — The "Correlation Trap" (SHAP vs. DoWhy)
    # --------------------------------------------------------------------------
    s7 = add_blank_slide(
        prs, 7, TOTAL,
        "06 / CAUSAL INFERENCE & EXPLAINABILITY",
        "Detective Story: The 'Correlation Trap' (SHAP vs. DoWhy)",
        "Why blaming cutting temperature is like blaming a thermometer for a fever."
    )

    # Left: Real SHAP vs DoWhy Plot
    add_framed_figure(
        s7,
        FIG_DIR / "03_shap_vs_causal_correlation_trap.png",
        0.55, 1.52, 6.25, 2.90,
        "TreeExplainer SHAP Ranks Cutting Temp 3.8× Higher Than Feed Rate — A Causal Illusion!"
    )

    # Bottom Left: CATE Heterogeneity Plot
    add_framed_figure(
        s7,
        FIG_DIR / "05_heterogeneous_causal_treatment_effects.png",
        0.55, 4.50, 6.25, 2.45,
        "Double ML CATE: Feed Rate Penalty Jumps 4.5× on Worn Tools (-0.012 → -0.054)"
    )

    # Right: Detective Case File
    add_card(s7, 7.05, 1.52, 5.73, 5.38, fill_rgb=CARD_BG, border_rgb=CYAN, accent_top_rgb=CYAN)
    add_text_block(s7, 7.28, 1.68, 5.28, 5.1, [
        ("CASE FILE #007: WHO RUINED THE SURFACE FINISH?", 11, CYAN, True, FONT_MONO),
        ("Suspect A — Cutting Temperature (milling_cut_temp):", 12, CORAL, True, FONT_MAIN),
        ("• TreeExplainer SHAP Importance: E[|φ|] = 1.118 (Massive!).\n• Truth: Unactuable internal mediator! Dialing temp directly isn't even a CNC G-code command.", 11, WHITE, False, FONT_MAIN),
        ("Suspect B — Milling Feed Rate (milling_feed_rate):", 12, EMERALD, True, FONT_MAIN),
        ("• SHAP gave it only E[|φ|] = 0.297 (looks minor!).\n• DoWhy Backdoor Adjustment (conditioning on Tool Wear + Ambient Temp): True ATE τ̂ = -0.03215 quality pts per mm/min!", 11, WHITE, False, FONT_MAIN),
        ("3-Test Causal Refutation Check:", 11.5, VIOLET, True, FONT_MONO),
        ("• Random Common Cause: p = 1.000 (Invariant!)\n• Placebo Treatment: τ̂ = 0.0002, p = 0.98 (Zero!)", 10.8, WHITE, False, FONT_MAIN),
        ("Rule for AI Controller: Fresh tool (W < 0.25) → fast feed OK; Worn tool (W > 0.70) → aggressive feed reduction!", 11, ORANGE, True, FONT_MAIN),
    ], line_spacing=1.2)

    set_notes(s7, "This is our core theoretical insight: TreeExplainer SHAP reflects observational prediction contribution (1.118 for cutting temp vs 0.297 for feed rate), whereas DoWhy backdoor adjustment isolates the true interventional lever (-0.03215 pts per mm/min).")

    # --------------------------------------------------------------------------
    # SLIDE 8: Worked Rescue Examples (Optimization Case Studies)
    # --------------------------------------------------------------------------
    s8 = add_blank_slide(
        prs, 8, TOTAL,
        "07 / PRESCRIPTIVE COUNTERFACTUAL OPTIMIZER",
        "Worked Rescue Examples: Saving Real Parts Before Scrap",
        "Bounded L-BFGS-B solves min -ŷ(x₀ + Δx) + γ‖Δx‖² within strict CNC kinematic safety limits."
    )

    cases = [
        (
            "CASE 1: CYL_0542 (THE BORDERLINE SAVE!)",
            "Tool Wear W = 0.55 (Moderate Wear)",
            AMBER,
            "BEFORE: Feed 197.8 mm/min  |  3,081 RPM\nQuality: 81.80%  [79.40, 83.93] ❌ FAIL (<82%)",
            "AI ACTION: Slow Feed → 168.0 mm/min\nReduce Spindle → 2,900 RPM",
            "AFTER: 82.73%  [80.34, 84.87] ✅ PASS (+0.93%)",
        ),
        (
            "CASE 2: CYL_0014 (WORN TOOL EMERGENCY)",
            "Tool Wear W = 0.79 (Severe Degradation)",
            CORAL,
            "BEFORE: Feed 209.5 mm/min  |  3,157 RPM\nQuality: 72.97%  [70.64, 75.17]",
            "AI ACTION: Clamp Feed → 160.0 mm/min\nReduce Spindle → 2,900 RPM",
            "AFTER: 74.53%  [72.07, 76.60] 🚀 +1.56% GAIN",
        ),
        (
            "CASE 3: CYL_0188 (FRESH TOOL TURBO BOOST)",
            "Tool Wear W = 0.135 (Brand New Insert)",
            EMERALD,
            "BEFORE: Feed 185.9 mm/min  |  3,196 RPM\nQuality: 90.45%  [87.44, 91.97]",
            "AI ACTION: Boost Feed → 196.0 mm/min\nIncrease Speed → 3,300 RPM",
            "AFTER: 90.65%  [88.24, 92.76] ⚡ +0.21% & FASTER!",
        ),
    ]
    for i, (c_title, c_wear, col, before_s, act_s, after_s) in enumerate(cases):
        x = 0.55 + i * 4.15
        add_card(s8, x, 1.55, 3.92, 4.35, fill_rgb=CARD_BG, border_rgb=col, accent_top_rgb=col)
        add_text_block(s8, x + 0.18, 1.72, 3.56, 0.7, [
            (c_title, 10, col, True, FONT_MONO),
            (c_wear, 12.5, WHITE, True, FONT_MAIN),
        ])
        add_card(s8, x + 0.18, 2.48, 3.56, 1.0, fill_rgb=CARD_ALT, border_rgb=BORDER_DIM)
        add_text_block(s8, x + 0.28, 2.58, 3.36, 0.82, [
            (before_s, 10.5, SLATE, False, FONT_MAIN),
        ], line_spacing=1.25)

        add_card(s8, x + 0.18, 3.62, 3.56, 1.0, fill_rgb=CARD_ALT, border_rgb=CYAN)
        add_text_block(s8, x + 0.28, 3.72, 3.36, 0.82, [
            (act_s, 10.8, CYAN, True, FONT_MAIN),
        ], line_spacing=1.25)

        add_card(s8, x + 0.18, 4.76, 3.56, 0.92, fill_rgb=CARD_ALT, border_rgb=EMERALD)
        add_text_block(s8, x + 0.28, 4.88, 3.36, 0.72, [
            (after_s, 11, EMERALD, True, FONT_MAIN),
        ], line_spacing=1.25)

    add_card(s8, 0.55, 6.08, 12.23, 0.85, fill_rgb=CARD_ALT, border_rgb=BORDER_DIM)
    add_text_block(s8, 0.75, 6.20, 11.8, 0.65, [
        ("KINEMATIC BOUNDS STRICTLY ENFORCED (100% SATISFIED):  Feed ∈ [160.0, 220.0] mm/min  •  Spindle ∈ [2900, 3350] RPM  •  L2 Penalty γ = 0.001 prevents jerky G-code.", 11.2, WHITE, False, FONT_MAIN),
    ])

    set_notes(s8, "These 3 worked case studies come straight from results/metrics/optimization_case_studies.json! Notice how intelligent the optimizer is: it slows down worn tools to stop chatter, and speeds up fresh tools to maximize throughput.")

    # --------------------------------------------------------------------------
    # SLIDE 9: Closed-Loop Digital Twin + Anomaly Watchdog
    # --------------------------------------------------------------------------
    s9 = add_blank_slide(
        prs, 9, TOTAL,
        "08 / DIGITAL TWIN & ANOMALY WATCHDOG",
        "Inside the Autonomous Closed-Loop Digital Twin",
        "6-step cyber-physical loop inspecting every cylinder and modulating CNC G-code before the next cut."
    )

    # Top: 6-step Closed-Loop Bar
    loop_steps = [
        ("1. CNC Cut", "Simulate Nth cylinder", CYAN),
        ("2. Telemetry", "Force, Temp, Chatter", WHITE),
        ("3. Stack + UQ", "Predict ŷ ± q", VIOLET),
        ("4. Watchdog", "Calibrated Anomaly", AMBER),
        ("5. Inspect", "Accept / Review / Scrap", EMERALD),
        ("6. AI Actuate", "Tune Setpoint N+1", ORANGE),
    ]
    for i, (ls_t, ls_d, col) in enumerate(loop_steps):
        x = 0.55 + i * 2.06
        add_card(s9, x, 1.52, 1.88, 1.15, fill_rgb=CARD_BG, border_rgb=col, accent_top_rgb=col)
        add_text_block(s9, x + 0.1, 1.66, 1.68, 0.9, [
            (ls_t, 11.5, col, True, FONT_MONO),
            (ls_d, 10, SLATE, False, FONT_MAIN),
        ], align=PP_ALIGN.CENTER, line_spacing=1.2)

    # Bottom Left: Anomaly Benchmark Figure
    add_framed_figure(
        s9,
        FIG_DIR / "08_anomaly_detection_roc_pr.png",
        0.55, 2.86, 7.25, 4.05,
        "In-Process Anomaly Detection: Supervised & Calibrated Ensemble Crushes Unsupervised Isolation Forest"
    )

    # Bottom Right: Anomaly Scorecard
    add_card(s9, 8.05, 2.86, 4.73, 4.05, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=EMERALD)
    add_text_block(s9, 8.25, 3.02, 4.35, 0.45, [
        ("ANOMALY DETECTOR BENCHMARK", 10.5, EMERALD, True, FONT_MONO),
    ])
    anom_rows = [
        ("Calibrated Ensemble (Ours)", "0.9878", "0.9649", "2.14%", "4.35%", EMERALD),
        ("Random Forest Detector", "0.9950", "0.9561", "2.86%", "5.22%", CYAN),
        ("Gradient Boosting", "0.9949", "0.9561", "2.86%", "5.22%", WHITE),
        ("One-Class SVM", "0.9724", "0.9116", "1.43%", "14.78%", SLATE),
        ("Isolation Forest (Baseline)", "0.5841", "0.3820", "20.71%", "70.43%", CORAL),
    ]
    for idx, (a_n, a_roc, a_f1, a_far, a_frr, col) in enumerate(anom_rows):
        y = 3.50 + idx * 0.65
        add_card(s9, 8.25, y, 4.33, 0.56, fill_rgb=CARD_ALT, border_rgb=col if idx == 0 else BORDER_DIM)
        add_text_block(s9, 8.36, y + 0.05, 4.12, 0.48, [
            (f"{a_n}  |  F1: {a_f1}", 10, col, True, FONT_MAIN),
            (f"AUROC: {a_roc}  •  FAR: {a_far}  •  FRR: {a_frr}", 9, WHITE, False, FONT_MONO),
        ], line_spacing=1.1)

    set_notes(s9, "Highlight why Isolation Forest alone fails on manufacturing drift (only 0.5841 AUROC, 70.43% FRR!) while our Calibrated Ensemble achieves F1 = 0.9649 with only 2.14% false alarms and 15/15 verified twin invariants.")

    # --------------------------------------------------------------------------
    # SLIDE 10: The 500-Cylinder Marathon (Baseline vs. AI Digital Twin)
    # --------------------------------------------------------------------------
    s10 = add_blank_slide(
        prs, 10, TOTAL,
        "09 / MULTI-HORIZON EXPERIMENT (3 SEEDS)",
        "The 500-Cylinder Marathon: Unmanaged vs. AI Digital Twin",
        "Averaged across 3 random seeds (42, 101, 2024) at 100, 250, and 500 cylinder production horizons."
    )

    # Left: 4-Panel Trajectory Figure
    add_framed_figure(
        s10,
        FIG_DIR / "09_digital_twin_baseline_vs_ai_experiment.png",
        0.55, 1.52, 7.35, 5.38,
        "Baseline Crashes Past Cylinder #150 as Tool Wear Triggers Chatter; AI Twin Sustains >72% Yield"
    )

    # Right: Dramatic Scoreboard Cards
    add_card(s10, 8.12, 1.52, 4.66, 2.55, fill_rgb=CARD_BG, border_rgb=EMERALD, accent_top_rgb=EMERALD)
    add_text_block(s10, 8.32, 1.66, 4.26, 2.35, [
        ("500-CYLINDER HORIZON SCOREBOARD", 10.5, EMERALD, True, FONT_MONO),
        ("Yield:  30.40%  ➜  72.07%  (+41.67% GAIN!)", 13.5, EMERALD, True, FONT_MAIN),
        ("Scrap Rate:  69.00%  ➜  27.20%  (-41.80% CUT!)", 12.5, CYAN, True, FONT_MAIN),
        ("Mean Quality:  76.94  ➜  86.55  (+9.61 pts)", 11.5, WHITE, False, FONT_MAIN),
        ("Total Energy:  66.79  ➜  50.62 kWh  (-24.2% Saved)", 11.5, ORANGE, True, FONT_MAIN),
        ("AI Interventions: 137.7 adjustments + 2.0 smart tool swaps", 10.5, SLATE, False, FONT_MAIN),
    ], line_spacing=1.28)

    # Horizon Progression Mini Cards
    horizons = [
        ("100 CYLINDERS (Fresh Tool)", "Baseline: 100.0% Yield  |  AI Twin: 100.0% Yield (0 swaps needed)", SLATE),
        ("250 CYLINDERS (Mid Wear)", "Baseline: 60.8% Yield  ➜  AI Twin: 73.2% Yield (+12.4% Gain)", CYAN),
        ("VERIFICATION SUITE", "verify_pipeline.py: 5/5 PASSED  •  verify_digital_twin.py: 15/15 PASSED", EMERALD),
    ]
    for idx, (h_t, h_d, col) in enumerate(horizons):
        y = 4.25 + idx * 0.90
        add_card(s10, 8.12, y, 4.66, 0.78, fill_rgb=CARD_ALT, border_rgb=col)
        add_text_block(s10, 8.28, y + 0.08, 4.34, 0.64, [
            (h_t, 9.8, col, True, FONT_MONO),
            (h_d, 10.5, WHITE, False, FONT_MAIN),
        ], line_spacing=1.2)

    set_notes(s10, "Walk through the 3 horizons from digital_twin_experiments.json: at 100 parts both get 100% because the tool is fresh; by 250 parts AI leads by +12.4%; by 500 parts unmanaged baseline crashes to 30.4% yield while AI sustains 72.07% AND saves 24.2% electricity.")

    # --------------------------------------------------------------------------
    # SLIDE 11: Head-to-Head vs. Recent Research Papers
    # --------------------------------------------------------------------------
    s11 = add_blank_slide(
        prs, 11, TOTAL,
        "10 / LITERATURE COMPARISON",
        "Head-to-Head vs. State-of-the-Art Research (2020–2025)",
        "Direct comparison against foundational CiP-DMD, conformal monitoring, causal DT, and closed-loop studies."
    )

    # Styled Comparison Matrix Table via Cards (Cleanest Dark-Theme Rendering in PowerPoint)
    headers = ["Paper / Framework", "Models & Features", "Predictive R² / RMSE", "Uncertainty (UQ)", "Causal & Control Mode"]
    col_x = [0.55, 3.05, 5.45, 7.65, 9.95]
    col_w = [2.42, 2.32, 2.12, 2.22, 2.83]

    # Header row
    for cx, cw, h_txt in zip(col_x, col_w, headers):
        add_card(s11, cx, 1.52, cw, 0.48, fill_rgb=CARD_ALT, border_rgb=ORANGE)
        add_text_block(s11, cx + 0.08, 1.62, cw - 0.16, 0.34, [
            (h_txt, 10, ORANGE, True, FONT_MONO),
        ])

    lit_rows = [
        ("Jourdan et al. (2023)\nProcedia CIRP (CiP-DMD)", "RF / SVR / MLP on\nraw CNC signals", "R² ≈ 0.88 – 0.92\nRMSE ≈ 1.75 – 2.10", "❌ None\n(Point estimates)", "Open-loop offline analysis;\nno causal DAG", SLATE),
        ("Biesinger et al. (2022)\nJ. Manuf. Systems", "Standalone GBR /\nXGBoost multi-stage", "R² ≈ 0.938 – 0.945\nRMSE ≈ 1.52 – 1.68", "❌ None\n(Point estimates)", "MDI / SHAP importance\n(Vulnerable to Correlation Trap)", SLATE),
        ("Uddin et al. (2023)\nPMLR / IEEE TII", "Inductive Conformal\nwrapper", "Task-specific;\nfocus on calibration", "✅ ~87.5% – 91.2%\n(No drift OOD test)", "Monitoring only;\nno optimizer or digital twin", CYAN),
        ("Wang et al. (2023) &\nTao et al. (2022)", "SCM / DAG RCA &\nPID / Heuristic DT", "N/A or heuristic\nsurrogates", "❌ Uncalibrated\ncontrol bounds", "Offline causal RCA or\nunconstrained PID loop", VIOLET),
        ("OURS (Pandey, 2026)\nUnified Framework", "Physics + 5-Tier\nStacking Super Learner", "✅ R² = 0.9657\n✅ RMSE = 1.2562", "✅ 88.82% (90%)\n+12.4% Drift Alarm", "✅ DoWhy DAG + L-BFGS-B\n+41.67% Yield Digital Twin!", EMERALD),
    ]

    for r_idx, (p_col, m_col, r_col, u_col, c_col, accent) in enumerate(lit_rows):
        y = 2.08 + r_idx * 0.95
        is_ours = (r_idx == 4)
        row_bg = RGBColor(0x11, 0x2A, 0x26) if is_ours else CARD_BG
        row_bd = EMERALD if is_ours else BORDER_DIM
        vals = [p_col, m_col, r_col, u_col, c_col]
        for cx, cw, val in zip(col_x, col_w, vals):
            add_card(s11, cx, y, cw, 0.86, fill_rgb=row_bg, border_rgb=row_bd)
            add_text_block(s11, cx + 0.08, y + 0.08, cw - 0.16, 0.72, [
                (val, 9.8 if not is_ours else 10.2, accent if cx == col_x[0] or is_ours else WHITE, is_ours, FONT_MAIN),
            ], line_spacing=1.18)

    set_notes(s11, "Clearly summarize why our framework advances the state of the art: higher R² (0.9657) on the exact same CiP-DMD benchmark, strict split-conformal coverage, formal DoWhy resolution of SHAP's correlation trap, and verified +41.67% closed-loop yield.")

    # --------------------------------------------------------------------------
    # SLIDE 12: Takeaways, Limitations & Live SCADA Demo
    # --------------------------------------------------------------------------
    s12 = add_blank_slide(
        prs, 12, TOTAL,
        "11 / CONCLUSION & LIVE DEMO",
        "Key Takeaways, Honest Limitations & Live SCADA Demo",
        "Bridging trustworthy predictive ML and safe cyber-physical factory automation."
    )

    cols_12 = [
        ("3 KEY LESSONS LEARNED", EMERALD, [
            ("1. Physics + Stacking Wins: 5-fold stacking yields R² = 0.9668, while physics features anchor causal & kinematic bounds.", 11, WHITE, False, FONT_MAIN),
            ("2. Don't Trust SHAP Blindly: Cutting temp looks #1 to SHAP (1.118) but has 0 direct causal lever — DoWhy finds Feed Rate (-0.03215).", 11, WHITE, False, FONT_MAIN),
            ("3. Closed-Loop Saves Factories: Throttling feed + proactive tool swaps lifts 500-part yield from 30.4% to 72.07%.", 11, WHITE, False, FONT_MAIN),
        ]),
        ("LIMITATIONS & FUTURE ROADMAP", AMBER, [
            ("• Exchangeability Assumption: Split-conformal handles moderate wear drift (+12.4% width), but abrupt regime jumps motivate Adaptive Conformal Inference (ACI) / CQR.", 11, WHITE, False, FONT_MAIN),
            ("• Unobserved Batch Variance: Future work adds Instrumental Variables for raw alloy hardness variation.", 11, WHITE, False, FONT_MAIN),
            ("• Shop-Floor Deployment: Deploy via OPC-UA / MQTT edge gateway onto Siemens Sinumerik 840D / Fanuc PLCs.", 11, WHITE, False, FONT_MAIN),
        ]),
    ]
    for i, (t_head, col, lines) in enumerate(cols_12):
        x = 0.55 + i * 6.23
        add_card(s12, x, 1.55, 6.0, 3.35, fill_rgb=CARD_BG, border_rgb=BORDER_DIM, accent_top_rgb=col)
        add_text_block(s12, x + 0.2, 1.72, 5.6, 0.4, [
            (t_head, 11, col, True, FONT_MONO),
        ])
        add_text_block(s12, x + 0.2, 2.18, 5.6, 2.55, lines, line_spacing=1.25)

    # Bottom: Live Demo Banner
    add_card(s12, 0.55, 5.12, 12.23, 1.78, fill_rgb=CARD_ALT, border_rgb=ORANGE, accent_top_rgb=ORANGE)
    add_text_block(s12, 0.85, 5.28, 11.6, 1.5, [
        ("⚡ TIME FOR THE LIVE FACTORY DEMO!   →   http://localhost:8501", 19, ORANGE, True, FONT_MAIN),
        ("Watch Tab 6 (Live AI Digital Twin): Step (+1), Batch (+10), Fast (+25), Tool Wear Cliff, Anomaly Watchdog & Closed-Loop Feed Modulation.", 12.5, WHITE, False, FONT_MAIN),
        ("GitHub: https://github.com/ayush9085/ML-PBL   •   Thank you! Questions welcome.", 11.5, CYAN, True, FONT_MONO),
    ], align=PP_ALIGN.CENTER, line_spacing=1.35)

    set_notes(s12, "Transition directly to the browser window at http://localhost:8501 -> Tab 6 (Live AI Digital Twin), click Batch (+10) a few times to show tool wear rising, watch the AI controller step in to throttle feed rate, and invite Q&A.")

    prs.save(str(OUT_PATH))
    print(f"Saved {len(prs.slides)} slides to: {OUT_PATH}")


if __name__ == "__main__":
    build_deck()
