"""Evaluate a trained model on the fixed test split with auditable metrics.

    python scripts/evaluate.py configs/B0_reconstructed_baseline.yaml

The confidence threshold is chosen on the VALIDATION split (max mean F1) and then applied
unchanged to the TEST split. mAP is threshold-free.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import matplotlib
import numpy as np
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import (
    CLASSES,  # noqa: E402
    manifest,  # noqa: E402
)
from redline.metrics import Box, best_f1_threshold, match_class, recall_by, summary  # noqa: E402

LUMA_BINS = [(0, 25, "very dark (<25)"), (25, 50, "dark (25-50)"), (50, 85, "dim (50-85)"), (85, 256, "lit (>=85)")]


def luma_bin(v: float) -> str:
    for lo, hi, name in LUMA_BINS:
        if lo <= v < hi:
            return name
    return "unknown"


def load_gt(split: str) -> dict[str, list[Box]]:
    splits = {r["uid"]: r["split"] for r in csv.DictReader(open(ROOT / "annotations" / "splits.csv"))}
    gts = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "annotations" / "labels.csv")):
        if splits.get(r["uid"]) != split or r["code"] not in ("P", "A"):
            continue
        vt = "rickshaw" if r["rickshaw"] == "1" else r["proposal_class"]
        gts[r["uid"]].append(Box(0 if r["code"] == "P" else 1, tuple(float(r[k]) for k in ("x1", "y1", "x2", "y2")),
                                 meta={"vehicle": vt, "source": r["source"], "light": luma_bin(float(r["mean_luma"]))}))
    for u, s in splits.items():
        if s == split:
            gts.setdefault(u, [])
    return dict(gts)


def predict(model, data_dir: Path, split: str, uids, sizes, transform=None, imgsz=416) -> dict[str, list[Box]]:
    preds = {}
    for u in uids:
        p = data_dir / "images" / split / (u.replace("/", "__") + ".jpg")
        img = cv2.imread(str(p))
        if transform is not None:
            img = transform(img)
        r = model.predict(img, imgsz=imgsz, conf=0.001, iou=0.6, verbose=False, max_det=100)[0]
        W, H = sizes[u]
        h, w = r.orig_shape
        sx, sy = W / w, H / h  # map back to original image coordinates (dataset images may be downscaled)
        preds[u] = [Box(int(c), (b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy), float(cf))
                    for b, c, cf in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist())]
    return preds


def plot_confusion(m, path: Path, title: str) -> None:
    labels = ["present", "absent", "background"]
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    ax.imshow(m, cmap="Blues")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, str(m[i, j]), ha="center", va="center", color="black" if m[i, j] < m.max() * 0.6 else "white")
    ax.set_xticks(range(3), labels)
    ax.set_yticks(range(3), labels)
    ax.set_xlabel("predicted")
    ax.set_ylabel("ground truth")
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_pr(gts, preds, path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    for c, name in enumerate(CLASSES):
        s, tp, n = match_class(gts, preds, c, 0.5)
        o = np.argsort(-s)
        tp = tp[o]
        ctp = np.cumsum(tp)
        rec, prec = ctp / max(n, 1), ctp / np.arange(1, len(tp) + 1)
        ax.plot(rec, prec, label=name)
    ax.set_xlabel("recall")
    ax.set_ylabel("precision")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=8)
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(cfg_path: str) -> dict:
    from ultralytics import YOLO

    cfg = yaml.safe_load(Path(cfg_path).read_text())
    name = cfg["name"]
    data_dir = (ROOT / cfg["data"]).parent
    model = YOLO(str(ROOT / "models" / f"{name}.pt"))
    sel = {u: (c["width"], c["height"]) for u, c in manifest.load().items()}
    out = ROOT / "results" / name
    out.mkdir(parents=True, exist_ok=True)

    gv = load_gt("val")
    pv = predict(model, data_dir, "val", list(gv), sel, imgsz=cfg["imgsz"])
    thr = best_f1_threshold(gv, pv, [0, 1])
    gt = load_gt("test")
    pt = predict(model, data_dir, "test", list(gt), sel, imgsz=cfg["imgsz"])
    res = summary(gt, pt, CLASSES, thr)
    res["val_mAP50"] = summary(gv, pv, CLASSES, thr)["mAP50"]
    from redline.metrics import agnostic, bootstrap_ci
    res["ci95"] = bootstrap_ci(gt, pt, CLASSES, thr)
    ag = summary(agnostic(gt), agnostic(pt), ["rear_profile"], thr)
    res["rear_profile_agnostic"] = {k: ag[k] for k in ("precision", "recall", "f1", "mAP50", "mAP50_95")}
    res["n_test_images"] = len(gt)
    res["n_test_boxes"] = sum(len(v) for v in gt.values())
    for key in ("vehicle", "source", "light"):
        res[f"recall_by_{key}"] = recall_by(gt, pt, key, thr)
    # false positives per test image at the chosen threshold, by lighting bin
    fp_by_light = defaultdict(lambda: [0, 0])
    lum = {r["uid"]: float(r["mean_luma"]) for r in csv.DictReader(open(ROOT / "annotations" / "labels.csv"))}
    from redline.metrics import iou
    for u, ps in pt.items():
        g = gt[u]
        b = luma_bin(lum.get(u, 0))
        fp_by_light[b][1] += 1
        for p in ps:
            if p.conf >= thr and not any(iou(p.xyxy, x.xyxy) >= 0.5 for x in g):
                fp_by_light[b][0] += 1
    res["false_pos_per_image_by_light"] = {k: round(v[0] / v[1], 3) for k, v in fp_by_light.items()}
    (out / "metrics.json").write_text(json.dumps(res, indent=2))
    plot_confusion(np.array(res["confusion"]), out / "confusion_matrix.png", f"{name}  (test, conf>={thr})")
    plot_pr(gt, pt, out / "pr_curve.png", f"{name}  (test)")
    # keep raw predictions for error analysis
    (out / "test_predictions.json").write_text(json.dumps(
        # all predictions (conf >= 0.001), so mAP recomputed downstream matches this file
        {u: [[b.cls, round(b.conf, 4), [round(v, 1) for v in b.xyxy]] for b in ps] for u, ps in pt.items()}))
    print(json.dumps({k: res[k] for k in ("conf_thr", "precision", "recall", "f1", "mAP50", "mAP50_95")}, indent=1))
    return res


if __name__ == "__main__":
    main(sys.argv[1])
