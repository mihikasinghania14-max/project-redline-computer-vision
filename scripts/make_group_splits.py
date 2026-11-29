"""Leakage-aware split (v2): whole groups from annotations/groups.csv go to one split.

Groups larger than 20 images are forced into train (they cannot fit a 15% split). Other groups
are assigned per source towards 70/15/15 of images; among 2,000 seeded random assignments the one
closest to those fractions and to an even share of `reflector_absent` boxes (about 15% each in val
and test) is kept. Model results are never consulted. Writes annotations/splits.csv; the old
per-image split is kept as annotations/splits_v1_per_image.csv."""
import csv
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
grp = {r["uid"]: r["group"] for r in csv.DictReader(open(ROOT / "annotations/groups.csv"))}
absent = Counter(r["uid"] for r in csv.DictReader(open(ROOT / "annotations/labels.csv"))
                 if r["image_kept"] == "1" and r["code"] == "A")
members = defaultdict(list)
for u, g in grp.items(): members[g].append(u)
def src(g):
    return Counter(u.split("/")[0] for u in members[g]).most_common(1)[0][0]
FR = {"train": 0.70, "val": 0.15, "test": 0.15}
tot_abs = sum(absent.values())
def assign(seed):
    rng = random.Random(seed); out = {}
    for g in members:
        if len(members[g]) > 20: out[g] = "train"
    for s in sorted({src(g) for g in members}):
        gs = [g for g in members if src(g) == s and g not in out]; rng.shuffle(gs)
        n = sum(len(members[g]) for g in members if src(g) == s)
        have = Counter(); have["train"] = sum(len(members[g]) for g in out if src(g) == s)
        for g in gs:
            need = {k: FR[k] * n - have[k] for k in FR}
            k = max(need, key=need.get); out[g] = k; have[k] += len(members[g])
    return out
def score(a):
    sc = 0.0
    for s in {src(g) for g in members}:
        n = sum(len(members[g]) for g in members if src(g) == s)
        for k in FR: sc += abs(sum(len(members[g]) for g in members if src(g) == s and a[g] == k) - FR[k] * n) / n
    for k in ("val", "test"):
        sc += abs(sum(absent[u] for g in members if a[g] == k for u in members[g]) - FR[k] * tot_abs) / tot_abs
    return sc
best = min((assign(s) for s in range(2000)), key=score)
rows = [{"uid": u, "source": u.split("/")[0], "split": best[grp[u]], "group": grp[u]} for u in sorted(grp)]
with open(ROOT / "annotations/splits.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["uid", "source", "split", "group"]); w.writeheader(); w.writerows(rows)
c = Counter(r["split"] for r in rows); a = Counter()
for r in rows: a[r["split"]] += absent[r["uid"]]
print("images", dict(c), "| absent boxes", dict(a), "| by source", dict(Counter((r["source"], r["split"]) for r in rows)))
