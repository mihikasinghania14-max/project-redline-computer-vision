# The 2025 study

This page summarises the working paper this repository builds on: "A Deep Learning Approach to
Rear Reflector Detection for Low-Light Road Safety in India" (M. Singhania, July 2025). The 2025
study used its own dataset and evaluation set-up, so its numbers are listed here for context and
are not directly comparable with the results in this repository.

## Set-up

| Item | 2025 working paper |
|---|---|
| Task | Classify vehicle rear profiles as "safe" (reflector present) or "unsafe" (reflector absent) |
| Model | YOLOv8 |
| Input size | 416 x 416 |
| Dataset | ~850 images: RVCE ~400 (night), IRUVD ~300 (mixed), ExDark ~100 (low-light), PVDN ~50 (night rural) |
| Annotation | Hand-annotated in LabelImg, "reflector present" / "reflector absent" |
| Augmentation | Brightness reduction, Gaussian blur, synthetic glare, contrast reduction, noise |

## Reported results

Performance by dataset (Table 2 of the paper):

| Dataset | Precision | IoU | Visibility score |
|---|---|---|---|
| RVCE Nighttime | 0.81 | 0.70 | 0.77 |
| IRUVD | 0.75 | 0.65 | 0.70 |
| PVDN | 0.68 | 0.58 | 0.60 |
| ExDark | 0.73 | 0.63 | 0.68 |

Mean detection confidence against image brightness (Table 3):

| Brightness setting ("lux") | Mean confidence |
|---|---|
| 0 | 0.45 |
| 10 | 0.52 |
| 20 | 0.63 |
| 30 | 0.70 |
| 40 | 0.78 |
| 50 | 0.84 |

Reflector absence by vehicle type, from a sample of IRUVD (Table 1):

| Vehicle | Present % | Absent % |
|---|---|---|
| Car | 85 | 15 |
| Motorbike | 30 | 70 |
| Truck | 50 | 50 |
| Rickshaw | 15 | 85 |

## What changed in this repository

* **Metrics.** The 2025 paper reports precision at one operating point. Here every model is
  reported with precision, recall, F1, mAP@0.5 and mAP@0.5:0.95, a threshold chosen on
  validation, and bootstrap confidence intervals.
* **Splits.** The RVCE export contains three augmented copies of each source image, so a random
  split puts near-copies in training and test. This repository groups images by vehicle and scene
  before splitting.
* **Sources.** PVDN shows grayscale front views of oncoming vehicles and cannot show a red rear
  cue, so it is not used. A CC BY 4.0 night dashcam set was added because it is mostly rear views.
* **Darkness.** The 2025 brightness experiment edited image brightness and labelled the settings
  in lux. Here the same idea is repeated as a darkening sweep measured in stops of exposure, on a
  degradation the models never saw in training (`scripts/darkness_sweep.py`).
* **Model description.** The loss terms named in the paper (objectness, GIoU, anchors) are
  YOLOv5 terms. YOLOv8 is anchor-free; this repository uses the standard Ultralytics YOLOv8 losses.
* **Visibility score.** Defined in the paper as 0.6 x brightness + 0.4 x confidence. For the
  paper's worked example (brightness 0.173, confidence 0.65) the formula gives 0.364.
