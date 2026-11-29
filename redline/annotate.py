"""Model-assisted manual annotation.

Workflow (reconstruction of the paper's LabelImg step; see docs/DATASET_CARD.md):

1. ``propose``: a COCO-pretrained YOLOv8 proposes vehicle boxes (bicycle, car, motorcycle, bus,
   truck). It never assigns the reflector class.
2. ``sheets``: every proposal is cropped (with context padding) onto numbered review sheets.
3. A reviewer inspects each tile and records one code per tile (see ``CODES``).
4. ``ingest``: codes are joined back to boxes and exported as YOLO TXT and Pascal VOC XML.
   The VOC files open directly in LabelImg, so any label can be inspected and corrected there.

Box coordinates come from the proposal model; the reviewer accepts or rejects each box and
assigns the class. Box edges were not hand-adjusted.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import cv2
import numpy as np

from . import CLASSES
from .sheets import contact_sheet

COCO_VEHICLES = {1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

# Review codes. Upper case = ordinary vehicle; lower case = auto/e/cycle-rickshaw or similar
# three-wheeler / informal carrier (the paper's vehicles of concern).
CODES = {
    "P": "rear visible, red reflector / retroreflective tape / red rear marking visible",
    "A": "rear visible, no red rear conspicuity marking visible",
    "U": "rear visible but reflector status cannot be judged (too small, blurred, occluded)",
    "F": "front or side view, not a rear profile (left unlabelled)",
    "X": "not a vehicle, duplicate box, or box badly misplaced (discarded)",
}
VALID = set("PAUFX") | set("pau")


def propose(cands: list[dict], weights: str, out_json: Path, conf: float = 0.25,
            min_area: float = 0.004, max_per_image: int = 4, imgsz: int = 640) -> list[dict]:
    from ultralytics import YOLO

    model = YOLO(weights)
    props = []
    for i, c in enumerate(cands):
        r = model.predict(c["path"], imgsz=imgsz, conf=conf, classes=list(COCO_VEHICLES), verbose=False)[0]
        h, w = r.orig_shape
        boxes = []
        for xyxy, cl, cf in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist()):
            x1, y1, x2, y2 = xyxy
            area = (x2 - x1) * (y2 - y1) / (w * h)
            if area < min_area:
                continue
            boxes.append({"xyxy": [round(v, 1) for v in xyxy], "coco": COCO_VEHICLES[int(cl)],
                          "conf": round(cf, 3), "area": round(area, 4)})
        boxes.sort(key=lambda b: -b["area"])
        for j, b in enumerate(boxes[:max_per_image]):
            props.append({"crop_id": f"{c['uid']}#{j}", "uid": c["uid"], "path": c["path"], **b})
        if (i + 1) % 200 == 0:
            print(f"  proposals: {i + 1}/{len(cands)} images, {len(props)} boxes")
    out_json.write_text(json.dumps(props, indent=1))
    return props


def crop_with_box(img: np.ndarray, xyxy, pad: float = 0.15) -> np.ndarray:
    h, w = img.shape[:2]
    x1, y1, x2, y2 = xyxy
    bw, bh = x2 - x1, y2 - y1
    X1, Y1 = int(max(0, x1 - pad * bw)), int(max(0, y1 - pad * bh))
    X2, Y2 = int(min(w, x2 + pad * bw)), int(min(h, y2 + pad * bh))
    crop = img[Y1:Y2, X1:X2].copy()
    cv2.rectangle(crop, (int(x1 - X1), int(y1 - Y1)), (int(x2 - X1), int(y2 - Y1)), (0, 255, 0), 1)
    return crop


def make_sheets(props: list[dict], out_dir: Path, per_sheet: int = 48, cols: int = 8,
                tile: int = 180, gamma: float = 0.6) -> list[Path]:
    """Write numbered crop sheets plus an index CSV mapping (sheet, tile) -> crop_id."""
    out_dir.mkdir(parents=True, exist_ok=True)
    index_rows, sheets = [], []
    cache: dict[str, np.ndarray] = {}
    for s in range(0, len(props), per_sheet):
        chunk = props[s : s + per_sheet]
        tiles, labels = [], []
        for k, p in enumerate(chunk):
            if p["path"] not in cache:
                cache.clear()
                cache[p["path"]] = cv2.imread(p["path"])
            tiles.append(crop_with_box(cache[p["path"]], p["xyxy"]))
            labels.append(f"{k:02d} {p['coco'][:4]}")
            index_rows.append({"sheet": s // per_sheet, "tile": k, "crop_id": p["crop_id"]})
        sheets.append(contact_sheet(tiles, labels, out_dir / f"sheet_{s // per_sheet:03d}.jpg",
                                    cols=cols, tile=tile, gamma=gamma))
    with open(out_dir / "index.csv", "w", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=["sheet", "tile", "crop_id"])
        wtr.writeheader()
        wtr.writerows(index_rows)
    return sheets


def read_decisions(path: Path) -> dict[int, str]:
    """Decisions file: one line per sheet, ``<sheet_no> <codes>``; '#' starts a comment."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        sheet, codes = line.split(maxsplit=1)
        codes = codes.replace(" ", "")
        bad = set(codes) - VALID
        if bad:
            raise ValueError(f"sheet {sheet}: invalid codes {bad}")
        out[int(sheet)] = codes
    return out


def join_decisions(sheet_dir: Path, decisions: dict[int, str], props: list[dict]) -> list[dict]:
    by_id = {p["crop_id"]: p for p in props}
    rows = list(csv.DictReader(open(sheet_dir / "index.csv")))
    labelled = []
    for r in rows:
        s, t = int(r["sheet"]), int(r["tile"])
        if s not in decisions:
            continue
        codes = decisions[s]
        if t >= len(codes):
            raise ValueError(f"sheet {s} has {len(codes)} codes but tile {t} exists")
        p = dict(by_id[r["crop_id"]])
        code = codes[t]
        p["code"] = code.upper()
        p["rickshaw"] = code.islower()
        labelled.append(p)
    return labelled


def write_voc(img_path: Path, size: tuple[int, int], objs: list[tuple[str, list[float]]], out: Path) -> None:
    w, h = size
    ann = ET.Element("annotation")
    ET.SubElement(ann, "folder").text = img_path.parent.name
    ET.SubElement(ann, "filename").text = img_path.name
    sz = ET.SubElement(ann, "size")
    for k, v in (("width", w), ("height", h), ("depth", 3)):
        ET.SubElement(sz, k).text = str(v)
    for name, (x1, y1, x2, y2) in objs:
        o = ET.SubElement(ann, "object")
        ET.SubElement(o, "name").text = name
        ET.SubElement(o, "pose").text = "Unspecified"
        ET.SubElement(o, "truncated").text = "0"
        ET.SubElement(o, "difficult").text = "0"
        bb = ET.SubElement(o, "bndbox")
        for k, v in (("xmin", x1), ("ymin", y1), ("xmax", x2), ("ymax", y2)):
            ET.SubElement(bb, k).text = str(int(round(v)))
    ET.indent(ann)
    out.write_bytes(ET.tostring(ann))


def yolo_line(cls: int, xyxy, w: int, h: int) -> str:
    x1, y1, x2, y2 = xyxy
    return f"{cls} {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}"


CODE_TO_CLASS = {"P": 0, "A": 1}
assert [CLASSES[i] for i in (0, 1)] == ["reflector_present", "reflector_absent"]
