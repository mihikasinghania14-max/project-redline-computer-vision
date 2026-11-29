# Model weights

Trained weights (`*.pt`, about 6 MB each for YOLOv8n) are **not committed to git**, for two reasons:

1. They are trained partly on ExDark images, whose terms allow non-commercial academic use only
   and forbid redistribution of the dataset; distributing weights publicly should be cleared
   with the ExDark licensor first.
2. Binary artefacts belong in a release, not in history.

Recommended: attach the `.pt` files to a **private** GitHub Release of this repository (or use Git
LFS) after deciding on point 1. Expected files:

| File | Config | Status |
|---|---|---|
| `B0_reconstructed_baseline.pt` | `configs/B0_reconstructed_baseline.yaml` | RECONSTRUCTED |
| `E1_enhanced_input.pt` | `configs/E1_enhanced_input.yaml` | NEW |
| `E2_night_aug.pt` | `configs/E2_night_aug.yaml` | NEW |
| `E3_hires_640.pt` | `configs/E3_hires_640.yaml` | NEW |
| `R1_improved.pt` | `configs/R1_improved.yaml` | NEW (selected on validation) |

Retrain any of them with `python scripts/train.py configs/<name>.yaml`.
