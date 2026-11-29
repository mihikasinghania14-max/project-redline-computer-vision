"""Step 1 of the re-annotation: pool candidates, select low-light images, propose boxes, make sheets.

    python scripts/prepare_annotation.py --stats          # candidate statistics only
    python scripts/prepare_annotation.py --propose --sheets
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from redline.annotate import make_sheets, propose  # noqa: E402
from redline.sources import build_candidates  # noqa: E402

RAW = ROOT / "data" / "raw"
WORK = ROOT / "data" / "work"

# Selection rule (RECONSTRUCTED). The paper's mix was RVCE ~400, IRUVD ~300, ExDark ~100,
# PVDN ~50. PVDN is excluded (grayscale, oncoming vehicles only). Images are "low-light" if
# mean luma < 85 (of 255); colour is required because reflector colour is the target cue.
LOW_LIGHT_LUMA = 85.0
# RVCE has only ~53 low-light colour source images (most are daytime or grayscale), so it
# contributes everything it has; ExDark supplies the bulk of the night images. Quotas are upper
# bounds on images sent to review; images without a usable rear profile are dropped in review.
QUOTA = {"rvce": 400, "exdark": 1100, "iruvd": 300, "dashcam": 400}


def select(cands: list[dict], seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    chosen = []
    for src, q in QUOTA.items():
        pool = [c for c in cands if c["source"] == src and not c["is_gray"]]
        dark = [c for c in pool if c["mean_luma"] < LOW_LIGHT_LUMA]
        rng.shuffle(dark)
        take = dark[:q]
        if src == "iruvd" and len(take) < q:
            # IRUVD is mostly daylight; the paper lists its lighting as "Mixed". Fill the
            # remainder with the darkest remaining IRUVD images (dusk/overcast first).
            rest = sorted([c for c in pool if c not in take], key=lambda c: c["mean_luma"])
            take += rest[: q - len(take)]
        for c in take:
            c["selected_reason"] = "low_light" if c["mean_luma"] < LOW_LIGHT_LUMA else "iruvd_fill"
        chosen += take
    return chosen


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--propose", action="store_true")
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--weights", default=str(WORK / "yolov8m.pt"), help="COCO-pretrained proposal model")
    a = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)

    cpath = WORK / "candidates.json"
    cands = json.loads(cpath.read_text()) if cpath.exists() else []
    have = {c["source"] for c in cands}
    new = [c.dict() for c in build_candidates(RAW) if c.source not in have]
    if new:
        cands += new
        cpath.write_text(json.dumps(cands, indent=1))

    if a.stats:
        for src in ("rvce", "exdark", "iruvd", "dashcam"):
            s = [c for c in cands if c["source"] == src]
            col = [c for c in s if not c["is_gray"]]
            dark = [c for c in col if c["mean_luma"] < LOW_LIGHT_LUMA]
            print(f"{src:7s} total={len(s):5d} colour={len(col):5d} low-light colour={len(dark):5d}")

    if a.propose:
        # incremental: sources already proposed are kept unchanged, so selections stay stable
        spath, ppath = WORK / "selected.json", WORK / "proposals.json"
        old_sel = json.loads(spath.read_text()) if spath.exists() else []
        old_props = json.loads(ppath.read_text()) if ppath.exists() else []
        done = {c["source"] for c in old_sel}
        sel_new = [c for c in select(cands) if c["source"] not in done]
        print("newly selected", len(sel_new), "from", sorted({c["source"] for c in sel_new}))
        props_new = propose(sel_new, a.weights, WORK / "proposals_new.json")
        spath.write_text(json.dumps(old_sel + sel_new, indent=1))
        ppath.write_text(json.dumps(old_props + props_new, indent=1))

    if a.sheets:
        props = json.loads((WORK / "proposals.json").read_text())
        sheets = make_sheets(props, ROOT / "data" / "annotation_sheets")
        print(f"{len(props)} proposals on {len(sheets)} sheets")
