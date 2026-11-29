# Results

All numbers below are on the dataset described in docs/DATASET_CARD.md. They are not directly
comparable with the 2025 paper, which used a different dataset and evaluation set-up.

Test split only. Confidence threshold chosen on the validation split (max pooled F1) and
applied unchanged to test. P/R/F1 are pooled (micro) over all labelled rears; mAP is the mean
of the two per-class APs. Brackets: 95% bootstrap CI over test images (500 resamples).

| Model | Status | Input | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 | thr | val mAP@0.5 |
|---|---|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | RECONSTRUCTED | 416 | 0.69 [0.57, 0.84] | 0.63 [0.51, 0.75] | 0.66 [0.55, 0.76] | 0.45 [0.37, 0.63] | 0.36 | 0.32 | 0.58 |
| `E1_enhanced_input` | NEW | 416 | 0.67 [0.54, 0.82] | 0.69 [0.56, 0.81] | 0.68 [0.57, 0.80] | 0.44 [0.36, 0.65] | 0.37 | 0.11 | 0.69 |
| `E2_night_aug` | NEW | 416 | 0.69 [0.59, 0.84] | 0.55 [0.41, 0.69] | 0.61 [0.50, 0.72] | 0.40 [0.33, 0.57] | 0.34 | 0.32 | 0.52 |
| `E4_enhanced_night_aug` | NEW | 416 | 0.65 [0.52, 0.79] | 0.63 [0.51, 0.76] | 0.64 [0.53, 0.75] | 0.37 [0.32, 0.44] | 0.29 | 0.33 | 0.57 |
| `R1_improved` | NEW | 416 | 0.67 [0.54, 0.82] | 0.69 [0.56, 0.81] | 0.68 [0.57, 0.80] | 0.44 [0.36, 0.65] | 0.37 | 0.11 | 0.69 |

`E3_hires_640` (640 px input) was not run to completion: about 4.5 min per epoch on the CPU used.

`R1_improved` is `E1_enhanced_input`, selected by validation mAP@0.5 (test not used for selection).

## Rear-profile detection with classes merged (test)

Measures whether vehicle rears are found at all, ignoring reflector status.

| Model | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.733 | 0.673 | 0.702 | 0.744 | 0.600 |
| `E1_enhanced_input` | 0.686 | 0.714 | 0.700 | 0.714 | 0.606 |
| `E2_night_aug` | 0.744 | 0.592 | 0.659 | 0.672 | 0.563 |
| `E4_enhanced_night_aug` | 0.708 | 0.694 | 0.701 | 0.701 | 0.532 |
| `R1_improved` | 0.686 | 0.714 | 0.700 | 0.714 | 0.606 |

## Paired bootstrap difference vs `B0_reconstructed_baseline` (test, 1,000 resamples)

| Model | dF1 [95% CI] | P(dF1 <= 0) | dmAP@0.5 [95% CI] | P(dmAP <= 0) |
|---|---|---|---|---|
| `E1_enhanced_input` | +0.020 [-0.064, +0.107] | 0.286 | -0.008 [-0.106, +0.151] | 0.505 |
| `E2_night_aug` | -0.046 [-0.135, +0.047] | 0.843 | -0.052 [-0.140, +0.041] | 0.873 |
| `E4_enhanced_night_aug` | -0.020 [-0.096, +0.062] | 0.662 | -0.082 [-0.248, +0.004] | 0.966 |

Test split: 37 images, 49 labelled rear profiles.

## Per class (test)

| Model | Class | P | R | F1 | AP@0.5 | TP | FP | FN |
|---|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | reflector_present | 0.756 | 0.721 | 0.738 | 0.768 | 31 | 10 | 12 |
| `B0_reconstructed_baseline` | reflector_absent | 0.000 | 0.000 | 0.000 | 0.138 | 0 | 4 | 6 |
| `E1_enhanced_input` | reflector_present | 0.786 | 0.767 | 0.776 | 0.744 | 33 | 9 | 10 |
| `E1_enhanced_input` | reflector_absent | 0.111 | 0.167 | 0.133 | 0.145 | 1 | 8 | 5 |
| `E2_night_aug` | reflector_present | 0.839 | 0.605 | 0.703 | 0.715 | 26 | 5 | 17 |
| `E2_night_aug` | reflector_absent | 0.125 | 0.167 | 0.143 | 0.086 | 1 | 7 | 5 |
| `E4_enhanced_night_aug` | reflector_present | 0.689 | 0.721 | 0.705 | 0.730 | 31 | 14 | 12 |
| `E4_enhanced_night_aug` | reflector_absent | 0.000 | 0.000 | 0.000 | 0.011 | 0 | 3 | 6 |
| `R1_improved` | reflector_present | 0.786 | 0.767 | 0.776 | 0.744 | 33 | 9 | 10 |
| `R1_improved` | reflector_absent | 0.111 | 0.167 | 0.133 | 0.145 | 1 | 8 | 5 |

## Recall by lighting (mean image luma) (test, class-aware)

| Model | dark (25-50) | dim (50-85) | lit (>=85) | very dark (<25) |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.48 (n=21) | 0.73 (n=22) | 1.00 (n=1) | 0.80 (n=5) |
| `E1_enhanced_input` | 0.52 (n=21) | 0.82 (n=22) | 1.00 (n=1) | 0.80 (n=5) |
| `E2_night_aug` | 0.43 (n=21) | 0.68 (n=22) | 1.00 (n=1) | 0.40 (n=5) |
| `E4_enhanced_night_aug` | 0.52 (n=21) | 0.68 (n=22) | 1.00 (n=1) | 0.80 (n=5) |
| `R1_improved` | 0.52 (n=21) | 0.82 (n=22) | 1.00 (n=1) | 0.80 (n=5) |

## Recall by vehicle type (test, class-aware)

| Model | bus | car | motorcycle | truck |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.50 (n=2) | 0.70 (n=40) | 0.00 (n=2) | 0.40 (n=5) |
| `E1_enhanced_input` | 0.50 (n=2) | 0.75 (n=40) | 0.00 (n=2) | 0.60 (n=5) |
| `E2_night_aug` | 0.50 (n=2) | 0.60 (n=40) | 0.00 (n=2) | 0.40 (n=5) |
| `E4_enhanced_night_aug` | 0.50 (n=2) | 0.68 (n=40) | 0.00 (n=2) | 0.60 (n=5) |
| `R1_improved` | 0.50 (n=2) | 0.75 (n=40) | 0.00 (n=2) | 0.60 (n=5) |

## Recall by source dataset (test, class-aware)

| Model | dashcam | exdark | iruvd | rvce |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.73 (n=15) | 0.56 (n=32) | 1.00 (n=1) | 1.00 (n=1) |
| `E1_enhanced_input` | 0.80 (n=15) | 0.62 (n=32) | 1.00 (n=1) | 1.00 (n=1) |
| `E2_night_aug` | 0.73 (n=15) | 0.44 (n=32) | 1.00 (n=1) | 1.00 (n=1) |
| `E4_enhanced_night_aug` | 0.80 (n=15) | 0.53 (n=32) | 1.00 (n=1) | 1.00 (n=1) |
| `R1_improved` | 0.80 (n=15) | 0.62 (n=32) | 1.00 (n=1) | 1.00 (n=1) |

## False positives per test image at the chosen threshold, by lighting

| Model | dark (25-50) | dim (50-85) | lit (>=85) | very dark (<25) |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.39 | 0.39 | 0.00 | 0.00 |
| `E1_enhanced_input` | 0.54 | 0.22 | 0.00 | 1.00 |
| `E2_night_aug` | 0.31 | 0.28 | 0.00 | 0.00 |
| `E4_enhanced_night_aug` | 0.31 | 0.44 | 1.00 | 0.00 |
| `R1_improved` | 0.54 | 0.22 | 0.00 | 1.00 |

## Does the model use the reflector / lamp cue? (counterfactual edits, val + test rears)

83 rears labelled `present` and 12 labelled `absent`. Each cell: predicted present / predicted absent / missed.

| Model | present, original | present, lamps erased | present, random pixels erased (control) | present, grayscale | absent, original | absent, red lamps added | red lamps on empty background |
|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 65 / 3 / 15 | 51 / 6 / 26 | 65 / 2 / 16 | 43 / 10 / 30 | 4 / 4 / 4 | 10 / 0 / 2 | 3 of 39 |
| `E1_enhanced_input` | 63 / 2 / 18 | 50 / 2 / 31 | 62 / 3 / 18 | 46 / 6 / 31 | 2 / 5 / 5 | 10 / 0 / 2 | 2 of 39 |
| `E2_night_aug` | 52 / 5 / 26 | 37 / 9 / 37 | 50 / 5 / 28 | 34 / 16 / 33 | 3 / 6 / 3 | 10 / 0 / 2 | 10 of 39 |
| `E4_enhanced_night_aug` | 68 / 0 / 15 | 56 / 1 / 26 | 67 / 0 / 16 | 53 / 4 / 26 | 4 / 2 / 6 | 10 / 0 / 2 | 20 of 39 |

## Synthetic darkening sweep (re-run of the paper's Table 3)

Exposure is a linear-light scaling of the test images with added sensor noise. It is **not** lux. This is the same transform used in E2/E4 training augmentation, so it favours those models; see the held-out degradation table below.

| Model | exposure | stops darker | P | R | F1 | mAP@0.5 | mean conf of TPs |
|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 1 | -0 | 0.689 | 0.633 | 0.660 | 0.453 | 0.829 |
| `B0_reconstructed_baseline` | 0.5 | 1 | 0.644 | 0.592 | 0.617 | 0.391 | 0.816 |
| `B0_reconstructed_baseline` | 0.25 | 2 | 0.675 | 0.551 | 0.607 | 0.371 | 0.815 |
| `B0_reconstructed_baseline` | 0.125 | 3 | 0.765 | 0.531 | 0.627 | 0.340 | 0.774 |
| `B0_reconstructed_baseline` | 0.0625 | 4 | 0.643 | 0.367 | 0.468 | 0.271 | 0.755 |
| `B0_reconstructed_baseline` | 0.03125 | 5 | 0.600 | 0.245 | 0.348 | 0.163 | 0.702 |
| `E1_enhanced_input` | 1 | -0 | 0.667 | 0.694 | 0.680 | 0.439 | 0.830 |
| `E1_enhanced_input` | 0.5 | 1 | 0.561 | 0.653 | 0.604 | 0.369 | 0.758 |
| `E1_enhanced_input` | 0.25 | 2 | 0.491 | 0.551 | 0.519 | 0.354 | 0.836 |
| `E1_enhanced_input` | 0.125 | 3 | 0.554 | 0.633 | 0.590 | 0.347 | 0.697 |
| `E1_enhanced_input` | 0.0625 | 4 | 0.431 | 0.449 | 0.440 | 0.259 | 0.687 |
| `E1_enhanced_input` | 0.03125 | 5 | 0.368 | 0.286 | 0.322 | 0.154 | 0.712 |
| `E2_night_aug` | 1 | -0 | 0.692 | 0.551 | 0.614 | 0.401 | 0.852 |
| `E2_night_aug` | 0.5 | 1 | 0.690 | 0.592 | 0.637 | 0.412 | 0.806 |
| `E2_night_aug` | 0.25 | 2 | 0.652 | 0.612 | 0.632 | 0.413 | 0.775 |
| `E2_night_aug` | 0.125 | 3 | 0.651 | 0.571 | 0.609 | 0.395 | 0.782 |
| `E2_night_aug` | 0.0625 | 4 | 0.605 | 0.469 | 0.529 | 0.400 | 0.801 |
| `E2_night_aug` | 0.03125 | 5 | 0.515 | 0.347 | 0.415 | 0.260 | 0.841 |
| `E4_enhanced_night_aug` | 1 | -0 | 0.620 | 0.633 | 0.626 | 0.371 | 0.865 |
| `E4_enhanced_night_aug` | 0.5 | 1 | 0.698 | 0.612 | 0.652 | 0.367 | 0.882 |
| `E4_enhanced_night_aug` | 0.25 | 2 | 0.596 | 0.571 | 0.583 | 0.344 | 0.861 |
| `E4_enhanced_night_aug` | 0.125 | 3 | 0.650 | 0.531 | 0.584 | 0.305 | 0.836 |
| `E4_enhanced_night_aug` | 0.0625 | 4 | 0.690 | 0.408 | 0.513 | 0.260 | 0.763 |
| `E4_enhanced_night_aug` | 0.03125 | 5 | 0.650 | 0.265 | 0.377 | 0.202 | 0.745 |

## Darkening sweep with a held-out degradation (audit correction)

Gamma-space scaling + Poisson shot noise + JPEG q60; not used in any training augmentation.

| Model | 0 stops | 1 stops | 2 stops | 3 stops | 4 stops | 5 stops |
|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` F1 | 0.66 | 0.62 | 0.52 | 0.35 | 0.08 | 0.00 |
| `E1_enhanced_input` F1 | 0.68 | 0.57 | 0.53 | 0.41 | 0.22 | 0.11 |
| `E2_night_aug` F1 | 0.61 | 0.57 | 0.55 | 0.37 | 0.07 | 0.00 |
| `E4_enhanced_night_aug` F1 | 0.63 | 0.62 | 0.59 | 0.41 | 0.26 | 0.06 |
