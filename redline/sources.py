"""Enumerate candidate images from the public sources, with stable IDs and lighting stats."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".JPG", ".JPEG", ".PNG"}
_RF = re.compile(r"_(jpe?g|png|bmp)\.rf\.[0-9a-f]+$", re.I)


@dataclass
class Candidate:
    uid: str          # stable id, e.g. "rvce/009f5d9b064f2d64"
    source: str       # rvce | exdark | iruvd
    path: str         # absolute path to the image file
    width: int
    height: int
    mean_luma: float  # mean of Y channel, 0..255
    p90_luma: float   # 90th percentile of Y
    is_gray: bool     # colour channels identical (grayscale stored as RGB)

    def dict(self):
        return asdict(self)


def luma_stats(img: np.ndarray) -> tuple[float, float, bool]:
    y = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)[..., 0]
    b, g, r = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    gray = bool(np.mean(np.abs(b - g)) < 2 and np.mean(np.abs(g - r)) < 2)
    return float(y.mean()), float(np.percentile(y, 90)), gray


def rvce_group_key(name: str) -> str:
    """Roboflow names augmented copies ``<src>_jpg.rf.<hash>.jpg``; group them by ``<src>``."""
    return _RF.sub("", Path(name).stem)


def iter_sources(raw: Path):
    """Yield (source, group_key, path) for every candidate file, one per unique source image."""
    seen: set[str] = set()
    for p in sorted((raw / "rvce").glob("*/images/*")):
        if p.suffix not in IMG_EXT:
            continue
        k = rvce_group_key(p.name)
        if k in seen:
            continue
        seen.add(k)
        yield "rvce", k, p
    # Bicycle is excluded: ExDark bicycles are mostly parked or ridden Western bicycles with no
    # rear-marking context comparable to the paper's vehicle classes.
    for cls in ("Car", "Bus", "Motorbike"):
        for p in sorted((raw / "exdark").rglob(f"{cls}/*")):
            if p.suffix in IMG_EXT:
                yield "exdark", f"{cls}/{p.stem}", p
    seen_d: set[str] = set()
    for p in sorted((raw / "dashcam").glob("*/images/*")):
        if p.suffix not in IMG_EXT:
            continue
        k = rvce_group_key(p.name)
        if k in seen_d:
            continue
        seen_d.add(k)
        yield "dashcam", k, p
    for p in sorted((raw / "iruvd").rglob("*")):
        if p.suffix in IMG_EXT:
            yield "iruvd", p.stem, p


def build_candidates(raw: Path) -> list[Candidate]:
    out = []
    for src, key, p in iter_sources(raw):
        img = cv2.imread(str(p))
        if img is None:
            continue
        m, p90, gray = luma_stats(img)
        out.append(Candidate(f"{src}/{key}", src, str(p), img.shape[1], img.shape[0], m, p90, gray))
    return out
