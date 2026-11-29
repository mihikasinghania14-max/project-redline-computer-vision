"""Audit probe: exact and near-duplicate images across splits (difference hash, 64 bit)."""
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
import sys as _sys; _sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402

sel = manifest.load()
splits = {r["uid"]: r["split"] for r in csv.DictReader(open(ROOT/"annotations/splits.csv"))}
def dhash(img, n=8):
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (n+1, n), interpolation=cv2.INTER_AREA)
    return np.packbits((g[:, 1:] > g[:, :-1]).flatten())
H, MD5 = {}, {}
for u in splits:
    p = sel[u]["path"]; b = Path(p).read_bytes()
    MD5[u] = hashlib.md5(b).hexdigest(); H[u] = dhash(cv2.imread(p))
uids = sorted(splits)
pairs = []
for i, a in enumerate(uids):
    for b in uids[i+1:]:
        if splits[a] == splits[b]: continue
        d = int(np.unpackbits(H[a] ^ H[b]).sum())
        if d <= 10 or MD5[a] == MD5[b]:
            pairs.append({"a": a, "b": b, "split_a": splits[a], "split_b": splits[b], "hamming": d, "identical": MD5[a] == MD5[b]})
out = {"n_images": len(uids), "cross_split_pairs": pairs}
(ROOT/"audit/leakage_pairs.json").write_text(json.dumps(out, indent=1))
test_leaky = sorted({p["a"] if splits[p["a"]] in ("test","val") else p["b"] for p in pairs
                     if "train" in (p["split_a"], p["split_b"]) and ({p["split_a"], p["split_b"]} & {"test"})})
print("cross-split near-duplicate pairs (hamming<=10):", len(pairs))
print("identical files across splits:", sum(p["identical"] for p in pairs))
from collections import Counter

print(Counter((p["split_a"], p["split_b"]) for p in pairs))
print(Counter(p["a"].split("/")[0] for p in pairs))
print("test images with a near-duplicate in train:", len(test_leaky))
for p in pairs[:12]: print(p)
