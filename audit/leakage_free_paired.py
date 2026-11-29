"""Audit correction: paired bootstrap of each model vs B0 on the leak-filtered test subset."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt

from redline.metrics import Box, pooled_prf

gt = load_gt("test")
ids = sorted(set(gt) - set(json.loads((ROOT / "audit/leakage_free_eval.json").read_text())["leaky_test_images"]))
def load(n):
    thr = json.loads((ROOT / "results" / n / "metrics.json").read_text())["conf_thr"]
    raw = json.loads((ROOT / "results" / n / "test_predictions.json").read_text())
    return {u: [Box(c, tuple(xy), cf) for c, cf, xy in v] for u, v in raw.items()}, thr
pb, tb = load(sys.argv[1]); res = {}
for o in sys.argv[2:]:
    po, to = load(o); rng = np.random.default_rng(0); d = []
    for _ in range(1000):
        pick = rng.choice(len(ids), len(ids))
        g = {str(j): gt[ids[i]] for j, i in enumerate(pick)}
        a = {str(j): pb.get(ids[i], []) for j, i in enumerate(pick)}; b = {str(j): po.get(ids[i], []) for j, i in enumerate(pick)}
        d.append(pooled_prf(g, b, [0, 1], to)["f1"] - pooled_prf(g, a, [0, 1], tb)["f1"])
    point = pooled_prf({u: gt[u] for u in ids}, {u: po.get(u, []) for u in ids}, [0, 1], to)["f1"] - \
            pooled_prf({u: gt[u] for u in ids}, {u: pb.get(u, []) for u in ids}, [0, 1], tb)["f1"]
    res[o] = {"delta_f1": point, "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], "p_not_better": float(np.mean(np.array(d) <= 0))}
    print(o, {k: np.round(v, 3).tolist() for k, v in res[o].items()})
(ROOT / "audit/leakage_free_paired.json").write_text(json.dumps({"baseline": sys.argv[1], "n_images": len(ids), "comparisons": res}, indent=1))
