"""Choose R1_improved = the candidate with the highest VALIDATION mAP@0.5 (test is never used).

    python scripts/select_best.py B0_reconstructed_baseline E1_enhanced_input E2_night_aug E3_hires_640

Writes configs/R1_improved.yaml (a copy of the winner's config, renamed) and copies the weights
and evaluation outputs, so R1 is literally the selected model and not a retrained one.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def main(names: list[str]) -> None:
    scores = {n: json.loads((ROOT / "results" / n / "metrics.json").read_text())["val_mAP50"] for n in names}
    for n, s in scores.items():
        print(f"{n:28s} val mAP@0.5 = {s:.3f}")
    best = max(scores, key=scores.get)
    cfg = yaml.safe_load((ROOT / "configs" / f"{best}.yaml").read_text())
    cfg["name"] = "R1_improved"
    cfg["status"] = "NEW"
    cfg["notes"] = f"Selected model = {best} (highest validation mAP@0.5 among {', '.join(names)}). " + cfg.get("notes", "")
    (ROOT / "configs" / "R1_improved.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    shutil.copy(ROOT / "models" / f"{best}.pt", ROOT / "models" / "R1_improved.pt")
    dst = ROOT / "results" / "R1_improved"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(ROOT / "results" / best, dst)
    (dst / "SELECTED_FROM.txt").write_text(best + "\n")
    print("R1_improved =", best)


if __name__ == "__main__":
    main(sys.argv[1:])
