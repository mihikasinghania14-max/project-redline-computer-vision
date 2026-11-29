"""Assemble the organised Redline dataset in dataset/ (YOLO + LabelImg layout, split by train/val/test).

    python scripts/assemble_dataset.py          # repository build: CC BY 4.0 images + all labels
    python scripts/assemble_dataset.py --all    # local build: also copy ExDark/IRUVD images you downloaded

Images are copied unmodified from data/raw (fetched by scripts/download_sources.py). ExDark and
IRUVD images may not be redistributed, so the repository build contains their labels but not their
pixels; `--all` fills them in on your own machine after downloading.
"""
from __future__ import annotations

import csv
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import CLASSES, manifest  # noqa: E402
from redline.annotate import yolo_line  # noqa: E402

OUT = ROOT / "dataset"
REDISTRIBUTABLE = {"rvce": "CC BY 4.0", "dashcam": "CC BY 4.0"}
OTHER = {"exdark": "ExDark research terms (no redistribution)", "iruvd": "no licence published (no redistribution)"}
URL = {"rvce": "https://universe.roboflow.com/rvce-bangalore/nighttime-vehicle-detection",
       "dashcam": "https://universe.roboflow.com/dlcv-ubmpl/night-vehicle-0loxh",
       "exdark": "https://github.com/cs-chan/Exclusively-Dark-Image-Dataset",
       "iruvd": "https://github.com/IRUVD/IRUVD"}


def main(copy_all: bool) -> None:
    sel = manifest.load()
    split = {r["uid"]: r["split"] for r in csv.DictReader(open(ROOT / "annotations/splits.csv"))}
    boxes = defaultdict(list)
    for r in csv.DictReader(open(ROOT / "annotations/labels.csv")):
        if r["image_kept"] == "1" and r["code"] in ("P", "A"):
            boxes[r["uid"]].append((0 if r["code"] == "P" else 1, [float(r[k]) for k in ("x1", "y1", "x2", "y2")]))
    for sub in ("images", "labels", "annotations_voc"):
        for s in ("train", "val", "test"):
            (OUT / sub / s).mkdir(parents=True, exist_ok=True)
    rows, counts = [], Counter()
    for uid in sorted(boxes):
        c, s = sel[uid], split[uid]
        stem = uid.replace("/", "__")
        src = Path(c["path"])
        (OUT / "labels" / s / f"{stem}.txt").write_text(
            "\n".join(yolo_line(k, xy, c["width"], c["height"]) for k, xy in boxes[uid]) + "\n")
        shutil.copy(ROOT / "annotations/voc" / f"{stem}.xml", OUT / "annotations_voc" / s / f"{stem}.xml")
        in_repo = c["source"] in REDISTRIBUTABLE
        if (in_repo or copy_all) and src.exists():
            shutil.copy(src, OUT / "images" / s / f"{stem}{src.suffix.lower()}")
        counts[(s, "in_repo" if in_repo else "fetch")] += 1
        rows.append({"image": f"{stem}{src.suffix.lower()}", "split": s, "source": c["source"],
                     "licence": REDISTRIBUTABLE.get(c["source"]) or OTHER[c["source"]],
                     "image_in_repository": "yes" if in_repo else "no (run download_sources.py, then assemble_dataset.py --all)",
                     "original_file": src.name, "source_url": URL[c["source"]],
                     "marked_rears": sum(k == 0 for k, _ in boxes[uid]), "unmarked_rears": sum(k == 1 for k, _ in boxes[uid])})
    with open(OUT / "MANIFEST.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "classes.txt").write_text("\n".join(CLASSES) + "\n")
    (OUT / "data.yaml").write_text("path: .\ntrain: images/train\nval: images/val\ntest: images/test\n"
                                   f"names:\n  0: {CLASSES[0]}\n  1: {CLASSES[1]}\n")
    print(f"{len(rows)} annotated images; per split and availability: {dict(counts)}")


if __name__ == "__main__":
    main("--all" in sys.argv)
