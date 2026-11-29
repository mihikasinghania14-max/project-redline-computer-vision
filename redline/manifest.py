"""Image manifest: maps every image UID to its file under data/raw, with size and brightness.

`annotations/images.csv` is committed and contains only paths relative to `data/raw`, so the
datasets can be rebuilt on any machine after `scripts/download_sources.py`, without the
git-ignored annotation working files in `data/work/`.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "annotations" / "images.csv"
FIELDS = ["uid", "source", "relpath", "width", "height", "mean_luma"]


def write_manifest() -> None:
    """Create annotations/images.csv from the working selection (run once, after annotation)."""
    sel = json.loads((ROOT / "data" / "work" / "selected.json").read_text())
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for c in sel:
            rel = Path(c["path"]).resolve().relative_to(RAW.resolve()).as_posix()
            w.writerow({"uid": c["uid"], "source": c["source"], "relpath": rel, "width": c["width"],
                        "height": c["height"], "mean_luma": round(c["mean_luma"], 2)})


def load() -> dict[str, dict]:
    """UID -> {path (absolute), width, height, source, mean_luma}."""
    out = {}
    for r in csv.DictReader(open(MANIFEST)):
        out[r["uid"]] = {"uid": r["uid"], "source": r["source"], "path": str(RAW / r["relpath"]),
                         "width": int(r["width"]), "height": int(r["height"]), "mean_luma": float(r["mean_luma"])}
    return out


if __name__ == "__main__":
    write_manifest()
    print(len(load()), "images in", MANIFEST)
