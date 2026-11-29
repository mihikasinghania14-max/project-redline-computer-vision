"""Group images that show the same vehicle or scene, so a split can keep each group together.

Links two kept images if (a) their whole-image difference hashes differ by <= 12 bits, or
(b) any labelled rear in one has grayscale-crop cosine >= 0.75 with a rear in the other
(the threshold at which the review saw repeated vehicles). Connected components are groups.
Writes annotations/groups.csv (uid, group)."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import manifest

sel = manifest.load()
rows = [r for r in csv.DictReader(open(ROOT / "annotations/labels.csv")) if r["image_kept"] == "1" and r["code"] in "PA"]
uids = sorted({r["uid"] for r in rows})
parent = {u: u for u in uids}
def find(u):
    while parent[u] != u:
        parent[u] = parent[parent[u]]; u = parent[u]
    return u
def union(a, b): parent[find(a)] = find(b)
def dhash(img, n=8):
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (n + 1, n), interpolation=cv2.INTER_AREA)
    return np.packbits((g[:, 1:] > g[:, :-1]).flatten())
H, crops = {}, []
for u in uids:
    im = cv2.imread(sel[u]["path"]); H[u] = dhash(im)
    for r in rows:
        if r["uid"] != u: continue
        x1, y1, x2, y2 = [int(float(r[k])) for k in ("x1", "y1", "x2", "y2")]
        c = cv2.cvtColor(im[max(0, y1):y2, max(0, x1):x2], cv2.COLOR_BGR2GRAY)
        v = cv2.resize(c, (32, 64), interpolation=cv2.INTER_AREA).astype(np.float32).ravel(); v -= v.mean()
        crops.append((u, v / (np.linalg.norm(v) + 1e-6)))
for i, a in enumerate(uids):
    for b in uids[i + 1:]:
        if int(np.unpackbits(H[a] ^ H[b]).sum()) <= 12: union(a, b)
V = np.stack([v for _, v in crops]); S = V @ V.T
for i in range(len(crops)):
    for j in np.where(S[i, i + 1:] >= 0.75)[0] + i + 1:
        if crops[i][0] != crops[j][0]: union(crops[i][0], crops[j][0])
groups = {u: find(u) for u in uids}
gid = {g: f"g{k:03d}" for k, g in enumerate(sorted(set(groups.values())))}
with open(ROOT / "annotations/groups.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["uid", "group"])
    for u in uids: w.writerow([u, gid[groups[u]]])
size = Counter(groups.values())
by_src = defaultdict(Counter)
for u in uids: by_src[u.split("/")[0]][size[groups[u]]] += 1
print("images", len(uids), "groups", len(size), "largest", sorted(size.values())[-8:])
for s, c in by_src.items(): print(s, "images by size of their group:", dict(sorted(c.items())))
