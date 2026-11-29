"""Make sheets for a person to verify every labelled rear profile, and ingest their corrections.

    python scripts/make_label_check.py              # writes data/label_check/check_NNN.jpg + template CSV
    python scripts/make_label_check.py --apply      # applies annotations/label_verification.csv

Each tile shows one labelled rear with its current label (P = reflector present, A = absent).
The reviewer fills the empty ``verified`` column of ``annotations/label_verification.csv`` with P, A, or X
(not a judgeable rear; drop it). ``--apply`` rewrites the codes in ``annotations/labels.csv``
and records the reviewer's name and date, after which the dataset should be rebuilt and all
models re-evaluated.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402
from redline.annotate import crop_with_box  # noqa: E402
from redline.sheets import contact_sheet  # noqa: E402

LAB = ROOT / "annotations" / "labels.csv"
VER = ROOT / "annotations" / "label_verification.csv"


def make() -> None:
    sel = manifest.load()
    rows = [r for r in csv.DictReader(open(LAB)) if r["image_kept"] == "1" and r["code"] in "PA"]
    out = ROOT / "data" / "label_check"
    out.mkdir(parents=True, exist_ok=True)
    tpl = []
    for s in range(0, len(rows), 48):
        tiles, labels = [], []
        for k, r in enumerate(rows[s : s + 48]):
            img = cv2.imread(sel[r["uid"]]["path"])
            tiles.append(crop_with_box(img, [float(r[c]) for c in ("x1", "y1", "x2", "y2")]))
            labels.append(f"{k:02d} {r['code']}")
            tpl.append({"sheet": s // 48, "tile": k, "crop_id": r["crop_id"], "current": r["code"], "verified": ""})
        contact_sheet(tiles, labels, out / f"check_{s // 48:03d}.jpg", cols=8, tile=180, gamma=0.6)
    if not VER.exists():
        with open(VER, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["sheet", "tile", "crop_id", "current", "verified"])
            w.writeheader()
            w.writerows(tpl)
    print(f"{len(rows)} labels on {len(range(0, len(rows), 48))} sheets in {out}; edit {VER}")


def apply(reviewer: str) -> None:
    ver = {r["crop_id"]: r["verified"].strip().upper() for r in csv.DictReader(open(VER))}
    blank = [c for c, v in ver.items() if v not in ("P", "A", "X")]
    if blank:  # every label must be explicitly confirmed or corrected before it can be called verified
        raise SystemExit(f"{len(blank)} rows have no P/A/X in 'verified'; review every tile first")
    rows = list(csv.DictReader(open(LAB)))
    changed = 0
    for r in rows:
        v = ver.get(r["crop_id"])
        if v and v != r["code"]:
            r["code"] = v if v in ("P", "A") else "X"
            changed += 1
    with open(LAB, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    note = ROOT / "annotations" / "VERIFIED.txt"
    note.write_text(f"All labelled rears verified by {reviewer} on {dt.date.today()}; {changed} labels changed.\n")
    print(f"{changed} labels changed; rebuild datasets and re-run evaluation.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--reviewer", default="")
    a = ap.parse_args()
    if a.apply:
        if not a.reviewer:
            raise SystemExit("--reviewer NAME is required with --apply")
        apply(a.reviewer)
    else:
        make()
