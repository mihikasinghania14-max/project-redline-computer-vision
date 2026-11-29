"""Audit correction: repeat R1 model selection on validation images with leakage removed.
Validation images containing a rear whose nearest train rear has crop cosine >= 0.75 are dropped."""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
import sys as _sys; _sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402

sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt, predict
from ultralytics import YOLO

from redline import CLASSES
from redline.metrics import summary

gv = load_gt("val")
leaky = {d["test"].split("#")[0] for d in json.loads((ROOT / "audit/instance_leakage_val.json").read_text()) if d["cos"] >= 0.75}
ids = sorted(set(gv) - leaky)
sizes = {u: (c["width"], c["height"]) for u, c in manifest.load().items()}
out = {}
for n in sys.argv[1:]:
    cfg = yaml.safe_load((ROOT / "configs" / f"{n}.yaml").read_text())
    pv = predict(YOLO(str(ROOT / "models" / f"{n}.pt")), (ROOT / cfg["data"]).parent, "val", list(gv), sizes, imgsz=cfg["imgsz"])
    full = summary(gv, pv, CLASSES, 0.25)["mAP50"]
    clean = summary({u: gv[u] for u in ids}, {u: pv[u] for u in ids}, CLASSES, 0.25)["mAP50"]
    out[n] = {"val_mAP50_full": full, "val_mAP50_leak_free": clean}
    print(f"{n:28s} val mAP@0.5 full {full:.3f}  leak-free ({len(ids)} imgs) {clean:.3f}")
best = max(out, key=lambda k: out[k]["val_mAP50_leak_free"])
print("selection on leak-free validation:", best, "| leaky val images removed:", len(leaky))
(ROOT / "audit/leakage_free_selection.json").write_text(json.dumps({"removed_val_images": sorted(leaky), "results": out, "selected": best}, indent=1))
