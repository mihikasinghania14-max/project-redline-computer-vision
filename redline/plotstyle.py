"""Shared figure style: one palette and one set of chart tokens for every figure in the repo.

Categorical slots follow a validated reference palette (blue, orange, aqua, yellow) in fixed order,
one per model, so a model keeps its colour in every figure. Status colours (present / flagged)
are reserved for detection overlays and never reused for a series.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"

MODEL_COLOURS = {
    "B0_reconstructed_baseline": "#2a78d6",
    "E1_enhanced_input": "#eb6834",
    "E2_night_aug": "#1baf7a",
    "E4_enhanced_night_aug": "#eda100",
}
MODEL_LABELS = {
    "B0_reconstructed_baseline": "B0  rebuilt 2025 baseline",
    "E1_enhanced_input": "E1  gamma + CLAHE input",
    "E2_night_aug": "E2  night augmentation",
    "E4_enhanced_night_aug": "E4  E1 + E2",
}
SHORT = {"B0_reconstructed_baseline": "B0", "E1_enhanced_input": "E1", "E2_night_aug": "E2", "E4_enhanced_night_aug": "E4"}
PRESENT = "#3a9d4e"  # status: red rear cue visible
FLAG = "#d3433f"     # status: flagged, no red rear cue
MISSED = "#c3c2b7"   # neutral: not detected
SEQ = ["#f4f8fd", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d3a73"]  # sequential blue


def apply() -> None:
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 10,
        "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": AXIS, "axes.titlecolor": INK,
        "axes.titlesize": 11, "axes.titleweight": "semibold", "axes.titlelocation": "left",
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": 9, "lines.linewidth": 2,
    })


def label(model: str, root=None) -> str:
    """Display label, marked '(= R1)' for whichever model results/R1_improved/SELECTED_FROM.txt names."""
    from pathlib import Path
    root = Path(root) if root else Path(__file__).resolve().parents[1]
    sel = root / "results" / "R1_improved" / "SELECTED_FROM.txt"
    r1 = sel.read_text().strip() if sel.exists() else ""
    return MODEL_LABELS[model] + ("  (= R1)" if model == r1 else "")
