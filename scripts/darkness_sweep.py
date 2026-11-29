"""Controlled re-run of the paper's "confidence vs lux" experiment (Table 3 / Figure 6).

The original varied image brightness and labelled the axis in lux. Image brightness is not
illuminance, so this re-run labels the axis honestly as RELATIVE EXPOSURE: each test image is
darkened in linear light by a factor (1, 1/2, 1/4, ...) with sensor-like noise, and precision,
recall, F1, mAP@0.5 and mean confidence of true positives are measured at each level.

    python scripts/darkness_sweep.py B0_reconstructed_baseline R1_improved
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline import manifest  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from evaluate import load_gt, predict  # noqa: E402

from redline import CLASSES  # noqa: E402
from redline.augment import darken  # noqa: E402
from redline.enhance import enhance  # noqa: E402
from redline.metrics import iou, summary  # noqa: E402

EXPOSURES = [1.0, 0.5, 0.25, 0.125, 0.0625, 0.03125]
MODE = "heldout" if "--heldout" in sys.argv else "linear"


def heldout_darken(img, e, rng):
    """Degradation NOT used in any training augmentation (audit correction): scale the
    gamma-encoded pixel values directly (no linearisation), add Poisson shot noise at a fixed
    photon budget, then JPEG-compress at quality 60. Lets the sweep test generalisation rather
    than reproduce E2/E4's own training transform (redline.augment.darken)."""
    x = img.astype(np.float32) * e
    photons = 40.0
    x = rng.poisson(np.clip(x, 0, 255) / 255.0 * photons).astype(np.float32) / photons * 255.0
    ok, enc = cv2.imencode(".jpg", np.clip(x, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 60])
    return cv2.imdecode(enc, cv2.IMREAD_COLOR)


def run(name: str) -> list[dict]:
    from ultralytics import YOLO

    cfg = yaml.safe_load((ROOT / "configs" / f"{name}.yaml").read_text())
    thr = json.loads((ROOT / "results" / name / "metrics.json").read_text())["conf_thr"]
    model = YOLO(str(ROOT / "models" / f"{name}.pt"))
    sizes = {u: (c["width"], c["height"]) for u, c in manifest.load().items()}
    plain = ROOT / "data" / "yolo" / "plain_paper"  # test split is never augmented or enhanced here
    gt = load_gt("test")
    rows = []
    for e in EXPOSURES:
        rng = np.random.default_rng(7)

        def tf(img, e=e, rng=rng):
            if e == 1.0:
                x = img
            elif MODE == "heldout":
                x = heldout_darken(img, e, rng)
            else:
                x = darken(img, e, read_noise=0.004, rng=rng)
            return enhance(x) if cfg.get("preprocess") == "enhance" else x

        pr = predict(model, plain, "test", list(gt), sizes, transform=tf, imgsz=cfg["imgsz"])
        s = summary(gt, pr, CLASSES, thr)
        tp_conf = [p.conf for u, ps in pr.items() for p in ps if p.conf >= thr
                   and any(g.cls == p.cls and iou(p.xyxy, g.xyxy) >= 0.5 for g in gt[u])]
        rows.append({"exposure": e, "stops": -np.log2(e), "precision": s["precision"], "recall": s["recall"],
                     "f1": s["f1"], "mAP50": s["mAP50"], "mean_tp_conf": float(np.mean(tp_conf)) if tp_conf else float("nan"),
                     "recall_present": s["per_class"]["reflector_present"]["recall"],
                     "recall_absent": s["per_class"]["reflector_absent"]["recall"]})
        print(name, rows[-1])
    return rows


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    suffix = "" if MODE == "linear" else "_heldout"
    allr = {n: run(n) for n in names}
    out = ROOT / "results"
    (out / f"darkness_sweep{suffix}.json").write_text(json.dumps(allr, indent=1))
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.4))
    for n, rows in allr.items():
        x = [r["stops"] for r in rows]
        for ax, k in zip(axs, ("recall", "precision", "mAP50")):
            ax.plot(x, [r[k] for r in rows], marker="o", label=n)
            ax.set_title(k)
            ax.set_xlabel("stops darker than original (exposure = 2^-x)")
            ax.set_ylim(0, 1)
            ax.grid(alpha=0.3)
    axs[0].legend(fontsize=8)
    kind = " - held-out degradation" if MODE == "heldout" else " - same transform as E2/E4 training"
    fig.suptitle("Synthetic darkening sweep on the test split (not lux)" + kind, fontsize=10)
    fig.tight_layout()
    (out / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "figures" / f"darkness_sweep{suffix}.png", dpi=150)
