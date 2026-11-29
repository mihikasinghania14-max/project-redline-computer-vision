"""False-positive / false-negative gallery and categorisation for one evaluated model.

    python scripts/error_analysis.py B0_reconstructed_baseline

Writes results/<model>/errors.json and results/figures/<model>__errors.jpg (test split only).
Error types at the validation-chosen threshold, IoU 0.5:
  * FN-missed      : ground-truth rear with no prediction of any class overlapping it
  * FN-wrong-class : rear found but reflector status wrong (present<->absent)
  * FP-background  : prediction with no ground-truth rear underneath
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt  # noqa: E402

from redline.annotate import crop_with_box  # noqa: E402
from redline.metrics import iou  # noqa: E402
from redline.sheets import contact_sheet  # noqa: E402

NAMES = {0: "present", 1: "absent"}


def main(name: str) -> None:
    res = json.loads((ROOT / "results" / name / "metrics.json").read_text())
    thr = res["conf_thr"]
    preds = json.loads((ROOT / "results" / name / "test_predictions.json").read_text())
    sel = manifest.load()
    gt = load_gt("test")
    errs = []
    for u, g in gt.items():
        p = [(c, cf, xy) for c, cf, xy in preds.get(u, []) if cf >= thr]
        used = set()
        for gb in g:
            best, bi = 0.0, -1
            for i, (_c, _cf, xy) in enumerate(p):
                v = iou(gb.xyxy, xy)
                if v > best and i not in used:
                    best, bi = v, i
            if best < 0.5:
                errs.append({"uid": u, "type": "FN-missed", "truth": NAMES[gb.cls], "xyxy": gb.xyxy, **gb.meta})
            else:
                used.add(bi)
                if p[bi][0] != gb.cls:
                    errs.append({"uid": u, "type": "FN-wrong-class", "truth": NAMES[gb.cls], "pred": NAMES[p[bi][0]],
                                 "conf": p[bi][1], "xyxy": gb.xyxy, **gb.meta})
        for i, (c, cf, xy) in enumerate(p):
            if i not in used and not any(iou(xy, gb.xyxy) >= 0.5 for gb in g):
                errs.append({"uid": u, "type": "FP-background", "pred": NAMES[c], "conf": cf, "xyxy": xy})
    from collections import Counter
    summary = Counter(e["type"] for e in errs)
    (ROOT / "results" / name / "errors.json").write_text(json.dumps({"threshold": thr, "counts": summary, "errors": errs}, indent=1, default=str))
    tiles, labels = [], []
    for e in sorted(errs, key=lambda e: e["type"])[:48]:
        img = cv2.imread(sel[e["uid"]]["path"])
        tiles.append(crop_with_box(img, e["xyxy"], pad=0.3))
        if e["type"] == "FN-missed":
            lab = f"MISS {e['truth']}"
        elif e["type"] == "FN-wrong-class":
            lab = f"{e['truth']}->{e['pred']}"
        else:
            lab = f"FP {e['pred']} {e['conf']:.2f}"
        labels.append(lab)
    if tiles:
        contact_sheet(tiles, labels, ROOT / "results" / "figures" / f"{name}__errors.jpg", cols=8, tile=180, gamma=0.7)
    print(name, dict(summary))


if __name__ == "__main__":
    main(sys.argv[1])
