"""Run a trained Redline model on images or a video.

    python scripts/infer.py --model R1_improved --source path/to/image_or_folder_or_video --out outputs/
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline.inference import RedlineDetector, draw  # noqa: E402

VIDEO = {".mp4", ".avi", ".mov", ".mkv"}
IMAGE = {".jpg", ".jpeg", ".png", ".bmp"}


def run_video(det, src: Path, out: Path, stride: int) -> dict:
    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    vw = cv2.VideoWriter(str(out / f"{src.stem}_redline.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps / stride, (w, h))
    frames, i, last = [], 0, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % stride == 0:
            last = det(f)
            frames.append({"frame": i, "detections": [d.dict() for d in last]})
            vw.write(draw(f, last))
        i += 1
    vw.release()
    return {"video": src.name, "frames_analysed": len(frames), "frames": frames}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="R1_improved")
    ap.add_argument("--source", required=True)
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--conf", type=float, default=None)
    ap.add_argument("--stride", type=int, default=5, help="analyse every Nth video frame")
    a = ap.parse_args()
    det = RedlineDetector(a.model, a.conf)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    src = Path(a.source)
    files = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.suffix.lower() in IMAGE | VIDEO)
    report = []
    for p in files:
        if p.suffix.lower() in VIDEO:
            report.append(run_video(det, p, out, a.stride))
            continue
        img = cv2.imread(str(p))
        dets = det(img)
        cv2.imwrite(str(out / f"{p.stem}_redline.jpg"), draw(img, dets))
        report.append({"image": p.name, "detections": [d.dict() for d in dets],
                       "flagged_no_reflector": sum(d.flagged for d in dets)})
    (out / "detections.json").write_text(json.dumps({"model": a.model, "conf": det.conf, "results": report}, indent=1))
    print(f"{len(files)} inputs -> {out}")
