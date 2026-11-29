"""Audit probe: does the classifier use the red rear cue, or just vehicle shape / brightness?

For every labelled rear in the val+test splits, the image is edited and the prediction matched
to that rear (IoU >= 0.3, highest confidence, conf >= 0.10) is recorded:

  original      : unchanged image
  lamps_erased  : inside the box, bright or red pixels (lamp/reflector cue) are inpainted away
  random_erased : the same number of random non-cue pixels in the box are inpainted (control)
  grayscale     : whole image converted to gray (colour cue removed, brightness kept)
  lamps_added   : two red glowing blobs drawn at tail-lamp positions inside the box
Separately, two red blobs are drawn on rear-free background patches to count detections
triggered by a bright red object alone.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ultralytics import YOLO

from redline import manifest  # noqa: E402
from redline.enhance import enhance
from redline.metrics import iou

sel = manifest.load()
splits = {r["uid"]: r["split"] for r in csv.DictReader(open(ROOT / "annotations/splits.csv"))}
rows = [r for r in csv.DictReader(open(ROOT / "annotations/labels.csv"))
        if splits.get(r["uid"]) in ("val", "test") and r["code"] in "PA"]

def cue_mask(crop):
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    b, g, r = cv2.split(crop.astype(np.int16))
    bright = hsv[..., 2] > 170
    red = (r > 110) & (r > g + 35) & (r > b + 35)
    m = ((bright | red).astype(np.uint8)) * 255
    return cv2.dilate(m, np.ones((5, 5), np.uint8))

def edit(img, box, mode, rng):
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    x1, y1 = max(0, x1), max(0, y1); out = img.copy()
    if mode == "grayscale":
        return cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    crop = out[y1:y2, x1:x2]
    if mode == "lamps_added":
        h, w = crop.shape[:2]; rad = max(2, int(0.07 * w))
        for cx in (int(0.18 * w), int(0.82 * w)):
            cy = int(0.45 * h); glow = np.zeros_like(crop, np.float32)
            cv2.circle(glow, (cx, cy), rad * 2, (40, 40, 200), -1); glow = cv2.GaussianBlur(glow, (0, 0), rad)
            cv2.circle(glow, (cx, cy), rad, (120, 120, 255), -1)
            crop[:] = np.clip(crop.astype(np.float32) + glow, 0, 255).astype(np.uint8)
        return out
    m = cue_mask(crop)
    if mode == "random_erased":
        n = int((m > 0).sum()); free = np.argwhere(m == 0); m = np.zeros_like(m)
        if n and len(free):
            pick = free[rng.choice(len(free), min(n, len(free)), replace=False)]; m[pick[:, 0], pick[:, 1]] = 255
    crop[:] = cv2.inpaint(crop, m, 5, cv2.INPAINT_TELEA)
    return out

def predict(model, img, pre, imgsz):
    x = enhance(img) if pre == "enhance" else img
    r = model.predict(x, imgsz=imgsz, conf=0.10, iou=0.6, verbose=False)[0]
    return list(zip(r.boxes.cls.int().tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.tolist()))

def matched(preds, box):
    c = [(cf, cl) for cl, cf, xy in preds if iou(xy, box) >= 0.3]
    return max(c)[1] if c else None

results = {}
for name in sys.argv[1:]:
    cfg = yaml.safe_load((ROOT / "configs" / f"{name}.yaml").read_text())
    model = YOLO(str(ROOT / "models" / f"{name}.pt")); rng = np.random.default_rng(0)
    tally = {m: Counter() for m in ("original", "lamps_erased", "random_erased", "grayscale", "lamps_added")}
    for r in rows:
        img = cv2.imread(sel[r["uid"]]["path"]); box = [float(r[k]) for k in ("x1", "y1", "x2", "y2")]
        modes = ["original", "grayscale", "lamps_erased", "random_erased"] if r["code"] == "P" else ["original", "grayscale", "lamps_added"]
        for m in modes:
            im = img if m == "original" else edit(img, box, m, rng)
            k = matched(predict(model, im, cfg.get("preprocess"), cfg["imgsz"]), box)
            tally[m][(r["code"], {None: "missed", 0: "pred_present", 1: "pred_absent"}[k])] += 1
    # red blobs on background: random 160x160 patches containing no labelled rear
    bg_hits, bg_n = Counter(), 0
    for u in sorted({r["uid"] for r in rows})[:40]:
        img = cv2.imread(sel[u]["path"]); h, w = img.shape[:2]; boxes = [[float(r[k]) for k in ("x1","y1","x2","y2")] for r in rows if r["uid"] == u]
        for _ in range(20):
            s = int(min(h, w) * 0.25); x, y = int(rng.integers(0, w - s)), int(rng.integers(0, h - s))
            if any(iou((x, y, x + s, y + s), b) > 0 for b in boxes): continue
            im = edit(img, (x, y, x + s, y + s), "lamps_added", rng)
            k = matched(predict(model, im, cfg.get("preprocess"), cfg["imgsz"]), (x, y, x + s, y + s))
            bg_hits[{None: "nothing", 0: "pred_present", 1: "pred_absent"}[k]] += 1; bg_n += 1; break
    results[name] = {m: {f"{a}->{b}": v for (a, b), v in t.items()} for m, t in tally.items()}
    results[name]["red_blobs_on_background"] = dict(bg_hits); results[name]["n_background_patches"] = bg_n
    print(name, json.dumps(results[name]))
(ROOT / "audit" / "cue_probe.json").write_text(json.dumps(results, indent=1))
