"""Inference helpers shared by the CLI and the demo app."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np
import yaml

from . import CLASSES
from .enhance import enhance

ROOT = Path(__file__).resolve().parents[1]
COLOURS = {0: (80, 200, 80), 1: (40, 40, 235)}  # BGR: present = green, absent = red
DISPLAY = {0: "reflector present", 1: "NO REFLECTOR"}


@dataclass
class Detection:
    cls: int
    label: str
    conf: float
    xyxy: list[float]
    flagged: bool  # True = potentially lacking a rear reflector

    def dict(self):
        return asdict(self)


class RedlineDetector:
    def __init__(self, name: str, conf: float | None = None):
        from ultralytics import YOLO

        cfg = yaml.safe_load((ROOT / "configs" / f"{name}.yaml").read_text())
        self.name = name
        self.imgsz = cfg["imgsz"]
        self.preprocess = cfg.get("preprocess", "none")
        self.model = YOLO(str(ROOT / "models" / f"{name}.pt"))
        mpath = ROOT / "results" / name / "metrics.json"
        if conf is None and mpath.exists():
            import json

            conf = json.loads(mpath.read_text())["conf_thr"]  # validation-selected threshold
        self.conf = conf if conf is not None else 0.25

    def __call__(self, img_bgr: np.ndarray, conf: float | None = None) -> list[Detection]:
        x = enhance(img_bgr) if self.preprocess == "enhance" else img_bgr
        r = self.model.predict(x, imgsz=self.imgsz, conf=conf if conf is not None else self.conf, iou=0.6, verbose=False)[0]
        out = []
        for b, c, cf in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist()):
            c = int(c)
            out.append(Detection(c, CLASSES[c], round(cf, 3), [round(v, 1) for v in b], c == 1))
        return out


def draw(img_bgr: np.ndarray, dets: list[Detection]) -> np.ndarray:
    out = img_bgr.copy()
    h, w = out.shape[:2]
    t = max(1, round(min(h, w) / 300))
    for d in dets:
        x1, y1, x2, y2 = map(int, d.xyxy)
        col = COLOURS[d.cls]
        cv2.rectangle(out, (x1, y1), (x2, y2), col, 2 * t)
        txt = f"{DISPLAY[d.cls]} {d.conf:.2f}"
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.45 * t, t)
        lx = max(0, min(x1, w - tw - 4))           # keep the label inside the image
        ly = y1 if y1 - th - 6 >= 0 else y2 + th + 6  # put it below the box if no room above
        cv2.rectangle(out, (lx, ly - th - 6), (lx + tw + 4, ly), col, -1)
        cv2.putText(out, txt, (lx + 2, ly - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45 * t, (255, 255, 255), t, cv2.LINE_AA)
    return out
