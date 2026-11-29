"""Audit probe: does the same vehicle (rear crop) appear in train and in test?

Each labelled rear is cropped, resized to 32x64 grayscale, zero-meaned and normalised; the
nearest train crop by cosine similarity is found for every test crop. High similarity flags a
likely repeat of the same vehicle (e.g. consecutive dashcam frames)."""
import csv
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
import sys as _s

_s.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402

SPLIT = _s.argv[1] if len(_s.argv) > 1 else "test"
sel = manifest.load()
splits = {r["uid"]: r["split"] for r in csv.DictReader(open(ROOT/"annotations/splits.csv"))}
rows = [r for r in csv.DictReader(open(ROOT/"annotations/labels.csv")) if r["uid"] in splits and r["code"] in "PA"]
cache = {}
def vec(r):
    if r["uid"] not in cache: cache.clear(); cache[r["uid"]] = cv2.imread(sel[r["uid"]]["path"])
    im = cache[r["uid"]]; x1,y1,x2,y2 = [int(float(r[k])) for k in ("x1","y1","x2","y2")]
    c = cv2.cvtColor(im[max(0,y1):y2, max(0,x1):x2], cv2.COLOR_BGR2GRAY)
    v = cv2.resize(c, (32, 64), interpolation=cv2.INTER_AREA).astype(np.float32).ravel()
    v -= v.mean(); return v / (np.linalg.norm(v) + 1e-6)
V = {r["crop_id"]: vec(r) for r in sorted(rows, key=lambda r: r["uid"])}
tr = [r for r in rows if splits[r["uid"]] == "train"]; Tr = np.stack([V[r["crop_id"]] for r in tr])
res = []
for r in rows:
    if splits[r["uid"]] != SPLIT: continue
    s = Tr @ V[r["crop_id"]]; j = int(s.argmax())
    res.append({"test": r["crop_id"], "source": r["source"], "code": r["code"], "nearest_train": tr[j]["crop_id"], "cos": round(float(s[j]), 3)})
res.sort(key=lambda d: -d["cos"])
(ROOT/("audit/instance_leakage.json" if SPLIT == "test" else f"audit/instance_leakage_{SPLIT}.json")).write_text(json.dumps(res, indent=1))
for t in (0.95, 0.9, 0.85): print(f"{SPLIT} rears with a train rear at cosine >= {t}:", sum(d["cos"] >= t for d in res), "of", len(res))
from collections import Counter

print("by source (>=0.9):", Counter(d["source"] for d in res if d["cos"] >= 0.9))
# visual evidence sheet: top 16 pairs side by side
import sys; sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402
from redline.annotate import crop_with_box
from redline.sheets import contact_sheet

lab = {r["crop_id"]: r for r in csv.DictReader(open(ROOT/"annotations/labels.csv"))}
tiles, labels = [], []
for d in res[:16]:
    for cid, tag in ((d["test"], "TEST"), (d["nearest_train"], "TRAIN")):
        r = lab[cid]; im = cv2.imread(sel[r["uid"]]["path"])
        tiles.append(crop_with_box(im, [float(r[k]) for k in ("x1","y1","x2","y2")], pad=0.4)); labels.append(f"{tag} {d['cos']:.2f}")
if SPLIT == "test": contact_sheet(tiles, labels, ROOT/"audit/instance_leakage_pairs.jpg", cols=8, tile=170)
