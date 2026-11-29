"""Train a Redline detector from a config file.

    python scripts/train.py configs/B0_reconstructed_baseline.yaml
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def main(cfg_path: str) -> None:
    from ultralytics import YOLO

    cfg = yaml.safe_load(Path(cfg_path).read_text())
    name = cfg.pop("name")
    last = ROOT / "runs" / name / "weights" / "last.pt"
    if "--resume" in sys.argv and last.exists():  # continue an interrupted run from its checkpoint
        t0 = time.time()
        YOLO(str(last)).train(resume=True)
        best = ROOT / "runs" / name / "weights" / "best.pt"
        (ROOT / "models").mkdir(exist_ok=True)
        shutil.copy(best, ROOT / "models" / f"{name}.pt")
        (ROOT / "runs" / name / "resumed.json").write_text(json.dumps({"resume_seconds": round(time.time() - t0)}))
        print("saved", ROOT / "models" / f"{name}.pt")
        return
    cfg.pop("status", None)
    cfg.pop("notes", None)
    cfg.pop("preprocess", None)
    data = ROOT / cfg.pop("data")
    model = YOLO(cfg.pop("model"))
    t0 = time.time()
    model.train(data=str(data), project=str(ROOT / "runs"), name=name, exist_ok=True,
                device="cpu", deterministic=True, plots=True, verbose=False, **cfg)
    best = ROOT / "runs" / name / "weights" / "best.pt"
    (ROOT / "models").mkdir(exist_ok=True)
    shutil.copy(best, ROOT / "models" / f"{name}.pt")
    (ROOT / "runs" / name / "train_time.json").write_text(json.dumps({"seconds": round(time.time() - t0)}))
    print("saved", ROOT / "models" / f"{name}.pt")


if __name__ == "__main__":
    main(sys.argv[1])
