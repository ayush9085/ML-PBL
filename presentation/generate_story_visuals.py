"""Generate crisp, story-driven visual diagrams for the rebuilt slide deck."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ASSET_DIR = Path(__file__).resolve().parent / "assets"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0D1322"
CARD = "#141C30"
CARD_ALT = "#1A243D"
BORDER = "#2B3B5E"
CYAN = "#38BDF8"
PURPLE = "#A855F7"
ORANGE = "#F97316"
GREEN = "#10B981"
RED = "#EF4444"
AMBER = "#F59E0B"
WHITE = "#F8FAFC"
SLATE = "#ADBBD0"


def _rounded_box(ax, x, y, w, h, fc=CARD, ec=BORDER, lw=1.8, r=0.18, zorder=2):
    patch = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def make_4stage_factory():
    """Slide 4: Clean 4-stage CNC machining story diagram without spreadsheet walls."""
    fig, ax = plt.subplots(figsize=(12.2, 4.2), dpi=220)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    stations = [
        ("STAGE 1", "CNC Milling", "Shapes body faces\nTracks feed, RPM,\nheat & vibration", CYAN, "mill"),
        ("STAGE 2", "CNC Turning", "Turns outer barrel\nTracks lathe speed,\nfeed & chatter", CYAN, "turn"),
        ("STAGE 3", "Precision Drilling", "Bores air ports\nTracks thrust force\n& spindle torque", ORANGE, "drill"),
        ("STAGE 4", "Assembly & QA", "Press-fits cylinder\nOutputs final quality\nscore (pass >= 82)", GREEN, "assy"),
    ]

    xs = [0.25, 3.25, 6.25, 9.25]
    bw, bh = 2.65, 3.25
    by = 0.55

    for idx, ((st_tag, title, desc, col, kind), x) in enumerate(zip(stations, xs)):
        _rounded_box(ax, x, by, bw, bh, fc=CARD, ec=col, lw=2.0)
        # Top color header bar
        _rounded_box(ax, x + 0.16, by + bh - 0.52, bw - 0.32, 0.36, fc=CARD_ALT, ec=col, lw=1.0, r=0.10, zorder=3)
        ax.text(x + bw / 2, by + bh - 0.34, st_tag, color=col, fontsize=11, fontweight="bold",
                ha="center", va="center", family="monospace", zorder=4)

        # Simple geometric CNC silhouette icon in middle
        cx, cy = x + bw / 2, by + 2.05
        if kind == "mill":
            ax.add_patch(patches.Rectangle((cx - 0.45, cy - 0.35), 0.90, 0.25, fc="#334155", ec=col, lw=1.4, zorder=3))
            ax.add_patch(patches.Rectangle((cx - 0.10, cy - 0.08), 0.20, 0.48, fc=col, ec=WHITE, lw=1.0, zorder=4))
            ax.plot([cx - 0.32, cx + 0.32], [cy - 0.10, cy - 0.10], color=AMBER, lw=2.0, zorder=4)
        elif kind == "turn":
            ax.add_patch(patches.Circle((cx - 0.18, cy), 0.32, fc="#334155", ec=col, lw=1.8, zorder=3))
            ax.add_patch(patches.Rectangle((cx - 0.18, cy - 0.12), 0.60, 0.24, fc="#64748B", ec=WHITE, lw=1.0, zorder=4))
            ax.add_patch(patches.Polygon([[cx + 0.15, cy - 0.36], [cx + 0.35, cy - 0.14], [cx + 0.45, cy - 0.36]], fc=AMBER, zorder=5))
        elif kind == "drill":
            ax.add_patch(patches.Polygon([[cx - 0.14, cy + 0.42], [cx + 0.14, cy + 0.42], [cx, cy - 0.15]], fc=col, ec=WHITE, lw=1.0, zorder=4))
            ax.add_patch(patches.Rectangle((cx - 0.42, cy - 0.38), 0.84, 0.24, fc="#334155", ec=ORANGE, lw=1.4, zorder=3))
        else:
            ax.add_patch(patches.Rectangle((cx - 0.46, cy - 0.18), 0.92, 0.36, fc="#334155", ec=GREEN, lw=1.8, zorder=3))
            ax.add_patch(patches.Circle((cx + 0.28, cy + 0.26), 0.18, fc=GREEN, zorder=4))
            ax.text(cx + 0.28, cy + 0.26, "✓", color=BG, fontsize=11, fontweight="bold", ha="center", va="center", zorder=5)

        ax.text(x + bw / 2, by + 1.25, title, color=WHITE, fontsize=14.5, fontweight="bold",
                ha="center", va="center", zorder=4)
        ax.text(x + bw / 2, by + 0.58, desc, color=SLATE, fontsize=10.8,
                ha="center", va="center", linespacing=1.35, zorder=4)

        if idx < 3:
            ax.annotate("", xy=(xs[idx + 1] - 0.06, by + bh / 2), xytext=(x + bw + 0.06, by + bh / 2),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.45", color=SLATE, lw=2.2), zorder=5)

    # Bottom confounder banner
    _rounded_box(ax, 0.25, 0.06, 11.65, 0.36, fc=CARD_ALT, ec=AMBER, lw=1.2, r=0.10)
    ax.text(6.075, 0.24, "Hidden Thread Across All 4 Stations:  Progressive Tool Wear & Ambient Shop Temperature",
            color=AMBER, fontsize=11, fontweight="bold", ha="center", va="center")

    plt.tight_layout(pad=0.1)
    plt.savefig(ASSET_DIR / "diagram_4stage_factory.png", facecolor=BG, dpi=220)
    plt.close(fig)


def make_physics_and_split():
    """Slide 5: Clean visual showing Raw -> +Physics Clues -> Honest 3-Way Lock."""
    fig, ax = plt.subplots(figsize=(12.2, 4.4), dpi=220)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    # Top row: Feature Transformation story
    _rounded_box(ax, 0.25, 2.25, 3.20, 1.85, fc=CARD, ec=SLATE, lw=1.8)
    ax.text(1.85, 3.65, "RAW TELEMETRY", color=SLATE, fontsize=10.5, fontweight="bold", ha="center", family="monospace")
    ax.text(1.85, 3.05, "13 Machine Signals", color=WHITE, fontsize=16, fontweight="bold", ha="center")
    ax.text(1.85, 2.55, "(from 16 CSV columns:\nexcluding ID & target labels)", color=SLATE, fontsize=10.2, ha="center")

    ax.text(3.78, 3.18, "+", color=CYAN, fontsize=28, fontweight="bold", ha="center", va="center")

    _rounded_box(ax, 4.10, 2.25, 4.30, 1.85, fc=CARD, ec=CYAN, lw=2.0)
    ax.text(6.25, 3.65, "+7 DOMAIN PHYSICS CLUES", color=CYAN, fontsize=10.5, fontweight="bold", ha="center", family="monospace")
    ax.text(6.25, 2.95, "Cutting Power  •  Heat × Chatter\nTool Stress  •  Press-Fit Impedance\nKinematic Speed Ratios",
            color=WHITE, fontsize=11.5, ha="center", va="center", linespacing=1.4)

    ax.annotate("", xy=(8.95, 3.18), xytext=(8.48, 3.18),
                arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.45", color=GREEN, lw=2.5))

    _rounded_box(ax, 9.02, 2.25, 2.93, 1.85, fc=CARD_ALT, ec=GREEN, lw=2.2)
    ax.text(10.48, 3.65, "READY FOR AI", color=GREEN, fontsize=10.5, fontweight="bold", ha="center", family="monospace")
    ax.text(10.48, 3.02, "20 Clean Inputs", color=GREEN, fontsize=17.5, fontweight="bold", ha="center")
    ax.text(10.48, 2.52, "Physics + Sensor Fusion", color=WHITE, fontsize=10.8, ha="center")

    # Bottom row: Honest 3-Way Data Lock
    _rounded_box(ax, 0.25, 0.22, 11.70, 1.72, fc=CARD, ec=PURPLE, lw=1.8)
    ax.text(0.55, 1.62, "HONEST DATA LOCK:  Why We Never Measure Confidence on Training Rows",
            color=PURPLE, fontsize=11.5, fontweight="bold", ha="left", family="monospace")

    # Proportional bar
    bars = [
        (0.55, 6.45, "60% TRAIN FIT (508 parts)\nTeaches the model patterns", CYAN),
        (7.15, 2.25, "20% CAL LOCK (169)\nMeasures true error band", PURPLE),
        (9.55, 2.15, "20% FINAL TEST (170)\nUnseen exam", GREEN),
    ]
    for bx, bw, label, col in bars:
        _rounded_box(ax, bx, 0.42, bw, 0.98, fc=CARD_ALT, ec=col, lw=2.0, r=0.12)
        ax.text(bx + bw / 2, 0.91, label, color=WHITE, fontsize=10.6, fontweight="bold",
                ha="center", va="center", linespacing=1.3)

    plt.tight_layout(pad=0.1)
    plt.savefig(ASSET_DIR / "diagram_physics_split.png", facecolor=BG, dpi=220)
    plt.close(fig)


def make_paper_comparison():
    """Slide 14: Clean, visually crisp Research & Paper Comparison Matrix."""
    fig, ax = plt.subplots(figsize=(12.2, 4.7), dpi=220)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.7)
    ax.axis("off")

    cols = [
        (0.25, 3.70, "PRIOR WORK / METHOD"),
        (4.05, 1.50, "QUALITY\nPREDICTION"),
        (5.65, 1.60, "GUARANTEED\nBOUNDS (UQ)"),
        (7.35, 1.60, "TRUE CAUSAL\nCONTROL"),
        (9.05, 1.45, "BOUNDED\nOPTIMIZER"),
        (10.60, 1.35, "DIGITAL\nTWIN LOOP"),
    ]
    # Header row
    for cx, cw, label in cols:
        _rounded_box(ax, cx, 3.92, cw, 0.64, fc=CARD_ALT, ec=BORDER, lw=1.2, r=0.10)
        ax.text(cx + cw / 2, 4.24, label, color=SLATE, fontsize=9.8, fontweight="bold",
                ha="center", va="center", family="monospace", linespacing=1.2)

    rows = [
        ("Standard ML in Machining\n(Wuest et al. 2016; XGBoost / RF)",
         ("✓ High R²", CYAN), ("✗ None", RED), ("✗ Correlation", RED), ("✗ Passive", RED), ("✗ Open-Loop", RED), False),
        ("CiP-DMD Process Domain\n(Jourdan et al., Procedia CIRP 2023)",
         ("✓ Domain Ref*", CYAN), ("✗ Point Only", RED), ("✗ Observational", RED), ("✗ Monitoring", RED), ("✗ Static", RED), False),
        ("Conformal Risk Control\n(Vovk 2005; Angelopoulos 2021)",
         ("~ Wrapper", SLATE), ("✓ Distribution-Free", PURPLE), ("✗ No Causal DAG", RED), ("✗ No Search", RED), ("✗ Offline", RED), False),
        ("Causal ML & Double ML\n(Pearl 2009; DoWhy; Chernozhukov)",
         ("~ Nuisance", SLATE), ("✗ Asymptotic", AMBER), ("✓ Backdoor / CATE", ORANGE), ("~ Separate", AMBER), ("✗ Offline", RED), False),
        ("OUR UNIFIED SYSTEM\n(Ayush Pandey & Dhruv Jha)",
         ("✓ Stacking 0.966", GREEN), ("✓ Split Conformal", GREEN), ("✓ DoWhy + DML", GREEN), ("✓ 589-Pt Grid", GREEN), ("✓ 500-Part Loop", GREEN), True),
    ]

    ys = [3.14, 2.38, 1.62, 0.86, 0.08]
    rh = 0.68
    for r_idx, ((name, c1, c2, c3, c4, c5, is_ours), y) in enumerate(zip(rows, ys)):
        row_bg = "#132926" if is_ours else CARD
        row_ec = GREEN if is_ours else BORDER
        row_lw = 2.2 if is_ours else 1.2

        _rounded_box(ax, 0.25, y, 3.70, rh, fc=row_bg, ec=row_ec, lw=row_lw, r=0.10)
        ax.text(0.42, y + rh / 2, name, color=GREEN if is_ours else WHITE,
                fontsize=10.2 if is_ours else 9.8, fontweight="bold" if is_ours else "normal",
                ha="left", va="center", linespacing=1.25)

        for (cx, cw, _), (val, col) in zip(cols[1:], [c1, c2, c3, c4, c5]):
            _rounded_box(ax, cx, y, cw, rh, fc=row_bg, ec=GREEN if is_ours else BORDER, lw=row_lw, r=0.10)
            ax.text(cx + cw / 2, y + rh / 2, val, color=col,
                    fontsize=10.2, fontweight="bold", ha="center", va="center")

    plt.tight_layout(pad=0.08)
    plt.savefig(ASSET_DIR / "diagram_paper_comparison.png", facecolor=BG, dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    make_4stage_factory()
    make_physics_and_split()
    make_paper_comparison()
    print("Generated story diagrams successfully.")
