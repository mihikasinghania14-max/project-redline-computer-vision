# Evaluation protocol for the grouped-split re-run (fixed before results)

Written and committed on 29 November 2026, while the four models were training and **before any
result on the grouped split existed**. The git commit that adds this file is the timestamp. Any
later deviation must be listed in the "Deviations" section at the bottom, with the reason.

## Data

* Labels: `annotations/labels.csv` as committed (unchanged from the first round).
* Split: `annotations/splits.csv` (grouped; built by `audit/grouping.py` and
  `scripts/make_group_splits.py` without consulting any model output). Train 182 images, validation
  40, test 37; 6 unmarked rears in each of validation and test.
* The test split is used once per model, after all choices below are made.

## Models (one training run each, seed 42, CPU)

| Name | Change from B0 |
|---|---|
| B0 | rebuilt 2025 baseline: YOLOv8n, 416 px, 60 epochs (patience 20), batch 16, paper-style offline augmentation (2 copies) |
| E1 | adaptive gamma + CLAHE on luminance at train and inference time |
| E2 | physically motivated night augmentation instead of the paper-style one |
| E4 | E1 + E2 |

The checkpoint is Ultralytics' best epoch on validation fitness. E3 (640 px) is not run.

## Decisions made on validation only

1. Confidence threshold: maximum pooled F1 on validation (`redline.metrics.best_f1_threshold`).
2. `R1_improved`: the model with the highest validation mAP@0.5 (`scripts/select_best.py`).

## Primary outcome

Pooled F1 on the test split at the validation threshold, with a 95% bootstrap interval over test
images, and the paired bootstrap difference against B0 (1,000 resamples, `scripts/compare_models.py`).
A variant is called an improvement only if the 95% interval of its F1 difference from B0 lies above
zero. Three variants are compared with one baseline; no multiplicity correction is applied, so
borderline results will be described as such.

## Secondary outcomes

* mAP@0.5 and mAP@0.5:0.95 (COCO step interpolation; cross-checked with pycocotools).
* Per-class results, with the caveat that the test split holds 6 unmarked rears.
* Darkening sweeps: the training-style transform and the held-out degradation; the held-out one is
  the one interpreted.
* Counterfactual cue probe on validation + test rears (`audit/cue_probe.py`): the share of marked
  rears that become `reflector_absent` when their lamps are erased, compared with the random-pixel
  control. A model "detects missing cues" only if lamp erasure produces clearly more `absent` calls
  than the control.
* Leakage check after training: no test or validation rear above cosine 0.85 to a training rear.

## Reporting

All numbers in the README, paper and cards are generated from `results/` and `audit/` files. Results
are reported whether or not they favour any model.

## Outcome against this protocol (added after results)

* Primary outcome: no variant met the improvement criterion. Paired dF1 against B0: E1 +0.020
  [-0.064, +0.107]; E2 -0.046 [-0.135, +0.047]; E4 -0.020 [-0.096, +0.062]
  (`results/paired_comparison.json`).
* `R1_improved` = E1 (validation mAP@0.5: E1 0.69, B0 0.58, E4 0.57, E2 0.52).
* Cue probe: lamp erasure did not produce clearly more `absent` calls than the control for any model
  (B0 6 vs 2, E1 2 vs 3, E2 9 vs 5, E4 1 vs 0, out of 83 marked rears); it mainly produced misses.
  By the protocol's definition, no model "detects missing cues".
* Leakage check passed: no test or validation rear above cosine 0.85 to a training rear.

## Deviations

None affecting the analysis. For the record:

* Training ran on a laptop that suspended several times; the processes were paused and continued,
  not restarted. B0 and E4 stopped early under the pre-set patience rule (epochs 53 and 46).
* The cue probe was run on all four models (the protocol did not restrict it).
* A display bug in `scripts/make_report.py` (a hard-coded rear count in a table header) was fixed
  after results; no number changed.
