"""Build the README / docs figures from committed results (no numbers are typed in by hand).

    python scripts/make_figures.py            # all figures -> docs/figures/

Inputs: results/<model>/metrics.json, results/darkness_sweep*.json, audit/cue_probe.json,
annotations/labels.csv, demo/examples/*.jpg (CC BY 4.0) and outputs/R1 (model output on them).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import plotstyle as ps  # noqa: E402

ps.apply()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT = ROOT / "docs" / "figures"
RES = ROOT / "results"
MODELS = list(ps.MODEL_COLOURS)


def rgb(path):
    return cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / name)


def example_outcomes():
    """Ground truth (demo/examples/SOURCES.md) and R1's detections (outputs/R1/detections.json) per example."""
    truth = {}
    for line in (ROOT / "demo/examples/SOURCES.md").read_text().splitlines():
        m = re.match(r"\| `(test_\d+_\w+\.jpg)` \| ([PA ]+) \|", line)
        if m:
            truth[m.group(1)] = m.group(2).split()
    det = json.loads((ROOT / "outputs/R1/detections.json").read_text())
    pred = {r["image"]: ["P" if d["cls"] == 0 else "A" for d in r["detections"]] for r in det["results"]}
    return truth, pred


# ---------------------------------------------------------------- system overview
def system_overview():
    lab = [r for r in csv.DictReader(open(ROOT / "annotations/labels.csv"))]
    kept = [r for r in lab if r["image_kept"] == "1" and r["code"] in "PA"]
    n_img = len({r["uid"] for r in kept})
    sp = list(csv.DictReader(open(ROOT / "annotations/splits.csv")))
    spc = Counter(r["split"] for r in sp)
    ngroups = len({r["group"] for r in sp})
    n_sel = sum(1 for _ in csv.DictReader(open(ROOT / "annotations/images.csv")))
    r1 = json.loads((RES / "R1_improved/metrics.json").read_text())
    sel_from = (RES / "R1_improved/SELECTED_FROM.txt").read_text().strip()

    fig = plt.figure(figsize=(15, 9.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 150)
    ax.set_ylim(0, 94)
    ax.axis("off")
    ax.text(2, 91, "Project Redline: from night-time road images to a road-safety measuring tool", fontsize=17,
            fontweight="bold", color=ps.INK, va="top")
    ax.text(2, 87.6, "Every number below is computed from files in this repository. Photographs: a CC BY 4.0 test "
            "frame, the model's real output on it, and the author's own fieldwork photo.", fontsize=10.5, color=ps.INK2, va="top")

    def band(y, h, label):
        ax.add_patch(FancyBboxPatch((1, y), 148, h, boxstyle="round,pad=0,rounding_size=1.2", fc="#f3f2ee", ec="none"))
        ax.text(2.5, y + h - 1.6, label.upper(), fontsize=8.5, color=ps.MUTED, fontweight="semibold", va="top")

    def box(x, y, w, h, title, lines, img=None, img_h=0.0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc="white", ec=ps.AXIS, lw=1))
        ax.text(x + 1.2, y + h - 1.4, title, fontsize=11.5, fontweight="bold", color=ps.INK, va="top")
        ty = y + h - 5.0
        if img is not None:
            ih = img_h  # axes use 10 data units per inch on both axes, so aspect is preserved directly
            iw = ih * img.shape[1] / img.shape[0]
            if iw > w - 2.4:
                iw = w - 2.4
                ih = iw * img.shape[0] / img.shape[1]
            ax.imshow(img, extent=(x + 1.2, x + 1.2 + iw, ty - ih, ty), aspect="auto", zorder=3)
            ty -= ih + 1.6
        for t, bold in lines:
            ax.text(x + 1.2, ty, t, fontsize=9.6, color=ps.INK if bold else ps.INK2,
                    fontweight="semibold" if bold else "normal", va="top")
            ty -= 2.55

    def arrow(x1, y1, x2, y2, dashed=False):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=ps.INK2, lw=1.3, ls="--" if dashed else "-", shrinkA=0, shrinkB=0))

    band(45, 38.5, "Computer-vision pipeline")
    band(1, 42, "Evaluation and road-safety application")
    truth, pred = example_outcomes()
    exact = [k for k in sorted(truth) if sorted(truth[k]) == sorted(pred.get(k, [])) and pred.get(k)]
    pick = max(exact, key=lambda k: len(truth[k])) if exact else sorted(truth)[0]
    ex_in = rgb(ROOT / "demo/examples" / pick)
    ex_out = rgb(ROOT / "outputs/R1" / pick.replace(".jpg", "_redline.jpg"))
    field = rgb(ROOT / "impact/photos/erickshaw_officer_install.jpg")

    y0, h0, w0, gap = 47, 33, 27.5, 2.2
    xs = [2.5 + i * (w0 + gap) for i in range(5)]
    box(xs[0], y0, w0, h0, "1  Night-time images", [
        ("RVCE · ExDark · IRUVD · night dashcam", True),
        (f"{n_sel:,} low-light colour images", False), ("selected for review", False)], ex_in, 16)
    box(xs[1], y0, w0, h0, "2  Annotation", [
        ("YOLOv8m proposes vehicle boxes; crops", False), ("coded, then hand-annotated in LabelImg", False),
        (f"{len(lab):,} crops reviewed", False),
        (f"{n_img} images · {len(kept)} rears", True),
        (f"{sum(r['code'] == 'P' for r in kept)} red cue visible · {sum(r['code'] == 'A' for r in kept)} none", True),
        ("CSV + LabelImg XML in annotations/", False)])
    box(xs[2], y0, w0, h0, "3  Grouped split", [
        ("same vehicle or scene stays", False), ("inside one split", False),
        (f"{ngroups} groups", True),
        (f"train {spc['train']} · val {spc['val']} · test {spc['test']}", True),
        ("no test rear matches a", False), ("training rear (audit probe)", False)])
    box(xs[3], y0, w0, h0, "4  Training (YOLOv8n, 416 px)", [
        ("B0  rebuilt 2025 baseline", True), ("E1  gamma + CLAHE input", True),
        ("E2  physical night augmentation", True), ("E4  E1 + E2", True),
        (f"R1 = {sel_from.split('_')[0]} (best on validation)", False), ("CPU · seed 42 · configs/", False)])
    box(xs[4], y0, w0, h0, "5  Detection", [
        ("green: red rear cue visible", False), ("red: flagged, no red rear cue", False),
        ("CLI (images, video) and web demo", False)], ex_out, 16)
    for i in range(4):
        arrow(xs[i] + w0, y0 + h0 / 2, xs[i + 1], y0 + h0 / 2)

    cue = ROOT / "audit" / "cue_probe.json"
    cue_lines = []
    if cue.exists():
        t = json.loads(cue.read_text()).get(sel_from)
        if t:
            n = sum(t["original"].get(k, 0) for k in ("P->pred_present", "P->pred_absent", "P->missed"))
            er, ct = t["lamps_erased"], t["random_erased"]
            cue_lines = [("Cue probe, R1: with lamps erased from", True),
                         (f"{n} marked rears, {er.get('P->pred_absent', 0)} are flagged as unmarked", True),
                         (f"(control: {ct.get('P->pred_absent', 0)}); {er.get('P->missed', 0)} are missed", True)]
    y1, h1 = 3, 36
    box(2.5, y1, 46, h1, "6  Evaluation and audit", [
        (f"R1 on held-out test: F1 {r1['f1']:.2f}, mAP@0.5 {r1['mAP50']:.2f}", True),
        (f"(F1 95% CI {r1['ci95']['f1'][0]:.2f} to {r1['ci95']['f1'][1]:.2f}; {r1['n_test_images']} images)", False),
        ("mAP checked against pycocotools", False),
        ("paired bootstrap tests against B0", False),
        ("darkening sweep with an unseen degradation", False),
        ("counterfactual edits: erase or paint lamps", False),
        *cue_lines])
    box(51.5, y1, 46, h1, "7  Road-safety work in Kanpur (2025)", [
        ("Documented: fitting drives with traffic police,", False),
        ("officer and driver engagement, Mayor briefing", False),
        ("Reported, not recorded: 500+ recycled", False),
        ("reflectors, 6 corridors, 16+ officers", False),
        ("Unverified: '~30% fewer near misses'", False)], field, 16)
    box(100.5, y1, 47, h1, "8  Closing the loop (planned)", [
        ("Use the detector as a measuring tool:", True),
        ("count rears with no red cue in fixed-camera", False),
        ("night footage, before and after fitting,", False),
        ("with a comparison corridor and human checks", False),
        ("(design in impact/NEAR_MISS_ANALYSIS.md)", False),
        ("Needs consented Kanpur night footage,", True),
        ("labelled to separate lamps from reflectors;", True),
        ("that footage also becomes new training data", False)])
    ax.plot([xs[4] + w0 / 2, xs[4] + w0 / 2, 40], [y0, 44, 44], color=ps.INK2, lw=1.3)
    arrow(40, 44, 40, y1 + h1)
    arrow(48.5, y1 + h1 / 2, 51.5, y1 + h1 / 2)
    arrow(97.5, y1 + h1 / 2, 100.5, y1 + h1 / 2)
    save(fig, "system_overview.png")


# ---------------------------------------------------------------- data funnel
def data_funnel():
    lab = list(csv.DictReader(open(ROOT / "annotations/labels.csv")))
    c = Counter(r["code"] for r in lab)
    kept = [r for r in lab if r["image_kept"] == "1" and r["code"] in "PA"]
    rows = [("Front or side view", c["F"]), ("Rejected (not a vehicle, duplicate, bad box)", c["X"]),
            ("Rear, cannot be judged", c["U"]), ("Rear, red cue visible", c["P"]), ("Rear, no red cue", c["A"])]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4), gridspec_kw={"width_ratios": [3, 2]})
    ax = axs[0]
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [v for _, v in rows], color=[ps.MISSED, ps.MISSED, ps.MISSED, ps.PRESENT, ps.FLAG], height=0.62)
    for yi, (_k, v) in zip(y, rows):
        ax.text(v + 25, yi, f"{v:,}", va="center", fontsize=9, color=ps.INK)
    ax.set_yticks(y, [k for k, _ in rows])
    ax.set_xlabel("vehicle crops")
    ax.set_title(f"What review of {len(lab):,} proposed vehicle crops found")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(v for _, v in rows) * 1.15)
    ax = axs[1]
    src = Counter((r["source"], r["code"]) for r in kept)
    names = ["exdark", "dashcam", "rvce", "iruvd"]
    pv = [src[(s, "P")] for s in names]
    av = [src[(s, "A")] for s in names]
    yy = np.arange(len(names))[::-1]
    ax.barh(yy, pv, color=ps.PRESENT, height=0.62, label="red cue visible")
    ax.barh(yy, av, left=pv, color=ps.FLAG, height=0.62, label="no red cue")
    for yi, p_, a_ in zip(yy, pv, av):
        ax.text(p_ + a_ + 3, yi, f"{p_} / {a_}", va="center", fontsize=9, color=ps.INK)
    ax.set_yticks(yy, ["ExDark", "Night dashcam", "RVCE", "IRUVD"])
    ax.set_xlabel("labelled rears in kept images")
    ax.set_title(f"Kept: {len({r['uid'] for r in kept})} images, {len(kept)} rears")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 240)
    ax.legend(loc="lower right")
    fig.tight_layout()
    save(fig, "data_funnel.png")


# ---------------------------------------------------------------- results
def results_ci():
    ms = [m for m in MODELS if (RES / m / "metrics.json").exists()]
    R = {m: json.loads((RES / m / "metrics.json").read_text()) for m in ms}
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.2), sharey=True)
    for ax, key, title in zip(axs, ("precision", "recall", "f1"), ("Precision", "Recall", "F1")):
        for i, m in enumerate(ms[::-1]):
            v = R[m][key]
            lo, hi = R[m]["ci95"][key]
            ax.plot([lo, hi], [i, i], color=ps.MODEL_COLOURS[m], lw=2, solid_capstyle="round")
            ax.plot([v], [i], "o", ms=8, color=ps.MODEL_COLOURS[m], mec=ps.SURFACE, mew=2)
            ax.text(v, i + 0.28, f"{v:.2f}", ha="center", fontsize=8.5, color=ps.INK)
        ax.set_xlim(0, 1)
        ax.set_title(title)
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(range(len(ms)), [ps.label(m) for m in ms[::-1]])
    n = R[ms[0]]
    fig.suptitle(f"Held-out test split ({n['n_test_images']} images, {n['n_test_boxes']} rears): point estimate and 95% "
                 "bootstrap interval", x=0.01, ha="left", fontsize=11, fontweight="semibold", color=ps.INK)
    fig.tight_layout()
    save(fig, "results_ci.png")


def darkness():
    p = RES / "darkness_sweep_heldout.json"
    if not p.exists():
        return
    d = json.loads(p.read_text())
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    for m in MODELS:
        if m not in d:
            continue
        xs = [r["stops"] for r in d[m]]
        ys = [r["f1"] for r in d[m]]
        ax.plot(xs, ys, color=ps.MODEL_COLOURS[m], marker="o", ms=5, label=ps.label(m))
    ax.set_xlabel("stops darker than the original image (exposure halves each stop)")
    ax.set_ylabel("F1 on test split")
    ax.set_ylim(0, 1)
    ax.set_title("Darkening with a degradation no model saw in training")
    ax.legend(loc="upper right")
    fig.tight_layout()
    save(fig, "darkness_heldout.png")


def cue_probe():
    p = ROOT / "audit/cue_probe.json"
    if not p.exists():
        return
    d = json.loads(p.read_text())
    conds = [("original", "unchanged"), ("random_erased", "random pixels erased (control)"),
             ("lamps_erased", "lamps / red pixels erased"), ("grayscale", "colour removed")]
    ms = [m for m in MODELS if m in d]
    fig, axs = plt.subplots(1, len(ms), figsize=(3.3 * len(ms) + 1.6, 2.9), sharey=True)
    for ax, m in zip(np.atleast_1d(axs), ms):
        for i, (k, _label) in enumerate(conds[::-1]):
            t = d[m][k]
            vals = [t.get("P->pred_present", 0), t.get("P->pred_absent", 0), t.get("P->missed", 0)]
            n = sum(vals)
            left = 0
            for v, col in zip(vals, (ps.PRESENT, ps.FLAG, ps.MISSED)):
                ax.barh(i, v / n, left=left, color=col, height=0.62, edgecolor=ps.SURFACE, linewidth=1.5)
                left += v / n
        ax.set_title(ps.SHORT[m])
        ax.set_xlim(0, 1)
        ax.set_xticks([0, 0.5, 1], ["0", "50%", "100%"])
        ax.grid(False)
    np.atleast_1d(axs)[0].set_yticks(range(len(conds)), [c[1] for c in conds[::-1]])
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=ps.PRESENT, label="predicted: red cue visible"),
                        Patch(color=ps.FLAG, label="predicted: no red cue (flag)"),
                        Patch(color=ps.MISSED, label="not detected")],
               loc="lower center", ncol=3, bbox_to_anchor=(0.55, -0.08))
    n = sum(d[ms[0]]["original"].get(k, 0) for k in ("P->pred_present", "P->pred_absent", "P->missed"))
    fig.suptitle(f"What happens to {n} rears with a visible red cue when the cue is removed (val + test)",
                 x=0.01, ha="left", fontsize=11, fontweight="semibold", color=ps.INK)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "cue_probe.png")


def examples():
    if not (ROOT / "outputs/R1/detections.json").exists():
        return
    truth, pred = example_outcomes()
    names = sorted(truth)
    cols = 4
    rows = (len(names) + cols - 1) // cols
    fig, axs = plt.subplots(rows, cols, figsize=(3.3 * cols, 4.15 * rows))
    word = {"P": "marked", "A": "unmarked"}

    def say(codes):
        c = Counter(codes)
        return ", ".join(f"{c[k]} {word[k]}" for k in ("P", "A") if c[k]) or "nothing"

    for ax, n in zip(np.atleast_1d(axs).ravel(), names):
        ax.imshow(rgb(ROOT / "outputs/R1" / n.replace(".jpg", "_redline.jpg")))
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        t, p = truth[n], pred.get(n, [])
        ok = sorted(t) == sorted(p)
        ax.set_title(f"label: {say(t)}\nR1: {say(p)}", fontsize=9, color=ps.INK if ok else ps.FLAG, loc="left")
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(ps.AXIS if ok else ps.FLAG)
            sp.set_linewidth(1 if ok else 2)
    for ax in np.atleast_1d(axs).ravel()[len(names):]:
        ax.axis("off")
    n_ok = sum(sorted(truth[n]) == sorted(pred.get(n, [])) for n in names)
    fig.suptitle(f"R1 on the {len(names)} held-out demo frames (CC BY 4.0, dlcv-ubmpl / Roboflow): {n_ok} exactly right; "
                 "red titles mark disagreements", x=0.01, ha="left", fontsize=11, fontweight="semibold", color=ps.INK)
    fig.tight_layout(h_pad=2.2)
    save(fig, "examples_r1.png")


if __name__ == "__main__":
    data_funnel()
    results_ci()
    darkness()
    cue_probe()
    examples()
    system_overview()
