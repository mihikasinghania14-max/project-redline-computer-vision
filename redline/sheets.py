"""Contact sheets used for visual (manual) review and annotation.

Each tile is numbered so a reviewer can record a decision per tile in a CSV.
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np


def _fit(img: np.ndarray, size: int) -> np.ndarray:
    h, w = img.shape[:2]
    s = size / max(h, w)
    img = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((size, size, 3), np.uint8)
    y0, x0 = (size - img.shape[0]) // 2, (size - img.shape[1]) // 2
    canvas[y0 : y0 + img.shape[0], x0 : x0 + img.shape[1]] = img
    return canvas


def contact_sheet(
    tiles: Sequence[np.ndarray],
    labels: Sequence[str],
    out: Path,
    cols: int = 5,
    tile: int = 256,
    gamma: float | None = None,
) -> Path:
    """Write a numbered grid of tiles. ``gamma`` < 1 brightens dark images for review only."""
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.full((rows * (tile + 22), cols * tile, 3), 30, np.uint8)
    lut = None
    if gamma:
        lut = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)], np.uint8)
    for i, (t, lab) in enumerate(zip(tiles, labels)):
        im = _fit(t, tile)
        if lut is not None:
            im = cv2.LUT(im, lut)
        r, c = divmod(i, cols)
        y, x = r * (tile + 22), c * tile
        sheet[y + 22 : y + 22 + tile, x : x + tile] = im
        cv2.putText(sheet, lab, (x + 4, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
        cv2.rectangle(sheet, (x, y + 22), (x + tile - 1, y + 22 + tile - 1), (80, 80, 80), 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out
