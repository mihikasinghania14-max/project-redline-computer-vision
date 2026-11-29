"""Detection metrics computed independently of Ultralytics, so every number can be audited.

Conventions
-----------
* A prediction is a true positive for class c if it has class c and IoU >= ``iou_thr`` with an
  unmatched ground-truth box of class c (greedy matching in descending confidence).
* AP uses 101-point interpolation (COCO style). mAP@0.5:0.95 averages AP over IoU 0.50..0.95.
* The confusion matrix matches predictions to ground truth *class-agnostically* at IoU >= 0.5,
  so a reflector_absent vehicle predicted as reflector_present is counted as a class
  confusion, not as one FP plus one FN. Row = truth, column = prediction; the last row/column
  is background.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Box:
    cls: int
    xyxy: tuple[float, float, float, float]
    conf: float = 1.0
    meta: dict = field(default_factory=dict)


def iou(a, b) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def _ap(rec: np.ndarray, prec: np.ndarray) -> float:
    """COCO 101-point AP: mean over recall thresholds r of max precision at recall >= r.

    Matches pycocotools' step interpolation (verified in audit/coco_crosscheck.py). An earlier
    version used linear interpolation, which differed from pycocotools by up to 0.015 mAP.
    """
    pre = np.flip(np.maximum.accumulate(np.flip(prec)))  # precision envelope
    thr = np.linspace(0, 1, 101)
    idx = np.searchsorted(rec, thr, side="left")
    q = np.where(idx < len(pre), pre[np.minimum(idx, len(pre) - 1)], 0.0)
    return float(q.mean())


def match_class(gts: dict[str, list[Box]], preds: dict[str, list[Box]], cls: int, iou_thr: float):
    """Return (scores, is_tp, n_gt) for one class over all images."""
    scores, tps, n_gt = [], [], 0
    for img in set(gts) | set(preds):
        g = [b for b in gts.get(img, []) if b.cls == cls]
        p = sorted([b for b in preds.get(img, []) if b.cls == cls], key=lambda b: -b.conf)
        n_gt += len(g)
        used = [False] * len(g)
        for pb in p:
            best, bj = 0.0, -1
            for j, gb in enumerate(g):
                if used[j]:
                    continue
                v = iou(pb.xyxy, gb.xyxy)
                if v > best:
                    best, bj = v, j
            ok = best >= iou_thr
            if ok:
                used[bj] = True
            scores.append(pb.conf)
            tps.append(ok)
    return np.array(scores), np.array(tps, bool), n_gt


def average_precision(gts, preds, cls, iou_thr=0.5) -> float:
    s, tp, n = match_class(gts, preds, cls, iou_thr)
    if n == 0:
        return float("nan")
    if len(s) == 0:
        return 0.0
    o = np.argsort(-s)
    tp = tp[o]
    ctp, cfp = np.cumsum(tp), np.cumsum(~tp)
    return _ap(ctp / n, ctp / np.maximum(ctp + cfp, 1e-9))


def prf_at(gts, preds, cls, conf_thr, iou_thr=0.5) -> dict:
    s, tp, n = match_class(gts, {k: [b for b in v if b.conf >= conf_thr] for k, v in preds.items()}, cls, iou_thr)
    TP = int(tp.sum())
    FP = int((~tp).sum())
    FN = n - TP
    P = TP / (TP + FP) if TP + FP else float("nan")
    R = TP / n if n else float("nan")
    F1 = 2 * P * R / (P + R) if TP else 0.0
    return {"TP": TP, "FP": FP, "FN": FN, "precision": P, "recall": R, "f1": F1, "n_gt": n}


def pooled_prf(gts, preds, classes, conf_thr, iou_thr=0.5) -> dict:
    """Micro-averaged P/R/F1: TP, FP, FN summed over classes (every box counts once)."""
    tp = fp = fn = 0
    for c in classes:
        r = prf_at(gts, preds, c, conf_thr, iou_thr)
        tp, fp, fn = tp + r["TP"], fp + r["FP"], fn + r["FN"]
    p = tp / (tp + fp) if tp + fp else float("nan")
    rc = tp / (tp + fn) if tp + fn else float("nan")
    return {"precision": p, "recall": rc, "f1": 2 * p * rc / (p + rc) if tp else 0.0, "TP": tp, "FP": fp, "FN": fn}


def best_f1_threshold(gts, preds, classes, iou_thr=0.5) -> float:
    """Confidence threshold maximising POOLED (micro) F1 on the VALIDATION split.

    Protocol note: a macro-F1 rule was used first, but with only 4 validation boxes in the
    minority class it selected a degenerate threshold (0.88, recall 0.08 on the majority class),
    so the pooled rule was adopted before evaluating any further model and applied to all.
    """
    best, bt = -1.0, 0.25
    for t in np.arange(0.05, 0.96, 0.01):
        f = pooled_prf(gts, preds, classes, t, iou_thr)["f1"]
        if f > best:
            best, bt = f, float(t)
    return round(bt, 2)


def confusion(gts, preds, n_cls: int, conf_thr: float, iou_thr=0.5) -> np.ndarray:
    m = np.zeros((n_cls + 1, n_cls + 1), int)
    for img in set(gts) | set(preds):
        g = gts.get(img, [])
        p = sorted([b for b in preds.get(img, []) if b.conf >= conf_thr], key=lambda b: -b.conf)
        used_g, used_p = set(), set()
        pairs = sorted(((iou(pb.xyxy, gb.xyxy), i, j) for i, pb in enumerate(p) for j, gb in enumerate(g)), reverse=True)
        for v, i, j in pairs:
            if v < iou_thr:
                break
            if i in used_p or j in used_g:
                continue
            used_p.add(i)
            used_g.add(j)
            m[g[j].cls, p[i].cls] += 1
        for j, gb in enumerate(g):
            if j not in used_g:
                m[gb.cls, n_cls] += 1
        for i, pb in enumerate(p):
            if i not in used_p:
                m[n_cls, pb.cls] += 1
    return m


def summary(gts, preds, classes: list[str], conf_thr: float) -> dict:
    out = {"conf_thr": conf_thr, "per_class": {}}
    aps50, aps = [], []
    for c, name in enumerate(classes):
        ap50 = average_precision(gts, preds, c, 0.5)
        ap5095 = float(np.nanmean([average_precision(gts, preds, c, t) for t in np.arange(0.5, 0.96, 0.05)]))
        r = prf_at(gts, preds, c, conf_thr)
        r.update({"AP50": ap50, "AP50_95": ap5095})
        out["per_class"][name] = r
        aps50.append(ap50)
        aps.append(ap5095)
    out["mAP50"] = float(np.nanmean(aps50))
    out["mAP50_95"] = float(np.nanmean(aps))
    for k in ("precision", "recall", "f1"):
        out[f"macro_{k}"] = float(np.nanmean([out["per_class"][n][k] for n in classes]))
    pooled = pooled_prf(gts, preds, range(len(classes)), conf_thr)
    for k in ("precision", "recall", "f1"):
        out[k] = pooled[k]  # headline P/R/F1 are pooled (micro) over all boxes
    out["confusion"] = confusion(gts, preds, len(classes), conf_thr).tolist()
    return out


def bootstrap_ci(gts, preds, classes, conf_thr, n_boot: int = 500, seed: int = 0) -> dict:
    """95% percentile CIs by resampling test IMAGES with replacement."""
    rng = np.random.default_rng(seed)
    ids = sorted(gts)
    keys = ("precision", "recall", "f1", "mAP50")
    vals = {k: [] for k in keys}
    for _ in range(n_boot):
        pick = rng.choice(len(ids), len(ids), replace=True)
        g, p = {}, {}
        for j, i in enumerate(pick):
            g[f"{j}"] = gts[ids[i]]
            p[f"{j}"] = preds.get(ids[i], [])
        aps = [average_precision(g, p, c, 0.5) for c in range(len(classes))]
        pr = pooled_prf(g, p, range(len(classes)), conf_thr)
        vals["mAP50"].append(np.nanmean(aps))
        for k in ("precision", "recall", "f1"):
            vals[k].append(pr[k])
    return {k: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] for k, v in vals.items()}


def agnostic(boxes: dict[str, list[Box]]) -> dict[str, list[Box]]:
    """Collapse classes: measures how well rear profiles are found regardless of reflector status."""
    return {k: [Box(0, b.xyxy, b.conf, b.meta) for b in v] for k, v in boxes.items()}


def recall_by(gts, preds, key: str, conf_thr: float, iou_thr=0.5) -> dict:
    """Class-aware recall grouped by a ground-truth metadata field (e.g. vehicle type)."""
    hit, tot = defaultdict(int), defaultdict(int)
    for img, g in gts.items():
        p = [b for b in preds.get(img, []) if b.conf >= conf_thr]
        used = set()
        for gb in g:
            grp = gb.meta.get(key, "unknown")
            tot[grp] += 1
            for i, pb in enumerate(p):
                if i not in used and pb.cls == gb.cls and iou(pb.xyxy, gb.xyxy) >= iou_thr:
                    used.add(i)
                    hit[grp] += 1
                    break
    return {k: {"recall": hit[k] / tot[k], "n": tot[k]} for k in sorted(tot)}
