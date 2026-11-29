"""Paired bootstrap comparison of each model against the reconstructed baseline (test split).

Both models are evaluated on the SAME resampled test images in each bootstrap draw, so the
interval is for the difference, which is much tighter than comparing two separate intervals.

    python scripts/compare_models.py B0_reconstructed_baseline E1_enhanced_input E2_night_aug E3_hires_640
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt  # noqa: E402

from redline.metrics import Box, average_precision, pooled_prf  # noqa: E402


def load_preds(name):
    raw = json.loads((ROOT / "results" / name / "test_predictions.json").read_text())
    thr = json.loads((ROOT / "results" / name / "metrics.json").read_text())["conf_thr"]
    return {u: [Box(c, tuple(xy), cf) for c, cf, xy in v] for u, v in raw.items()}, thr


def stats(g, p, thr):
    pr = pooled_prf(g, p, [0, 1], thr)
    return pr["f1"], np.nanmean([average_precision(g, p, c) for c in (0, 1)])


def main(base: str, others: list[str], n_boot: int = 1000) -> None:
    gt = load_gt("test")
    ids = sorted(gt)
    pb, tb = load_preds(base)
    out = {}
    for o in others:
        po, to = load_preds(o)
        rng = np.random.default_rng(0)
        d_f1, d_map = [], []
        for _ in range(n_boot):
            pick = rng.choice(len(ids), len(ids), replace=True)
            g = {str(j): gt[ids[i]] for j, i in enumerate(pick)}
            a = {str(j): pb.get(ids[i], []) for j, i in enumerate(pick)}
            b = {str(j): po.get(ids[i], []) for j, i in enumerate(pick)}
            fa, ma = stats(g, a, tb)
            fb, mb = stats(g, b, to)
            d_f1.append(fb - fa)
            d_map.append(mb - ma)
        f0a, m0a = stats(gt, pb, tb)
        f0b, m0b = stats(gt, po, to)
        out[o] = {
            "delta_f1": f0b - f0a, "delta_f1_ci95": [float(np.percentile(d_f1, 2.5)), float(np.percentile(d_f1, 97.5))],
            "p_f1_not_better": float(np.mean(np.array(d_f1) <= 0)),
            "delta_mAP50": float(m0b - m0a), "delta_mAP50_ci95": [float(np.percentile(d_map, 2.5)), float(np.percentile(d_map, 97.5))],
            "p_mAP50_not_better": float(np.mean(np.array(d_map) <= 0)),
        }
        print(o, {k: (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v]) for k, v in out[o].items()})
    (ROOT / "results" / "paired_comparison.json").write_text(json.dumps({"baseline": base, "comparisons": out}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
