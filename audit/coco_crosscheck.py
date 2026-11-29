"""Audit probe: compare redline.metrics AP with the official COCO evaluator (pycocotools)."""
import contextlib
import io
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from redline.metrics import Box, average_precision

gt = load_gt("test"); ids = {u: i + 1 for i, u in enumerate(sorted(gt))}
out = {}
for n in sys.argv[1:]:
    raw = json.loads((ROOT / "results" / n / "test_predictions.json").read_text())
    images = [{"id": ids[u], "width": 10000, "height": 10000} for u in ids]
    anns, k = [], 1
    for u, bs in gt.items():
        for b in bs:
            x1, y1, x2, y2 = b.xyxy
            anns.append({"id": k, "image_id": ids[u], "category_id": b.cls + 1, "bbox": [x1, y1, x2 - x1, y2 - y1],
                         "area": (x2 - x1) * (y2 - y1), "iscrowd": 0}); k += 1
    C = COCO(); C.dataset = {"images": images, "annotations": anns, "categories": [{"id": 1}, {"id": 2}]}
    with contextlib.redirect_stdout(io.StringIO()):
        C.createIndex()
        dets = [{"image_id": ids[u], "category_id": c + 1, "bbox": [xy[0], xy[1], xy[2] - xy[0], xy[3] - xy[1]], "score": cf}
                for u, v in raw.items() for c, cf, xy in v]
        D = C.loadRes(dets); E = COCOeval(C, D, "bbox"); E.params.maxDets = [1, 10, 100]
        E.evaluate(); E.accumulate(); E.summarize()
    coco50, coco5095 = E.stats[1], E.stats[0]
    p = {u: [Box(c, tuple(xy), cf) for c, cf, xy in v] for u, v in raw.items()}
    ours50 = np.mean([average_precision(gt, p, c, 0.5) for c in (0, 1)])
    ours5095 = np.mean([np.mean([average_precision(gt, p, c, t) for t in np.arange(0.5, 0.96, 0.05)]) for c in (0, 1)])
    out[n] = {"ours_mAP50": ours50, "coco_mAP50": coco50, "ours_mAP50_95": ours5095, "coco_mAP50_95": coco5095}
    print(f"{n:28s} mAP@0.5 ours {ours50:.3f} coco {coco50:.3f} | mAP@0.5:0.95 ours {ours5095:.3f} coco {coco5095:.3f}")
(ROOT / "audit" / "coco_crosscheck.json").write_text(json.dumps(out, indent=1))
