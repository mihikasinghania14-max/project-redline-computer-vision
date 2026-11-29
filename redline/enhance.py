"""Low-light pre-processing used in the improvement experiments (NEW, not in the original paper)."""
from __future__ import annotations

import cv2
import numpy as np


def clahe_lab(img: np.ndarray, clip: float = 2.0, tiles: int = 8) -> np.ndarray:
    """Contrast-limited adaptive histogram equalisation on the L channel only.

    Working on L (not on B, G, R separately) keeps the hue of red reflectors unchanged.
    """
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    lum, a, b = cv2.split(lab)
    lum = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tiles, tiles)).apply(lum)
    return cv2.cvtColor(cv2.merge([lum, a, b]), cv2.COLOR_LAB2BGR)


def adaptive_gamma(img: np.ndarray, target_mean: float = 0.35) -> np.ndarray:
    """Global gamma that moves the mean luminance towards ``target_mean`` (only ever brightens)."""
    y = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    m = float(np.clip(y.mean(), 1e-3, 0.999))
    g = np.log(target_mean) / np.log(m)
    g = float(np.clip(g, 0.35, 1.0))
    lut = np.array([((i / 255.0) ** g) * 255 for i in range(256)], np.uint8)
    return cv2.LUT(img, lut)


def enhance(img: np.ndarray) -> np.ndarray:
    """Default enhancement: adaptive gamma followed by CLAHE on luminance."""
    return clahe_lab(adaptive_gamma(img))
