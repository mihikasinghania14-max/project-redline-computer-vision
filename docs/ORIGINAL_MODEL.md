# The original (2025) model, as reported

Status label used in this repository: **ORIGINAL, UNVERIFIED**. Everything below is transcribed
from the working paper "A Deep Learning Approach to Rear Reflector Detection for Low-Light Road
Safety in India" (M. Singhania, July 2025 draft). None of it can be re-run, because the images,
annotations, code and weights from 2025 no longer exist (see [AUDIT.md](AUDIT.md)).

## What the paper reports

| Item | As reported |
|---|---|
| Task | Classify vehicle rear profiles as "safe" (reflector present) or "unsafe" (reflector absent) |
| Model | YOLOv8 (variant n/s/m/l/x not stated) |
| Input size | 416 x 416 |
| Loss | "Objectness + GIoU + Class loss" |
| Anchors | "Prioritised elongated shapes (truck rears, wide profiles)" |
| Dataset | ~850 images: RVCE ~400 (night), IRUVD ~300 (mixed), ExDark ~100 (low-light), PVDN ~50 (night rural) |
| Annotation | Manual, LabelImg, "reflector present" / "reflector absent" |
| Augmentation | Brightness reduction, Gaussian blur, synthetic glare, contrast reduction, noise. No parameters. |
| Training settings | Not reported (epochs, batch size, optimiser, learning rate, seed, split) |

### Table 2 of the paper (performance by dataset)

| Dataset | Precision | IoU | "Visibility Score" |
|---|---|---|---|
| RVCE Nighttime | 0.81 | 0.70 | 0.77 |
| IRUVD | 0.75 | 0.65 | 0.70 |
| PVDN | 0.68 | 0.58 | 0.60 |
| ExDark | 0.73 | 0.63 | 0.68 |

### Table 3 of the paper (confidence vs "lux")

| Brightness (lux, simulated) | Mean detection confidence |
|---|---|
| 0 | 0.45 |
| 10 | 0.52 |
| 20 | 0.63 |
| 30 | 0.70 |
| 40 | 0.78 |
| 50 | 0.84 |

### Table 1 of the paper (reflector absence by vehicle type, "sampled from IRUVD")

| Vehicle | Present % | Absent % |
|---|---|---|
| Car | 85 | 15 |
| Motorbike | 30 | 70 |
| Truck | 50 | 50 |
| Rickshaw | 15 | 85 |

Sample sizes are not given.

## How to read these numbers today

1. **Precision 0.81** is a single operating point. Recall, F1, mAP, the confidence threshold,
   the IoU criterion and the number of test images are all unreported. A detector can reach
   high precision by predicting very little. It cannot be compared with the reconstructed
   results in this repository as like-for-like.
2. **"IoU"** in Table 2 is undefined (mean IoU of matched boxes is the most likely reading).
3. **"Visibility Score"** is defined later in the paper as 0.6 x brightness + 0.4 x confidence.
   The paper's own worked example (brightness 0.173, confidence 0.65) evaluates to **0.364**, not
   the printed 0.283.
4. **Lux.** Images cannot be set to a lux value by editing their brightness. The x-axis of
   Table 3 is a brightness setting. The reconstruction repeats this experiment with an honest
   axis ("relative exposure") in `scripts/darkness_sweep.py`.
5. **Model description.** "Objectness" loss and anchor tuning belong to YOLOv5, not YOLOv8
   (which is anchor-free and uses CIoU + DFL box losses with BCE classification). The
   reconstruction uses YOLOv8 because that is the model named throughout the paper.
6. **Source suitability.** PVDN images are grayscale views of oncoming vehicles, so they cannot
   show red rear reflectors. The RVCE Roboflow set is mostly daytime and grayscale stock images
   of non-Indian cars (see AUDIT.md §3.2, items 12 and 13).

## Anecdotes that could not be verified

* "Image 612 produced a false positive involving a cow." No record of this exists in the paper,
  its review comments, or any other project file. It is therefore not reported as a result.
  If the image is found, add it here with its source and the model output.
