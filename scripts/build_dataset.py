"""Step 2 of the re-annotation: join review decisions to boxes and build YOLO datasets.

    python scripts/build_dataset.py --ingest                       # decisions -> annotations/labels.csv + VOC XML
    python scripts/build_dataset.py --variant plain --aug paper    # reconstructed baseline data
    python scripts/build_dataset.py --variant enhanced --aug v2    # improvement data

Splits are made once, at image level, stratified by source, with a fixed seed, and written to
``annotations/splits.csv`` so every experiment uses identical train/val/test images.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import (
    CLASSES,  # noqa: E402
    manifest,  # noqa: E402
)
from redline.annotate import CODE_TO_CLASS, join_decisions, read_decisions, write_voc, yolo_line  # noqa: E402
from redline.augment import night_augment_v2, paper_augment  # noqa: E402
from redline.enhance import enhance  # noqa: E402

WORK = ROOT / "data" / "work"
ANN = ROOT / "annotations"
SHEETS = ROOT / "data" / "annotation_sheets"
SPLIT_FRAC = {"train": 0.70, "val": 0.15, "test": 0.15}


def ingest() -> None:
    props = json.loads((WORK / "proposals.json").read_text())
    dec = read_decisions(ANN / "review_decisions.txt")
    lab = join_decisions(SHEETS, dec, props)
    sel = manifest.load()
    # image-level filter: keep images with >=1 P/A box and no U (unjudgeable rear) box, so no
    # rear vehicle in a kept image is left unlabelled.
    by_img = defaultdict(list)
    for r in lab:
        by_img[r["uid"]].append(r)
    # images with any proposal on an unreviewed sheet are excluded (their other boxes are unknown)
    reviewed = {r["crop_id"] for r in lab}
    partial = {p["uid"] for p in props if p["crop_id"] not in reviewed}
    keep = {u for u, rs in by_img.items() if u not in partial
            and any(r["code"] in "PA" for r in rs) and not any(r["code"] == "U" for r in rs)}
    rows = []
    for r in lab:
        c = sel[r["uid"]]
        rows.append({
            "crop_id": r["crop_id"], "uid": r["uid"], "source": c["source"],
            "file": Path(c["path"]).name, "x1": r["xyxy"][0], "y1": r["xyxy"][1], "x2": r["xyxy"][2], "y2": r["xyxy"][3],
            "proposal_class": r["coco"], "proposal_conf": r["conf"], "code": r["code"], "rickshaw": int(r["rickshaw"]),
            "image_kept": int(r["uid"] in keep), "mean_luma": round(c["mean_luma"], 1),
        })
    ANN.mkdir(exist_ok=True)
    with open(ANN / "labels.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # splits
    rng = random.Random(42)
    split_rows = []
    for src in sorted({sel[u]["source"] for u in keep}):
        us = sorted(u for u in keep if sel[u]["source"] == src)
        rng.shuffle(us)
        n = len(us)
        a, b = int(n * SPLIT_FRAC["train"]), int(n * (SPLIT_FRAC["train"] + SPLIT_FRAC["val"]))
        for i, u in enumerate(us):
            split_rows.append({"uid": u, "source": src, "split": "train" if i < a else "val" if i < b else "test"})
    with open(ANN / "splits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["uid", "source", "split"])
        w.writeheader()
        w.writerows(split_rows)
    # LabelImg-compatible VOC XML
    voc = ANN / "voc"
    voc.mkdir(exist_ok=True)
    for u in keep:
        c = sel[u]
        objs = [(CLASSES[CODE_TO_CLASS[r["code"]]], r["xyxy"]) for r in by_img[u] if r["code"] in "PA"]
        write_voc(Path(c["path"]), (c["width"], c["height"]), objs, voc / (u.replace("/", "__") + ".xml"))
    cnt = Counter(r["code"] for r in rows)
    print("codes:", dict(cnt), "| rickshaw boxes:", sum(r["rickshaw"] for r in rows))
    print("images kept:", len(keep), Counter(s["split"] for s in split_rows), Counter(s["source"] for s in split_rows))


def build(variant: str, aug: str, copies: int = 1) -> Path:
    sel = manifest.load()
    splits = {r["uid"]: r["split"] for r in csv.DictReader(open(ANN / "splits.csv"))}
    boxes = defaultdict(list)
    for r in csv.DictReader(open(ANN / "labels.csv")):
        if r["code"] in ("P", "A") and r["uid"] in splits:
            boxes[r["uid"]].append((CODE_TO_CLASS[r["code"]], [float(r[k]) for k in ("x1", "y1", "x2", "y2")]))
    name = f"{variant}_{aug}"
    out = ROOT / "data" / "yolo" / name
    rng = np.random.default_rng(42)
    for u, split in sorted(splits.items()):
        c = sel[u]
        img = cv2.imread(c["path"])
        h, w = img.shape[:2]
        # cap the long side at 1280 px: IRUVD images are 4K and would dominate disk and I/O
        s = min(1.0, 1280 / max(h, w))
        if s < 1:
            img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        lines = [yolo_line(cl, xy, w, h) for cl, xy in boxes[u]]
        stem = u.replace("/", "__")
        versions = [("", img)]
        if split == "train" and aug != "none":
            fn = paper_augment if aug == "paper" else night_augment_v2
            versions += [(f"__aug{k}", fn(img, rng)) for k in range(copies)]
        for suffix, im in versions:
            if variant == "enhanced":
                im = enhance(im)
            (out / "images" / split).mkdir(parents=True, exist_ok=True)
            (out / "labels" / split).mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(out / "images" / split / f"{stem}{suffix}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
            (out / "labels" / split / f"{stem}{suffix}.txt").write_text("\n".join(lines))
    (out / "data.yaml").write_text(
        f"path: {out.as_posix()}\ntrain: images/train\nval: images/val\ntest: images/test\n"
        f"names:\n  0: {CLASSES[0]}\n  1: {CLASSES[1]}\n")
    print("built", out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ingest", action="store_true")
    ap.add_argument("--variant", choices=["plain", "enhanced"])
    ap.add_argument("--aug", choices=["none", "paper", "v2"], default="paper")
    ap.add_argument("--copies", type=int, default=1)
    a = ap.parse_args()
    if a.ingest:
        ingest()
    if a.variant:
        build(a.variant, a.aug, a.copies)
