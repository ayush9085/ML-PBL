"""Build a clear, story-driven, jargon-light 11-slide capstone PowerPoint deck."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN


# ==============================================================================
# Theme Palette (Clean Industrial Dark Slate — High Contrast, Zero Clutter)
# ==============================================================================
BG_DARK = RGBColor(0x0D, 0x13, 0x22)
CARD_BG = RGBColor(0x14, 0x1D, 0x33)
CARD_SOFT = RGBColor(0x19, 0x24, 0x3E)
BORDER_DIM = RGBColor(0x28, 0x37, 0x57)

ORANGE = RGBColor(0xF9, 0x73, 0x16)
CYAN = RGBColor(0x38, 0xBD, 0xF8)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
VIOLET = RGBColor(0xA8, 0x55, 0xF7)
CORAL = RGBColor(0xEF, 0x44, 0x44)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)

WHITE = RGBColor(0xF8, 0xFA, 0xFC)
SLATE = RGBColor(0xAD, 0xBC, 0xD0)
MUTED = RGBColor(0x64, 0x74, 0x8B)
PURE_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_UI = "Avenir Next"
FONT_MONO = "Menlo"

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "results" / "figures"
OUT_PPTX = Path(__file__).resolve().parent / "Manufacturing_Process_Intelligence_Deck.pptx"


def new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def make_slide(prs: Presentation, num: int, total: int, kicker: str, title: str, lead: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG_DARK

    # Thin top orange ribbon
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ORANGE
    bar.line.fill.background()

    if num > 1:
        ktb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(9.0), Inches(0.3))
        ktf = ktb.text_frame
        ktf.margin_left = ktf.margin_top = ktf.margin_bottom = 0
        kp = ktf.paragraphs[0]
        kr = kp.add_run()
        kr.text = kicker.upper()
        kr.font.name = FONT_MONO
        kr.font.size = Pt(10.5)
        kr.font.bold = True
        kr.font.color.rgb = ORANGE

        ttb = slide.shapes.add_textbox(Inches(0.65), Inches(0.56), Inches(12.0), Inches(0.55))
        ttf = ttb.text_frame
        ttf.word_wrap = True
        ttf.margin_left = ttf.margin_top = ttf.margin_bottom = 0
        tp = ttf.paragraphs[0]
        tr = tp.add_run()
        tr.text = title
        tr.font.name = FONT_UI
        tr.font.size = Pt(25)
        tr.font.bold = True
        tr.font.color.rgb = WHITE

        if lead:
            ltb = slide.shapes.add_textbox(Inches(0.65), Inches(1.10), Inches(12.0), Inches(0.38))
            ltf = ltb.text_frame
            ltf.word_wrap = True
            ltf.margin_left = ltf.margin_top = ltf.margin_bottom = 0
            lp = ltf.paragraphs[0]
            lr = lp.add_run()
            lr.text = lead
            lr.font.name = FONT_UI
            lr.font.size = Pt(13.5)
            lr.font.color.rgb = SLATE

        ftb = slide.shapes.add_textbox(Inches(0.65), Inches(7.10), Inches(9.5), Inches(0.26))
        fp = ftb.text_frame.paragraphs[0]
        fr = fp.add_run()
        fr.text = "Manufacturing Process Intelligence  •  Ayush Pandey  •  CiP-DMD + Closed-Loop Digital Twin"
        fr.font.name = FONT_UI
        fr.font.size = Pt(10)
        fr.font.color.rgb = MUTED

        ntb = slide.shapes.add_textbox(Inches(11.5), Inches(7.10), Inches(1.18), Inches(0.26))
        np_ = ntb.text_frame.paragraphs[0]
        np_.alignment = PP_ALIGN.RIGHT
        nr = np_.add_run()
        nr.text = f"{num} / {total}"
        nr.font.name = FONT_MONO
        nr.font.size = Pt(10.5)
        nr.font.bold = True
        nr.font.color.rgb = CYAN

    return slide


def card(slide, x: float, y: float, w: float, h: float,
         bg=CARD_BG, border=BORDER_DIM, top_accent=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = border
    sh.line.width = Pt(1.25)
    if top_accent is not None:
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.14), Inches(y), Inches(w - 0.28), Inches(0.05))
        strip.fill.solid()
        strip.fill.fore_color.rgb = top_accent
        strip.line.fill.background()
    return sh


def txt(slide, x: float, y: float, w: float, h: float,
        paras: list[tuple[str, float, RGBColor, bool, str]],
        align=PP_ALIGN.LEFT, spacing=1.22, space_after=6):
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


def rich_para(slide, x: float, y: float, w: float, h: float,
              items: list[list[tuple[str, float, RGBColor, bool, str]]],
              spacing=1.24, space_after=8):
    """Add paragraphs with mixed bold/colored inline runs."""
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


def figure_box(slide, path: Path, x: float, y: float, max_w: float, max_h: float, caption: str = "", trim_white: bool = False):
    img_to_use = path
    with Image.open(path) as im:
        if trim_white:
            rgb = im.convert("RGB")
            bg = Image.new("RGB", rgb.size, (255, 255, 255))
            from PIL import ImageChops
            diff = ImageChops.difference(rgb, bg)
            bbox = diff.getbbox()
            if bbox:
                pad = 24
                crop_box = (
                    max(0, bbox[0] - pad),
                    max(0, bbox[1] - pad),
                    min(im.width, bbox[2] + pad),
                    min(im.height, bbox[3] + pad),
                )
                cropped = im.crop(crop_box)
                tmp_path = Path("/tmp") / f"trimmed_{path.name}"
                cropped.save(tmp_path)
                img_to_use = tmp_path
                iw, ih = cropped.size
            else:
                iw, ih = im.size
        else:
            iw, ih = im.size
    ratio = iw / ih
    frame_h = max_h - (0.30 if caption else 0.0)
    w = max_w - 0.16
    h = w / ratio
    if h > frame_h - 0.16:
        h = frame_h - 0.16
        w = h * ratio

    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(max_w), Inches(frame_h))
    frame.adjustments[0] = 0.03
    frame.fill.solid()
    frame.fill.fore_color.rgb = PURE_WHITE
    frame.line.color.rgb = BORDER_DIM
    frame.line.width = Pt(1.2)

    slide.shapes.add_picture(
        str(img_to_use),
        Inches(x + (max_w - w) / 2.0),
        Inches(y + (frame_h - h) / 2.0),
        Inches(w),
        Inches(h),
    )
    if caption:
        txt(slide, x, y + frame_h + 0.04, max_w, 0.26, [(caption, 10, SLATE, False, FONT_UI)], align=PP_ALIGN.CENTER, space_after=0)


def build():
    prs = new_deck()
    N = 11

    # ==========================================================================
    # SLIDE 1: Clean Title Slide
    # ==========================================================================
    s1 = make_slide(prs, 1, N, "", "")
    card(s1, 0.75, 0.85, 11.83, 5.80, bg=CARD_BG, border=BORDER_DIM, top_accent=ORANGE)

    txt(s1, 1.25, 1.30, 10.8, 0.4, [
        ("MACHINE LEARNING CAPSTONE  •  SMART MANUFACTURING", 11.5, ORANGE, True, FONT_MONO),
    ])

    txt(s1, 1.25, 1.85, 10.8, 1.8, [
        ("Stop Guessing, Start Fixing.", 40, CYAN, True, FONT_UI),
        ("Making CNC Factory AI Honest, Causal, and Self-Correcting.", 27, WHITE, True, FONT_UI),
    ], spacing=1.15, space_after=8)

    txt(s1, 1.25, 3.85, 10.8, 1.1, [
        ("How we turned passive manufacturing sensors into a closed-loop digital twin that rescues bad parts before they hit the scrap bin.", 15.5, SLATE, False, FONT_UI),
    ], spacing=1.35)

    card(s1, 1.25, 5.15, 10.83, 0.95, bg=CARD_SOFT, border=BORDER_DIM)
    txt(s1, 1.50, 5.38, 10.3, 0.55, [
        ("By Ayush Pandey   |   Dataset: TU Darmstadt CiP-DMD (847 Cylinders)   |   Live Demo: localhost:8501", 13.5, WHITE, True, FONT_UI),
    ], align=PP_ALIGN.CENTER)

    # ==========================================================================
    # SLIDE 2: Problem Statement ("Imagine you run a CNC factory...")
    # ==========================================================================
    s2 = make_slide(
        prs, 2, N,
        "1. THE PROBLEM",
        "Imagine you run a factory making 500 metal cylinders...",
        "Everything starts smoothly at 9 AM. By 2 PM, you've accidentally made 345 pieces of expensive scrap."
    )

    card(s2, 0.65, 1.62, 12.03, 1.48, bg=CARD_SOFT, border=ORANGE)
    rich_para(s2, 0.90, 1.78, 11.5, 1.2, [[
        ("Here's what actually happens on the shop floor: ", 15, ORANGE, True, FONT_UI),
        ("Cylinder #1 comes off the CNC mill looking shiny and perfect. You walk away. Over the next 4 hours, the cutting tool slowly wears down. Chatter starts. Heat builds up. ", 15, WHITE, False, FONT_UI),
        ("So you install a standard Machine Learning model to watch the sensors — and it fails in three frustrating ways:", 15, WHITE, True, FONT_UI),
    ]], spacing=1.28)

    traps = [
        ("1. False Confidence", CORAL,
         "The model says: \"Quality = 84.5%, ship it!\"\n\nIt gives ONE number with zero warning about how uncertain it is. If the real quality is 81.2%, that part fails inspection."),
        ("2. Blaming the Thermometer", AMBER,
         "Feature importance (SHAP) screams: \"Cutting temperature caused the bad part!\"\n\nGreat — except you can't type \"set temperature = 40°C\" into a CNC machine. Temperature is a symptom, not a knob!"),
        ("3. Watching the Crash", VIOLET,
         "Standard dashboards only predict quality AFTER the part is cut.\n\nIn our 500-cylinder test, an unmanaged machine keeps running the same speed and crashes to 30.4% yield."),
    ]
    for i, (head, col, body) in enumerate(traps):
        x = 0.65 + i * 4.10
        card(s2, x, 3.35, 3.83, 3.45, bg=CARD_BG, border=BORDER_DIM, top_accent=col)
        txt(s2, x + 0.22, 3.56, 3.39, 0.45, [(head, 16.5, col, True, FONT_UI)])
        txt(s2, x + 0.22, 4.10, 3.39, 2.50, [(body, 13, WHITE, False, FONT_UI)], spacing=1.25)

    # ==========================================================================
    # SLIDE 3: Our Solution (Plain-English Fix to Every Trap)
    # ==========================================================================
    s3 = make_slide(
        prs, 3, N,
        "2. THE SOLUTION",
        "So we built a CNC autopilot that actually understands cause & risk",
        "Three practical upgrades that turn passive quality scores into automatic machine fixes."
    )

    fixes = [
        ("TRAP 1  ➜  HONEST SAFETY MARGINS", "Split-Conformal Prediction", VIOLET,
         "Instead of guessing \"81.8%\", our model says: \"81.8%, and I'm 90% sure the real score is between 79.4% and 83.9%.\"\n\nBecause 79.4% is below the 82% pass cutoff, the system flags it BEFORE shipping."),
        ("TRAP 2  ➜  FIND THE REAL KNOB", "Causal Inference (DoWhy)", CYAN,
         "We build a cause-and-effect map separating symptoms (cutting heat) from real machine dials (Feed Rate & Spindle RPM).\n\nNow the AI knows slowing down feed rate is what actually saves a worn cut."),
        ("TRAP 3  ➜  FIX THE NEXT PART LIVE", "Closed-Loop Digital Twin", EMERALD,
         "Before Cylinder N+1 starts cutting, an optimizer computes safer RPM & feed settings inside CNC limits — and swaps worn tools on time.\n\n500-part yield jumps from 30.4% to 72.1%!"),
    ]
    for i, (tag_f, title_f, col, desc_f) in enumerate(fixes):
        x = 0.65 + i * 4.10
        card(s3, x, 1.62, 3.83, 3.75, bg=CARD_BG, border=col, top_accent=col)
        txt(s3, x + 0.22, 1.82, 3.39, 0.75, [
            (tag_f, 10, col, True, FONT_MONO),
            (title_f, 17, WHITE, True, FONT_UI),
        ], spacing=1.15)
        txt(s3, x + 0.22, 2.70, 3.39, 2.45, [(desc_f, 13, WHITE, False, FONT_UI)], spacing=1.26)

    card(s3, 0.65, 5.62, 12.03, 1.18, bg=CARD_SOFT, border=EMERALD)
    rich_para(s3, 0.90, 5.95, 11.5, 0.65, [[
        ("Bottom Line Over 500 Cylinders:  ", 15, EMERALD, True, FONT_UI),
        ("Yield improves by +41.67%   •   Scrap drops by -41.80%   •   Electricity usage drops by 24.2% (66.8 → 50.6 kWh).", 15, WHITE, True, FONT_UI),
    ]])

    # ==========================================================================
    # SLIDE 4: The Dataset (CiP-DMD Explained Simply)
    # ==========================================================================
    s4 = make_slide(
        prs, 4, N,
        "3. THE DATASET",
        "The Data: 847 Real Pneumatic Cylinders from TU Darmstadt",
        "CiP-DMD (Center for Industrial Productivity) records every sensor reading from raw metal bar to final inspection."
    )

    stations = [
        ("1. CNC Milling", "Feed Rate (mm/min)\nSpindle Speed (RPM)\nCutting Temp (°C)", ORANGE),
        ("2. CNC Turning", "Turning Force\nSpindle Load\nVibration / Chatter", CYAN),
        ("3. Drilling", "Drill Thrust Force\nTool Wear Index (0–1)\nAmbient Temp (°C)", VIOLET),
        ("4. CMM Quality Check", "Final Quality Score (0–100)\nPass Cutoff ≥ 82.0%\n847 Total Parts", EMERALD),
    ]
    for i, (st_h, st_b, col) in enumerate(stations):
        x = 0.65 + i * 3.08
        card(s4, x, 1.62, 2.80, 1.85, bg=CARD_BG, border=col, top_accent=col)
        txt(s4, x + 0.18, 1.80, 2.44, 1.5, [
            (st_h, 14, col, True, FONT_UI),
            (st_b, 12, WHITE, False, FONT_UI),
        ], spacing=1.28)
        if i < 3:
            txt(s4, x + 2.81, 2.25, 0.26, 0.4, [("→", 20, SLATE, True, FONT_UI)], align=PP_ALIGN.CENTER)

    card(s4, 0.65, 3.72, 5.85, 3.10, bg=CARD_BG, border=BORDER_DIM, top_accent=CYAN)
    txt(s4, 0.88, 3.90, 5.4, 0.45, [("How We Split the 847 Parts (Zero Cheating)", 15.5, CYAN, True, FONT_UI)])
    rich_para(s4, 0.88, 4.42, 5.4, 2.25, [
        [("• 60% Train (508 parts): ", 13, EMERALD, True, FONT_UI), ("Teaches the ML models how sensors map to quality.", 13, WHITE, False, FONT_UI)],
        [("• 20% Calibrate (169 parts): ", 13, VIOLET, True, FONT_UI), ("Never seen during training! Used purely to measure real prediction errors and size our 90% safety margin.", 13, WHITE, False, FONT_UI)],
        [("• 20% Test (170 parts): ", 13, ORANGE, True, FONT_UI), ("Locked away until the very end to test final accuracy, coverage, and part rescues.", 13, WHITE, False, FONT_UI)],
    ], spacing=1.22, space_after=8)

    card(s4, 6.78, 3.72, 5.90, 3.10, bg=CARD_BG, border=BORDER_DIM, top_accent=AMBER)
    txt(s4, 7.01, 3.90, 5.45, 0.42, [("Why That Middle 20% Matters", 15.5, AMBER, True, FONT_UI)])
    txt(s4, 7.01, 4.38, 5.45, 2.30, [
        ("At first, we calibrated our error bars on rows the model had already trained on. Because it memorized its own training set, the error bars were way too narrow — test coverage crashed to 38.8% instead of 90%!\n\nSwitching to a strict unseen 20% calibration split immediately fixed coverage to 88.82% (89.41% in ablation).", 12.5, WHITE, False, FONT_UI),
    ], spacing=1.22)

    # ==========================================================================
    # SLIDE 5: The Pipeline (How One Cylinder Flows Through)
    # ==========================================================================
    s5 = make_slide(
        prs, 5, N,
        "4. THE PIPELINE",
        "How One Cylinder Moves Through Our System",
        "From raw CNC sensor telemetry to a self-correcting machine command in five clear steps."
    )

    figure_box(
        s5, FIG_DIR / "00_system_architecture_diagram.png",
        0.65, 1.58, 12.03, 3.32,
        "",
        trim_white=True,
    )

    steps = [
        ("1. Physics Math", "Compute cutting energy, heat×vibration & tool stress.", CYAN),
        ("2. Stacking ML", "Combine 3 tree models + Ridge for R² = 0.9657.", EMERALD),
        ("3. Safety Range", "Add ±2.06 conformal error cushion (90% target).", VIOLET),
        ("4. Causal Check", "DoWhy proves Feed Rate is the real dial (not heat!).", AMBER),
        ("5. Tune Next Cut", "L-BFGS-B adjusts RPM & feed before part N+1.", ORANGE),
    ]
    for i, (st_t, st_d, col) in enumerate(steps):
        x = 0.65 + i * 2.44
        card(s5, x, 5.08, 2.26, 1.78, bg=CARD_BG, border=BORDER_DIM, top_accent=col)
        txt(s5, x + 0.14, 5.24, 1.98, 1.45, [
            (st_t, 13.5, col, True, FONT_UI),
            (st_d, 11.5, WHITE, False, FONT_UI),
        ], spacing=1.22)

    # ==========================================================================
    # SLIDE 6: Technicality #1 — Prediction + Conformal Safety Margin
    # ==========================================================================
    s6 = make_slide(
        prs, 6, N,
        "5. TECHNICAL DETAILS: PREDICT & CERTIFY",
        "How We Predict Quality — And Know When Not to Trust It",
        "A Stacking Super Learner predicts the score; Split-Conformal math builds the 90% safety range."
    )

    card(s6, 0.65, 1.60, 5.25, 5.25, bg=CARD_BG, border=BORDER_DIM, top_accent=VIOLET)
    txt(s6, 0.88, 1.78, 4.8, 0.4, [("HOW IT WORKS (WITH A REAL PART)", 11, VIOLET, True, FONT_MONO)])
    rich_para(s6, 0.88, 2.22, 4.8, 4.45, [
        [("1. Stacking Super Learner:\n", 13.5, EMERALD, True, FONT_UI),
         ("Blends Random Forest, Extra Trees & Gradient Boosting via a Ridge meta-learner. Holdout R² = 0.9657, RMSE = 1.2562 (5-fold CV: 0.9668 ± 0.0057).", 12, WHITE, False, FONT_UI)],
        [("2. Worked Example — Part CYL_0542:\n", 13.5, AMBER, True, FONT_UI),
         ("Model predicts 81.80%. From 169 unseen calibration parts, the 90th-percentile error is ±2.06 pts → Safety Interval = [79.40%, 83.93%]. Since 82.0% is the scrap line, we know this cut is risky!", 12, WHITE, False, FONT_UI)],
        [("3. Bonus Drift Alarm (Tool Wear > 0.65):\n", 13.5, CYAN, True, FONT_UI),
         ("When tools wear past 0.65, adaptive intervals widen +12.4% (5.41 → 6.09 pts) and hit 95.08% coverage — warning us automatically!", 12, WHITE, False, FONT_UI)],
    ], spacing=1.20, space_after=10)

    figure_box(
        s6, FIG_DIR / "06_actual_vs_predicted_and_residuals.png",
        6.15, 1.60, 6.53, 2.55,
        "Ablation Split: Actual vs. Predicted (R² = 0.9573); Holdout Benchmark R² = 0.9657, MAE = 0.98"
    )
    figure_box(
        s6, FIG_DIR / "07_conformal_calibration_curve.png",
        6.15, 4.30, 6.53, 2.55,
        "Calibration Curve: 80% → 74.7%, 85% → 80.6%, 90% → 89.4%, 95% → 95.3% (Holdout 90% = 88.82%)"
    )

    # ==========================================================================
    # SLIDE 7: Technicality #2 — Correlation Trap (SHAP vs DoWhy)
    # ==========================================================================
    s7 = make_slide(
        prs, 7, N,
        "6. TECHNICAL DETAILS: CAUSAL DETECTIVE WORK",
        "Don't Cool the Thermometer! (SHAP vs. DoWhy Causal Graph)",
        "If someone has a fever, putting ice on the thermometer won't cure them. Same thing happens in a CNC mill."
    )

    figure_box(
        s7, FIG_DIR / "03_shap_vs_causal_correlation_trap.png",
        0.65, 1.62, 6.65, 3.25,
        "TreeExplainer SHAP says Cutting Temp (1.118) is 3.8× more important than Feed Rate (0.297)!"
    )

    card(s7, 0.65, 5.02, 6.65, 1.80, bg=CARD_SOFT, border=CYAN)
    rich_para(s7, 0.88, 5.18, 6.2, 1.5, [
        [("What Double ML (CATE) Also Proved:\n", 13.5, CYAN, True, FONT_UI),
         ("High feed rate hurts 4.5× more when the tool is worn!\n", 13, WHITE, True, FONT_UI),
         ("• Fresh tool (W < 0.25): -0.012 quality pts per mm/min  (fast cuts are fine!)\n• Worn tool (W > 0.70): -0.054 quality pts per mm/min  (slow down!)", 12, SLATE, False, FONT_UI)],
    ], spacing=1.22)

    card(s7, 7.55, 1.62, 5.13, 5.20, bg=CARD_BG, border=BORDER_DIM, top_accent=ORANGE)
    txt(s7, 7.78, 1.80, 4.68, 0.45, [("WHY SHAP FOOLS ENGINEERS", 12, ORANGE, True, FONT_MONO)])
    rich_para(s7, 7.78, 2.30, 4.68, 4.35, [
        [("What SHAP sees:\n", 13.5, CORAL, True, FONT_UI),
         ("Hot parts usually have bad surface finish, so SHAP puts Cutting Temperature near the top (1.118). But temperature is just a middleman caused by friction!", 12, WHITE, False, FONT_UI)],
        [("What DoWhy does:\n", 13.5, EMERALD, True, FONT_UI),
         ("Using Pearl's Backdoor Adjustment (controlling for Tool Wear & Room Temp), DoWhy estimates the true effect of changing Feed Rate: -0.03215 quality points per mm/min.", 12, WHITE, False, FONT_UI)],
        [("How we proved it's not luck (Refutation):\n", 13.5, VIOLET, True, FONT_UI),
         ("• Random Common Cause test: p = 1.000 (unchanged)\n• Fake Placebo treatment test: effect = 0.0002 (p = 0.98)", 12, WHITE, False, FONT_UI)],
    ], spacing=1.22, space_after=10)

    # ==========================================================================
    # SLIDE 8: Technicality #3 — Rescues + Closed-Loop Digital Twin
    # ==========================================================================
    s8 = make_slide(
        prs, 8, N,
        "7. TECHNICAL DETAILS: OPTIMIZER & DIGITAL TWIN",
        "Saving Real Cylinders + Running a 500-Part Factory",
        "L-BFGS-B tunes CNC feed & RPM within safe hardware limits, paired with an anomaly watchdog."
    )

    card(s8, 0.65, 1.60, 5.55, 3.60, bg=CARD_BG, border=BORDER_DIM, top_accent=EMERALD)
    txt(s8, 0.86, 1.76, 5.1, 0.38, [("REAL PARTS RESCUED FROM HOLDOUT TEST", 11, EMERALD, True, FONT_MONO)])
    rescues = [
        ("CYL_0542 (Mid-Wear 0.55) — SAVED FROM SCRAP!",
         "Feed 197.8 → 168.0 mm/min  |  3,081 → 2,900 RPM\nQuality: 81.80% → 82.73% (+0.93%, crosses 82% Pass!)", AMBER),
        ("CYL_0014 (Worn Tool 0.79) — EMERGENCY SLOWDOWN",
         "Feed 209.5 → 160.0 mm/min  |  3,157 → 2,900 RPM\nQuality: 72.97% → 74.53% (+1.56% recovery)", CORAL),
        ("CYL_0188 (Fresh Tool 0.135) — SAFE SPEED BOOST",
         "Feed 185.9 → 196.0 mm/min  |  3,196 → 3,300 RPM\nQuality: 90.45% → 90.65% (+0.21% AND faster cycle!)", CYAN),
    ]
    for idx, (r_t, r_b, col) in enumerate(rescues):
        y = 2.22 + idx * 0.96
        card(s8, 0.86, y, 5.13, 0.84, bg=CARD_SOFT, border=col)
        txt(s8, 1.00, y + 0.08, 4.86, 0.70, [
            (r_t, 10.5, col, True, FONT_UI),
            (r_b, 10.5, WHITE, False, FONT_UI),
        ], spacing=1.18, space_after=2)

    card(s8, 0.65, 5.36, 5.55, 1.48, bg=CARD_BG, border=BORDER_DIM, top_accent=CYAN)
    rich_para(s8, 0.86, 5.52, 5.13, 1.2, [[
        ("In-Process Anomaly Watchdog:\n", 13, CYAN, True, FONT_UI),
        ("Standard Isolation Forest struggled (0.5841 AUROC, 70.4% missed faults). Our Calibrated 4-Model Ensemble hits ", 11.8, WHITE, False, FONT_UI),
        ("0.9878 AUROC, 0.9649 F1, and only 2.14% false alarms.", 11.8, EMERALD, True, FONT_UI),
    ]], spacing=1.22)

    figure_box(
        s8, FIG_DIR / "09_digital_twin_baseline_vs_ai_experiment.png",
        6.42, 1.60, 6.26, 5.24,
        "500-Part Simulation (3 Seeds): Baseline drops to 30.4% yield; AI Twin holds 72.07% (+41.67% gain) & saves 24.2% energy!"
    )

    # ==========================================================================
    # SLIDE 9: Paper Comparison
    # ==========================================================================
    s9 = make_slide(
        prs, 9, N,
        "8. COMPARISON WITH RESEARCH PAPERS",
        "How We Stack Up Against Existing Manufacturing Studies",
        "Direct comparison on predictive accuracy, uncertainty guarantees, causal validity, and closed-loop control."
    )

    cols_x = [0.65, 3.25, 5.65, 7.80, 10.05]
    cols_w = [2.48, 2.28, 2.03, 2.13, 2.63]
    hdrs = ["Study", "What They Used", "Accuracy", "Safety Bounds", "Causal & Control"]
    for cx, cw, h in zip(cols_x, cols_w, hdrs):
        card(s9, cx, 1.62, cw, 0.50, bg=CARD_SOFT, border=ORANGE)
        txt(s9, cx + 0.10, 1.72, cw - 0.20, 0.34, [(h, 11, ORANGE, True, FONT_MONO)])

    papers = [
        ("Jourdan et al. (2023)\nProcedia CIRP (CiP-DMD)", "RF / SVR / MLP on\nraw CNC signals", "R² ≈ 0.88–0.92\nRMSE ≈ 1.75–2.10", "None\n(Point guesses)", "Open-loop only;\nno causal graph", SLATE),
        ("Biesinger et al. (2022)\nJ. Manuf. Systems", "Gradient Boosting &\nXGBoost", "R² ≈ 0.938–0.945\nRMSE ≈ 1.52–1.68", "None\n(Point guesses)", "SHAP / MDI only\n(Correlation trap!)", SLATE),
        ("Uddin et al. (2023)\nPMLR / IEEE TII", "Inductive Conformal\nwrapper", "Task-specific\ncalibration focus", "~87.5%–91.2%\n(No drift check)", "Passive monitor;\nno optimizer", CYAN),
        ("Wang et al. (2023) &\nTao et al. (2022)", "SCM root cause &\nPID digital twins", "Heuristic\nsurrogates", "Uncalibrated\nbounds", "Offline RCA or\nunconstrained PID", VIOLET),
        ("Our Project (2026)\nAyush Pandey", "Physics + 5-Tier\nStacking Ensemble", "R² = 0.9657\nRMSE = 1.2562", "88.82% (90%)\n+12.4% drift alert", "DoWhy + L-BFGS-B\n+41.67% Yield Twin", EMERALD),
    ]
    for idx, (c1, c2, c3, c4, c5, accent) in enumerate(papers):
        y = 2.22 + idx * 0.92
        mine = (idx == 4)
        bg_c = RGBColor(0x10, 0x2B, 0x24) if mine else CARD_BG
        bd_c = EMERALD if mine else BORDER_DIM
        for cx, cw, val in zip(cols_x, cols_w, [c1, c2, c3, c4, c5]):
            card(s9, cx, y, cw, 0.82, bg=bg_c, border=bd_c)
            txt(s9, cx + 0.10, y + 0.10, cw - 0.20, 0.65, [
                (val, 10.5 if not mine else 11, accent if (cx == cols_x[0] or mine) else WHITE, mine, FONT_UI),
            ], spacing=1.18, space_after=0)

    # ==========================================================================
    # SLIDE 10: Our Novelty (Why This Project Is Original)
    # ==========================================================================
    s10 = make_slide(
        prs, 10, N,
        "9. NOVELTY & CONTRIBUTIONS",
        "What's Actually New Here?",
        "Most projects stop at R². Here are the three original contributions we built and proved."
    )

    novs = [
        ("01", "Proving & Fixing SHAP's\nCorrelation Trap", CYAN,
         "We didn't just run SHAP and call it 'explainable AI.' We paired TreeExplainer SHAP with DoWhy backdoor adjustment and Double ML to prove cutting heat (1.118) is a trap — while Feed Rate (-0.03215) is the true causal lever."),
        ("02", "Error Bars That Act as\nan Early Drift Alarm", VIOLET,
         "We fixed conformal data leakage (38.8% → 88.82% coverage) with a clean 3-way split, and showed adaptive conformal intervals expand +12.4% past tool wear W > 0.65 — alerting operators automatically without retraining."),
        ("03", "Closing the Loop Inside\na Verified Digital Twin", EMERALD,
         "Instead of an open-loop dashboard, we wired L-BFGS-B optimization + a 0.9878-AUROC anomaly watchdog into a cylinder-by-cylinder CNC factory — verified by 15 automated tests and +41.67% yield gain."),
    ]
    for i, (num_s, n_title, col, n_body) in enumerate(novs):
        x = 0.65 + i * 4.10
        card(s10, x, 1.68, 3.83, 4.95, bg=CARD_BG, border=col, top_accent=col)
        txt(s10, x + 0.24, 1.90, 3.35, 1.45, [
            (num_s, 30, col, True, FONT_MONO),
            (n_title, 18, WHITE, True, FONT_UI),
        ], spacing=1.15)
        txt(s10, x + 0.24, 3.60, 3.35, 2.85, [(n_body, 13, SLATE, False, FONT_UI)], spacing=1.28)

    # ==========================================================================
    # SLIDE 11: Honest Limits & Live Demo
    # ==========================================================================
    s11 = make_slide(
        prs, 11, N,
        "10. LIMITATIONS & LIVE DEMO",
        "What Still Needs Work — And Let's Run the Factory Live!",
        "Honest engineering caveats followed by a real-time walkthrough on our SCADA dashboard."
    )

    card(s11, 0.65, 1.65, 5.85, 3.25, bg=CARD_BG, border=BORDER_DIM, top_accent=AMBER)
    txt(s11, 0.88, 1.82, 5.4, 0.36, [("HONEST ENGINEERING LIMITATIONS", 11.5, AMBER, True, FONT_MONO)])
    rich_para(s11, 0.88, 2.24, 5.4, 2.50, [
        [("• Gradual vs. Sudden Shift: ", 12.2, WHITE, True, FONT_UI),
         ("Split-conformal assumes steady shift; sudden collisions need Adaptive Conformal Inference (ACI).", 12.2, SLATE, False, FONT_UI)],
        [("• Unmeasured Metal Quality: ", 12.2, WHITE, True, FONT_UI),
         ("Raw alloy hardness varies by supplier batch; Instrumental Variables can handle that next.", 12.2, SLATE, False, FONT_UI)],
        [("• Simulator → Real CNC: ", 12.2, WHITE, True, FONT_UI),
         ("Digital twin runs on calibrated CiP-DMD physics; factory rollout needs OPC-UA / PLC wiring.", 12.2, SLATE, False, FONT_UI)],
    ], spacing=1.18, space_after=6)

    card(s11, 6.78, 1.65, 5.90, 3.25, bg=CARD_BG, border=BORDER_DIM, top_accent=EMERALD)
    txt(s11, 7.01, 1.85, 5.45, 0.4, [("PROJECT VERIFICATION SUMMARY", 11.5, EMERALD, True, FONT_MONO)])
    rich_para(s11, 7.01, 2.32, 5.45, 2.4, [
        [("• 8 / 8 Jupyter Notebooks: ", 13, WHITE, True, FONT_UI), ("Executed top-to-bottom with saved outputs.", 13, SLATE, False, FONT_UI)],
        [("• verify_pipeline.py: ", 13, WHITE, True, FONT_UI), ("5 / 5 core ML, UQ, causal & optimizer checks passed.", 13, SLATE, False, FONT_UI)],
        [("• verify_digital_twin.py: ", 13, WHITE, True, FONT_UI), ("15 / 15 closed-loop factory invariants passed.", 13, SLATE, False, FONT_UI)],
    ], spacing=1.25, space_after=10)

    card(s11, 0.65, 5.15, 12.03, 1.68, bg=CARD_SOFT, border=ORANGE, top_accent=ORANGE)
    txt(s11, 0.90, 5.34, 11.5, 1.35, [
        ("LIVE DEMO  →  http://localhost:8501  (Tab 6: Live AI Digital Twin)", 20, ORANGE, True, FONT_UI),
        ("Watch cylinders get machined one by one, see tool wear climb past 0.65, and watch the AI rescue part N+1 in real time!", 14, WHITE, False, FONT_UI),
        ("Code & Paper: https://github.com/ayush9085/ML-PBL", 12, CYAN, True, FONT_MONO),
    ], align=PP_ALIGN.CENTER, spacing=1.30, space_after=4)

    prs.save(str(OUT_PPTX))
    print(f"Built clean 11-slide story deck: {OUT_PPTX}")


if __name__ == "__main__":
    build()
