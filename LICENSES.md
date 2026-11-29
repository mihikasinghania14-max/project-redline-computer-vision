# Licensing

This repository contains material under different terms.

| Material | Owner | Terms |
|---|---|---|
| Source code (`redline/`, `scripts/`, `demo/`, `tests/`) | Mihika Singhania | **GNU AGPL-3.0** ([LICENSE](LICENSE)). Chosen for compatibility with Ultralytics YOLOv8, which is AGPL-3.0. |
| Documentation, revised paper, figures, result tables, annotation files (`docs/`, `paper/`, `results/`, `annotations/`, `impact/*.md`) | Mihika Singhania | **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/). |
| Fieldwork photographs (`impact/photos/`) | Mihika Singhania | **All rights reserved.** Not covered by either open licence. Identifiable people appear; ask before reuse. |
| `docs/figures/system_overview.png` | Mihika Singhania | CC BY 4.0, **except** the embedded fieldwork photograph (all rights reserved) and the embedded night dashcam frame and model output (CC BY 4.0, dlcv-ubmpl / Roboflow Universe). |
| `docs/figures/examples_r1.png`, `docs/figures/demo_screenshot.jpg` | Mihika Singhania | CC BY 4.0; contain CC BY 4.0 dashcam frames (dlcv-ubmpl / Roboflow Universe). |
| Original 2025 working paper | Mihika Singhania | Not included in this repository. Summarised in `docs/ORIGINAL_MODEL.md`. |
| Images in `dataset/images/` | Third parties | CC BY 4.0 (RVCE and dlcv-ubmpl night dashcam, Roboflow Universe); attribution per image in `dataset/MANIFEST.csv`. Labels in `dataset/`: CC BY 4.0, Mihika Singhania. |
| Example images in `demo/examples/` | Third parties | See `demo/examples/SOURCES.md`. RVCE images: CC BY 4.0 (Roboflow Universe, `rvce-bangalore`). |
| Trained model weights | Mihika Singhania | Not committed. Derived from Ultralytics COCO-pretrained weights (AGPL-3.0) and trained on ExDark images (non-commercial academic use only), so the weights inherit a **non-commercial research-use** restriction. |

## Third-party datasets (not redistributed)

| Dataset | Terms | Used for |
|---|---|---|
| RVCE Nighttime Vehicle Detection (Roboflow Universe) | CC BY 4.0 | Images; our own labels |
| ExDark (Loh & Chan, 2019) | ExDark Dataset Research Use Terms v1.0: non-commercial academic use, no redistribution | Images; our own labels (ExDark annotations were **not** used) |
| IRUVD (Ali, Sarkar & Das, 2023) | No licence published; treated as all rights reserved | Images; our own labels (IRUVD annotations were **not** used) |

Run `scripts/download_sources.py` to fetch the images yourself under each provider's terms.
The label files in `annotations/` are original work of this project and reference third-party
images only by file name.
