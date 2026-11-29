"""Audit correction: re-score every model on test subsets with the leaking images removed.

leak_filtered : drops test images containing a rear whose nearest TRAIN rear has crop cosine
                >= 0.75 (audit/instance_leakage.json; visual check showed repeats down to ~0.75)
                or that are near-duplicate images of a train image (audit/leakage_pairs.json).
no_dashcam    : drops all dashcam test images (sequential frames from the same drives).
Thresholds are the original validation-selected ones; nothing is re-tuned on test.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt

from redline import CLASSES
from redline.metrics import Box, bootstrap_ci, summary

gt = load_gt("test")
inst = json.loads((ROOT / "audit/instance_leakage.json").read_text())
pairs = json.loads((ROOT / "audit/leakage_pairs.json").read_text())["cross_split_pairs"]
leaky = {d["test"].split("#")[0] for d in inst if d["cos"] >= 0.75}
leaky |= {p["b"] if p["split_b"] == "test" else p["a"] for p in pairs if "test" in (p["split_a"], p["split_b"])}
subsets = {"full_test": set(gt), "leak_filtered": set(gt) - leaky, "no_dashcam": {u for u in gt if not u.startswith("dashcam/")}}
out = {}
for n in sys.argv[1:]:
    thr = json.loads((ROOT / "results" / n / "metrics.json").read_text())["conf_thr"]
    raw = json.loads((ROOT / "results" / n / "test_predictions.json").read_text())
    p = {u: [Box(c, tuple(xy), cf) for c, cf, xy in v] for u, v in raw.items()}
    out[n] = {}
    for s, ids in subsets.items():
        g = {u: gt[u] for u in ids}; pp = {u: p.get(u, []) for u in ids}
        r = summary(g, pp, CLASSES, thr); ci = bootstrap_ci(g, pp, CLASSES, thr)
        out[n][s] = {"images": len(ids), "rears": sum(len(v) for v in g.values()),
                     "absent_rears": sum(b.cls == 1 for v in g.values() for b in v),
                     **{k: r[k] for k in ("precision", "recall", "f1", "mAP50")}, "ci95": ci}
        print(f"{n:26s} {s:14s} imgs {len(ids):2d} rears {out[n][s]['rears']:2d} P {r['precision']:.2f} R {r['recall']:.2f} F1 {r['f1']:.2f} "
              f"[{ci['f1'][0]:.2f},{ci['f1'][1]:.2f}] mAP50 {r['mAP50']:.2f}")
(ROOT / "audit/leakage_free_eval.json").write_text(json.dumps({"leaky_test_images": sorted(leaky), "results": out}, indent=1))
print("leaky test images:", len(leaky))
