"""Night-time photometric augmentations.

The original paper names five operations without parameters: brightness reduction, Gaussian
blur, contrast reduction, synthetic glare and noise. The parameter ranges below are
RECONSTRUCTED choices, chosen to produce visibly darker, softer and glarier images without
destroying red reflector cues. All randomness is seeded so augmented sets are reproducible.

``darken`` is also used for the exposure sweep (see scripts/darkness_sweep.py). It scales
linear-light intensity, which is the closest image-space analogue to reducing scene
illuminance; it is NOT a lux measurement.
"""
from __future__ import annotations

import cv2
import numpy as np

_SRGB_LUT_CACHE: dict[float, np.ndarray] = {}


def _to_linear(img: np.ndarray) -> np.ndarray:
    x = img.astype(np.float32) / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0, 1)
    x = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return (x * 255 + 0.5).astype(np.uint8)


def darken(img: np.ndarray, exposure: float, read_noise: float = 0.0, rng=None) -> np.ndarray:
    """Scale linear intensity by ``exposure`` (1 = unchanged, 0.25 = two stops darker).

    Optional ``read_noise`` adds Gaussian sensor noise in linear space, which is what makes real
    dark images grainy rather than merely dim.
    """
    lin = _to_linear(img) * exposure
    if read_noise > 0:
        rng = rng or np.random.default_rng(0)
        lin = lin + rng.normal(0, read_noise, lin.shape).astype(np.float32)
    return _to_srgb(lin)


def gaussian_blur(img: np.ndarray, sigma: float) -> np.ndarray:
    return cv2.GaussianBlur(img, (0, 0), sigma) if sigma > 0 else img


def contrast(img: np.ndarray, factor: float) -> np.ndarray:
    m = img.reshape(-1, 3).mean(0)
    return np.clip((img.astype(np.float32) - m) * factor + m, 0, 255).astype(np.uint8)


def add_glare(img: np.ndarray, rng, n: int = 2, strength: float = 0.9, size: float = 0.12) -> np.ndarray:
    """Headlight-style glare: bright warm-white blooms with a soft halo and a faint veil."""
    h, w = img.shape[:2]
    out = img.astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(n):
        cx, cy = rng.uniform(0.05, 0.95) * w, rng.uniform(0.3, 0.9) * h
        r = rng.uniform(0.5, 1.5) * size * max(h, w)
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)
        bloom = np.exp(-d2 * 4) + 0.25 * np.exp(-d2 * 0.6)
        colour = np.array([220, 240, 255], np.float32)  # BGR, slightly warm white
        out += strength * bloom[..., None] * colour
    veil = rng.uniform(0, 12)
    out += veil
    return np.clip(out, 0, 255).astype(np.uint8)


def gaussian_noise(img: np.ndarray, rng, sigma: float) -> np.ndarray:
    return np.clip(img.astype(np.float32) + rng.normal(0, sigma, img.shape), 0, 255).astype(np.uint8)


def paper_augment(img: np.ndarray, rng) -> np.ndarray:
    """One random draw of the paper's augmentation family (reconstructed parameters)."""
    out = img
    if rng.random() < 0.8:
        out = darken(out, rng.uniform(0.2, 0.7))
    if rng.random() < 0.5:
        out = gaussian_blur(out, rng.uniform(0.5, 1.8))
    if rng.random() < 0.5:
        out = contrast(out, rng.uniform(0.55, 0.9))
    if rng.random() < 0.4:
        out = add_glare(out, rng, n=int(rng.integers(1, 3)), strength=rng.uniform(0.4, 1.0))
    if rng.random() < 0.5:
        out = gaussian_noise(out, rng, rng.uniform(3, 10))
    return out


def night_augment_v2(img: np.ndarray, rng) -> np.ndarray:
    """NEW (improvement experiment): physically motivated low-light + glare model.

    Darkening happens in linear light with signal-dependent noise, glare is added *after*
    darkening (headlights do not get dimmer when the scene does), and blur is motion-like.
    """
    out = img
    if rng.random() < 0.9:
        out = darken(out, rng.uniform(0.05, 0.6), read_noise=rng.uniform(0.002, 0.012), rng=rng)
    if rng.random() < 0.5:
        out = add_glare(out, rng, n=int(rng.integers(1, 4)), strength=rng.uniform(0.5, 1.2),
                        size=rng.uniform(0.06, 0.16))
    if rng.random() < 0.3:
        k = int(rng.integers(3, 9))
        kernel = np.zeros((k, k), np.float32)
        kernel[k // 2, :] = 1.0 / k
        out = cv2.filter2D(out, -1, kernel)
    if rng.random() < 0.3:
        q = int(rng.integers(35, 80))
        ok, enc = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, q])
        out = cv2.imdecode(enc, cv2.IMREAD_COLOR)
    return out
