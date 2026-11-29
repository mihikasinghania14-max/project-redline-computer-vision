# Results

All numbers below are from the **reconstructed** dataset (see docs/DATASET_CARD.md) and are
**not comparable like-for-like** with the 2025 paper's precision of 0.81, which used a
different, unrecoverable dataset and an unreported protocol.

Test split only. Confidence threshold chosen on the validation split (max pooled F1) and
applied unchanged to test. P/R/F1 are pooled (micro) over all labelled rears; mAP is the mean
of the two per-class APs. Brackets: 95% bootstrap CI over test images (500 resamples).

| Model | Status | Input | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 | thr | val mAP@0.5 |
|---|---|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | RECONSTRUCTED | 416 | 0.47 [0.36, 0.59] | 0.61 [0.44, 0.74] | 0.53 [0.41, 0.64] | 0.45 [0.27, 0.70] | 0.34 | 0.19 | 0.65 |
| `E1_enhanced_input` | NEW | 416 | 0.85 [0.73, 0.95] | 0.63 [0.47, 0.78] | 0.72 [0.58, 0.85] | 0.62 [0.34, 0.90] | 0.54 | 0.25 | 0.69 |
| `E2_night_aug` | NEW | 416 | 0.73 [0.59, 0.86] | 0.59 [0.45, 0.73] | 0.65 [0.52, 0.77] | 0.60 [0.33, 0.88] | 0.50 | 0.19 | 0.78 |
| `E4_enhanced_night_aug` | NEW | 416 | 0.83 [0.69, 0.97] | 0.56 [0.41, 0.70] | 0.67 [0.53, 0.80] | 0.61 [0.33, 0.86] | 0.51 | 0.46 | 0.81 |
| `R1_improved` | NEW | 416 | 0.83 [0.69, 0.97] | 0.56 [0.41, 0.70] | 0.67 [0.53, 0.80] | 0.61 [0.33, 0.86] | 0.51 | 0.46 | 0.81 |

`E3_hires_640` (640 px input) was not run to completion: about 4.5 min per epoch on the CPU used.

`R1_improved` is `E4_enhanced_night_aug`, selected by validation mAP@0.5 (test not used for selection).

## Rear-profile detection with classes merged (test)

Measures whether vehicle rears are found at all, ignoring reflector status.

| Model | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.557 | 0.722 | 0.629 | 0.648 | 0.459 |
| `E1_enhanced_input` | 0.850 | 0.630 | 0.723 | 0.731 | 0.610 |
| `E2_night_aug` | 0.727 | 0.593 | 0.653 | 0.669 | 0.543 |
| `E4_enhanced_night_aug` | 0.833 | 0.556 | 0.667 | 0.673 | 0.536 |
| `R1_improved` | 0.833 | 0.556 | 0.667 | 0.673 | 0.536 |

## Paired bootstrap difference vs `B0_reconstructed_baseline` (test, 1,000 resamples)

| Model | dF1 [95% CI] | P(dF1 <= 0) | dmAP@0.5 [95% CI] | P(dmAP <= 0) |
|---|---|---|---|---|
| `E1_enhanced_input` | +0.191 [+0.054, +0.335] | 0.007 | +0.172 [+0.014, +0.510] | 0.012 |
| `E2_night_aug` | +0.121 [+0.018, +0.231] | 0.014 | +0.156 [-0.004, +0.480] | 0.032 |
| `E4_enhanced_night_aug` | +0.134 [+0.022, +0.269] | 0.017 | +0.157 [-0.006, +0.484] | 0.040 |

Test split: 41 images, 54 labelled rear profiles.

## Per class (test)

| Model | Class | P | R | F1 | AP@0.5 | TP | FP | FN |
|---|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | reflector_present | 0.667 | 0.640 | 0.653 | 0.629 | 32 | 16 | 18 |
| `B0_reconstructed_baseline` | reflector_absent | 0.045 | 0.250 | 0.077 | 0.270 | 1 | 21 | 3 |
| `E1_enhanced_input` | reflector_present | 0.842 | 0.640 | 0.727 | 0.738 | 32 | 6 | 18 |
| `E1_enhanced_input` | reflector_absent | 1.000 | 0.500 | 0.667 | 0.505 | 2 | 0 | 2 |
| `E2_night_aug` | reflector_present | 0.789 | 0.600 | 0.682 | 0.685 | 30 | 8 | 20 |
| `E2_night_aug` | reflector_absent | 0.333 | 0.500 | 0.400 | 0.524 | 2 | 4 | 2 |
| `E4_enhanced_night_aug` | reflector_present | 0.824 | 0.560 | 0.667 | 0.666 | 28 | 6 | 22 |
| `E4_enhanced_night_aug` | reflector_absent | 1.000 | 0.500 | 0.667 | 0.546 | 2 | 0 | 2 |
| `R1_improved` | reflector_present | 0.824 | 0.560 | 0.667 | 0.666 | 28 | 6 | 22 |
| `R1_improved` | reflector_absent | 1.000 | 0.500 | 0.667 | 0.546 | 2 | 0 | 2 |

## Recall by lighting (mean image luma) (test, class-aware)

| Model | dark (25-50) | dim (50-85) | lit (>=85) | very dark (<25) |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.52 (n=31) | 0.55 (n=11) | 1.00 (n=2) | 0.90 (n=10) |
| `E1_enhanced_input` | 0.65 (n=31) | 0.45 (n=11) | 1.00 (n=2) | 0.70 (n=10) |
| `E2_night_aug` | 0.58 (n=31) | 0.55 (n=11) | 1.00 (n=2) | 0.60 (n=10) |
| `E4_enhanced_night_aug` | 0.58 (n=31) | 0.45 (n=11) | 0.50 (n=2) | 0.60 (n=10) |
| `R1_improved` | 0.58 (n=31) | 0.45 (n=11) | 0.50 (n=2) | 0.60 (n=10) |

## Recall by vehicle type (test, class-aware)

| Model | bus | car | motorcycle | truck |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.33 (n=3) | 0.69 (n=39) | 0.50 (n=8) | 0.25 (n=4) |
| `E1_enhanced_input` | 0.33 (n=3) | 0.79 (n=39) | 0.00 (n=8) | 0.50 (n=4) |
| `E2_night_aug` | 0.00 (n=3) | 0.74 (n=39) | 0.12 (n=8) | 0.50 (n=4) |
| `E4_enhanced_night_aug` | 0.00 (n=3) | 0.69 (n=39) | 0.12 (n=8) | 0.50 (n=4) |
| `R1_improved` | 0.00 (n=3) | 0.69 (n=39) | 0.12 (n=8) | 0.50 (n=4) |

## Recall by source dataset (test, class-aware)

| Model | dashcam | exdark | iruvd | rvce |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.76 (n=17) | 0.52 (n=33) | 1.00 (n=2) | 0.50 (n=2) |
| `E1_enhanced_input` | 0.82 (n=17) | 0.55 (n=33) | 1.00 (n=2) | 0.00 (n=2) |
| `E2_night_aug` | 0.82 (n=17) | 0.45 (n=33) | 1.00 (n=2) | 0.50 (n=2) |
| `E4_enhanced_night_aug` | 0.82 (n=17) | 0.42 (n=33) | 0.50 (n=2) | 0.50 (n=2) |
| `R1_improved` | 0.82 (n=17) | 0.42 (n=33) | 0.50 (n=2) | 0.50 (n=2) |

## False positives per test image at the chosen threshold, by lighting

| Model | dark (25-50) | dim (50-85) | lit (>=85) | very dark (<25) |
|---|---|---|---|---|
| `B0_reconstructed_baseline` | 0.68 | 0.78 | 1.50 | 0.25 |
| `E1_enhanced_input` | 0.04 | 0.22 | 0.00 | 0.38 |
| `E2_night_aug` | 0.18 | 0.44 | 0.00 | 0.25 |
| `E4_enhanced_night_aug` | 0.14 | 0.11 | 0.00 | 0.25 |
| `R1_improved` | 0.14 | 0.11 | 0.00 | 0.25 |

## Leak-filtered test results (audit correction)

13 of 41 test images contain a vehicle that also appears in training (same vehicle in another frame or photo; see docs/TECHNICAL_REVIEW.md). These rows drop them. Thresholds are unchanged. **These are the figures to quote.**

| Model | Subset | Images | Rears | Precision | Recall | F1 [95% CI] | mAP@0.5 |
|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | full_test | 41 | 54 | 0.47 | 0.61 | 0.53 [0.41, 0.64] | 0.45 |
| `B0_reconstructed_baseline` | leak_filtered | 28 | 38 | 0.42 | 0.58 | 0.49 [0.37, 0.60] | 0.44 |
| `B0_reconstructed_baseline` | no_dashcam | 27 | 37 | 0.38 | 0.54 | 0.45 [0.30, 0.58] | 0.27 |
| `E1_enhanced_input` | full_test | 41 | 54 | 0.85 | 0.63 | 0.72 [0.58, 0.85] | 0.62 |
| `E1_enhanced_input` | leak_filtered | 28 | 38 | 0.83 | 0.53 | 0.65 [0.45, 0.82] | 0.51 |
| `E1_enhanced_input` | no_dashcam | 27 | 37 | 0.83 | 0.54 | 0.66 [0.44, 0.82] | 0.51 |
| `E2_night_aug` | full_test | 41 | 54 | 0.73 | 0.59 | 0.65 [0.52, 0.77] | 0.61 |
| `E2_night_aug` | leak_filtered | 28 | 38 | 0.64 | 0.47 | 0.55 [0.39, 0.68] | 0.48 |
| `E2_night_aug` | no_dashcam | 27 | 37 | 0.62 | 0.49 | 0.55 [0.39, 0.69] | 0.47 |
| `E4_enhanced_night_aug` | full_test | 41 | 54 | 0.83 | 0.56 | 0.67 [0.53, 0.80] | 0.61 |
| `E4_enhanced_night_aug` | leak_filtered | 28 | 38 | 0.76 | 0.42 | 0.54 [0.37, 0.71] | 0.45 |
| `E4_enhanced_night_aug` | no_dashcam | 27 | 37 | 0.76 | 0.43 | 0.55 [0.38, 0.70] | 0.45 |

Paired bootstrap vs `B0_reconstructed_baseline` on the leak-filtered subset (28 images):

| Model | dF1 [95% CI] | P(dF1 <= 0) |
|---|---|---|
| `E1_enhanced_input` | +0.156 [-0.040, +0.354] | 0.067 |
| `E2_night_aug` | +0.057 [-0.082, +0.195] | 0.226 |
| `E4_enhanced_night_aug` | +0.053 [-0.112, +0.227] | 0.266 |

## Does the model use the reflector / lamp cue? (counterfactual edits, val + test rears)

98 rears labelled `present` and 8 labelled `absent`. Each cell: predicted present / predicted absent / missed.

| Model | present, original | present, lamps erased | present, random pixels erased (control) | present, grayscale | absent, original | absent, red lamps added | red lamps on empty background |
|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 66 / 13 / 19 | 28 / 28 / 42 | 62 / 15 / 21 | 16 / 38 / 44 | 0 / 5 / 3 | 6 / 0 / 2 | 0 of 40 |
| `E1_enhanced_input` | 74 / 1 / 23 | 59 / 1 / 38 | 66 / 1 / 31 | 49 / 4 / 45 | 1 / 5 / 2 | 6 / 0 / 2 | 0 of 40 |
| `E4_enhanced_night_aug` | 76 / 4 / 18 | 61 / 7 / 30 | 73 / 5 / 20 | 54 / 11 / 33 | 1 / 5 / 2 | 7 / 0 / 1 | 0 of 40 |

## Synthetic darkening sweep (re-run of the paper's Table 3)

Exposure is a linear-light scaling of the test images with added sensor noise. It is **not** lux. This is the same transform used in E2/E4 training augmentation, so it favours those models; see the held-out degradation table below.

| Model | exposure | stops darker | P | R | F1 | mAP@0.5 | mean conf of TPs |
|---|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | 1 | -0 | 0.471 | 0.611 | 0.532 | 0.450 | 0.541 |
| `B0_reconstructed_baseline` | 0.5 | 1 | 0.328 | 0.407 | 0.364 | 0.263 | 0.545 |
| `B0_reconstructed_baseline` | 0.25 | 2 | 0.197 | 0.259 | 0.224 | 0.201 | 0.552 |
| `B0_reconstructed_baseline` | 0.125 | 3 | 0.132 | 0.167 | 0.148 | 0.148 | 0.446 |
| `B0_reconstructed_baseline` | 0.0625 | 4 | 0.069 | 0.093 | 0.079 | 0.091 | 0.424 |
| `B0_reconstructed_baseline` | 0.03125 | 5 | 0.030 | 0.037 | 0.033 | 0.049 | 0.323 |
| `E1_enhanced_input` | 1 | -0 | 0.814 | 0.648 | 0.722 | 0.621 | 0.815 |
| `E1_enhanced_input` | 0.5 | 1 | 0.757 | 0.519 | 0.615 | 0.450 | 0.845 |
| `E1_enhanced_input` | 0.25 | 2 | 0.706 | 0.444 | 0.545 | 0.315 | 0.806 |
| `E1_enhanced_input` | 0.125 | 3 | 0.654 | 0.315 | 0.425 | 0.222 | 0.826 |
| `E1_enhanced_input` | 0.0625 | 4 | 0.565 | 0.241 | 0.338 | 0.151 | 0.732 |
| `E1_enhanced_input` | 0.03125 | 5 | 0.400 | 0.111 | 0.174 | 0.079 | 0.670 |
| `E2_night_aug` | 1 | -0 | 0.727 | 0.593 | 0.653 | 0.605 | 0.829 |
| `E2_night_aug` | 0.5 | 1 | 0.738 | 0.574 | 0.646 | 0.496 | 0.817 |
| `E2_night_aug` | 0.25 | 2 | 0.721 | 0.574 | 0.639 | 0.476 | 0.774 |
| `E2_night_aug` | 0.125 | 3 | 0.737 | 0.519 | 0.609 | 0.349 | 0.752 |
| `E2_night_aug` | 0.0625 | 4 | 0.676 | 0.426 | 0.523 | 0.288 | 0.733 |
| `E2_night_aug` | 0.03125 | 5 | 0.633 | 0.352 | 0.452 | 0.243 | 0.735 |
| `E4_enhanced_night_aug` | 1 | -0 | 0.763 | 0.537 | 0.630 | 0.614 | 0.824 |
| `E4_enhanced_night_aug` | 0.5 | 1 | 0.844 | 0.500 | 0.628 | 0.471 | 0.797 |
| `E4_enhanced_night_aug` | 0.25 | 2 | 0.857 | 0.444 | 0.585 | 0.469 | 0.815 |
| `E4_enhanced_night_aug` | 0.125 | 3 | 0.815 | 0.407 | 0.543 | 0.344 | 0.783 |
| `E4_enhanced_night_aug` | 0.0625 | 4 | 0.800 | 0.296 | 0.432 | 0.271 | 0.776 |
| `E4_enhanced_night_aug` | 0.03125 | 5 | 0.769 | 0.185 | 0.299 | 0.215 | 0.793 |

## Darkening sweep with a held-out degradation (audit correction)

Gamma-space scaling + Poisson shot noise + JPEG q60; not used in any training augmentation.

| Model | 0 stops | 1 stops | 2 stops | 3 stops | 4 stops | 5 stops |
|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` F1 | 0.53 | 0.22 | 0.07 | 0.03 | 0.00 | 0.00 |
| `E1_enhanced_input` F1 | 0.72 | 0.63 | 0.46 | 0.12 | 0.06 | 0.03 |
| `E2_night_aug` F1 | 0.65 | 0.62 | 0.59 | 0.48 | 0.20 | 0.07 |
| `E4_enhanced_night_aug` F1 | 0.63 | 0.55 | 0.51 | 0.43 | 0.10 | 0.07 |
