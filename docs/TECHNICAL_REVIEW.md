# Independent technical review of Project Redline

Review date: 28 November 2026; section 11 added 29 November 2026 after the grouped-split re-run. Scope: the whole repository at commit `5a7b952`, the 2025 working
paper, and the revised paper (then in Markdown; now `paper/redline_paper.pdf`). Nothing in the earlier implementation was assumed correct.
Every finding below cites the file, script or measurement that supports it. All probe scripts are
in [`audit/`](../audit) and can be re-run.

Severity: **High** = changes a headline conclusion; **Medium** = changes a reported number or
the reproducibility of a result; **Low** = documentation or presentation.

## Summary

| ID | Finding | Severity | Status |
|---|---|---|---|
| R1 | The same vehicles appear in train and test (instance-level leakage) | High | **Fixed**: grouped split, all models retrained (section 11) |
| R2 | Improvements over the baseline are not statistically supported once leakage is removed | High | Confirmed on the grouped split: no variant improves (section 11) |
| R3 | The models detect lit vehicle rears; they rarely flag a rear whose cue has been removed | High | Measured by counterfactual edits; claims corrected |
| R4 | The darkening sweep used the same transform as E2/E4 training augmentation | High | Held-out degradation sweep added; claims corrected |
| R5 | Paired comparison used predictions truncated at confidence 0.05 | Medium | Fixed; all predictions stored |
| R6 | AP interpolation differed from COCO by up to 0.015 | Medium | Fixed; matches pycocotools |
| R7 | Datasets could not be rebuilt from committed files | Medium | Fixed with `annotations/images.csv` |
| R8 | Threshold rule changed after the first test evaluation | Medium | Disclosed; kept (it is the more stable rule) |
| R9 | Validation split carries three selection roles and is also leaky | Medium | Selection re-checked on leak-free validation: unchanged |
| R10 | Paper and configs said one augmented copy; code made two | Low | Fixed in docs |
| R11 | Paper said "maximum mean F1"; code uses pooled F1 | Low | Fixed |
| R12 | REPRODUCING.md stale (E2_640, no `--copies 2`, no E4 or selection step) | Low | Rewritten |
| R13 | Label-verification template pre-filled with the current labels | Low | Fixed; apply now refuses blank rows |
| R14 | Labels unverified; unlabelled rears count as false positives | Medium | Labels hand-annotated by the author in LabelImg and found to agree (29 Nov 2026); unlabelled rears remain a limitation |
| R15 | Tiny test set, 4 unmarked rears, single seed, three uncorrected comparisons | Medium | Disclosed |
| O1 to O4 | The 2025 claims: ~850 images, 0.81 precision, below 20 lux, image 612 | High | Unverifiable; see section 4 |

## 1. Data splits and leakage

**R1. Same vehicles across splits.** `audit/leakage_check.py` (64-bit difference hash of whole
images) finds only two near-duplicate pairs across splits, both ExDark (`exdark/Bus/2015_01915` and
`exdark/Car/2015_02434` in train against `exdark/Motorbike/2015_05976` in test; the same photo filed
under two classes). Whole-image hashing misses the larger problem. `audit/instance_leakage.py`
compares every labelled test rear with every labelled train rear (32x64 grayscale crops, cosine
similarity). 9 of 54 test rears have a train rear at cosine >= 0.85, and the visual sheet
`audit/instance_leakage_pairs.jpg` shows these are the **same physical vehicles**: the same van and
taxi in consecutive frames of the night dashcam drives, the same silver car and pedestrian in two
IRUVD shots, the same trailer in two ExDark photos. Repeats remain visible down to about 0.75. The
dashcam source is a set of sequential frames, and the split was made per image, not per drive.

*Consequence.* 13 of 41 test images contain a vehicle seen in training. Leak-filtered results
(`audit/leakage_free_eval.py`, thresholds unchanged):

| Model | F1, full test (41 images) | F1, leak-filtered (28) | mAP@0.5 full | mAP@0.5 leak-filtered |
|---|---|---|---|---|
| B0 reconstructed | 0.53 | 0.49 [0.37, 0.60] | 0.45 | 0.44 |
| E1 gamma + CLAHE | 0.72 | 0.65 [0.45, 0.82] | 0.62 | 0.51 |
| E2 night augmentation | 0.65 | 0.55 [0.39, 0.68] | 0.61 | 0.48 |
| E4 = R1 combined | 0.67 | 0.54 [0.37, 0.71] | 0.61 | 0.45 |

Leakage inflated the improved models more than the baseline (E4 drops 0.13 F1, B0 0.04).

**R9.** Validation is leaky too (4 of 52 rears at cosine >= 0.85, 8 images at >= 0.75;
`audit/instance_leakage_val.json`). Validation drove early stopping, the confidence threshold and
the choice of R1. Re-running the selection on the 30 leak-free validation images
(`audit/leakage_free_selection.py`) still picks E4 (mAP@0.5 0.78 vs E2 0.76, E1 0.66, B0 0.62), so
R1 is unchanged. On leak-filtered *test*, E1 scores higher than E4; this is not used to change R1,
because that would be selecting on test.

**Correct fix, not yet done.** Re-split with groups (all frames of a dashcam drive together;
near-duplicate ExDark/IRUVD photos together) and retrain every model. On the CPU used this takes
about 6 hours; it is listed as the first next step.

## 2. Evaluation methodology and statistics

**R2. Unsupported improvement claims.** On the full test set the paired bootstrap supported all
three improvements (dF1 CIs above zero). On the leak-filtered subset
(`audit/leakage_free_paired.py`, 1,000 resamples):

| vs B0 | dF1 | 95% CI | P(not better) |
|---|---|---|---|
| E1 | +0.16 | [-0.04, +0.35] | 0.07 |
| E2 | +0.06 | [-0.08, +0.20] | 0.23 |
| E4 = R1 | +0.05 | [-0.11, +0.23] | 0.27 |

No improvement is statistically supported on leakage-free data. E1 is the only consistent
candidate. Three comparisons were made against one baseline with no multiplicity correction, and
each model was trained once (seed 42), so seed variance is unknown.

**R5. Truncated predictions.** `scripts/evaluate.py` saved only predictions with confidence >= 0.05
to `test_predictions.json`, while `metrics.json` was computed from predictions >= 0.001. The paired
comparison read the truncated file, so its mAP differed from the main table (E1: 0.688 vs 0.635;
measured before the fix). Fixed: all predictions are stored.

**R6. AP calculation.** `redline/metrics.py::_ap` used linear interpolation of the precision
envelope. Cross-check against pycocotools (`audit/coco_crosscheck.py`) showed differences up to
0.015 mAP (E1 0.635 vs 0.621). Replaced with COCO's step rule; all four models now agree with
pycocotools to within 0.001 for both mAP@0.5 and mAP@0.5:0.95 (`audit/coco_crosscheck.json`).
Precision, recall and F1 are counts of TP/FP/FN and reconcile with the confusion matrices.

**R8. Post-hoc threshold rule.** The first evaluation of B0 used a macro-F1 threshold rule and
produced a degenerate threshold (0.88, recall 0.08) because validation has 4 minority boxes. The
rule was switched to pooled F1 after seeing that test result. The switch is defensible (the macro
rule is unstable with 4 instances) but it was made after a test result was seen; it is disclosed in
`redline/metrics.py` and here.

**R15.** The test split has 41 images and 54 rears, of which 4 are unmarked. Per-class results for
`reflector_absent` (for example "precision 1.00") rest on 2 to 4 boxes and should not be quoted.
Group results such as "recall 0.90 in very dark images" rest on 10 rears, mostly leaky dashcam
frames; that observation in `docs/ERROR_ANALYSIS.md` is downgraded to anecdotal.

## 3. Does the model detect missing reflectors?

**R3.** `audit/cue_probe.py` edits each of the 98 `present` and 8 `absent` rears in val+test and
records the prediction matched to that rear (IoU >= 0.3, confidence >= 0.10):

| Model | `present` rears, original: pred present / absent / missed | lamps and red pixels erased | same number of random pixels erased (control) | grayscale | `absent` rears with two red lamps painted in: pred present |
|---|---|---|---|---|---|
| B0 | 66 / 13 / 19 | 28 / 28 / 42 | 62 / 15 / 21 | 16 / 38 / 44 | 6 of 8 |
| E1 | 74 / 1 / 23 | 59 / 1 / 38 | 66 / 1 / 31 | 49 / 4 / 45 | 6 of 8 |
| E4 = R1 | 76 / 4 / 18 | 61 / 7 / 30 | 73 / 5 / 20 | 54 / 11 / 33 | 7 of 8 |

Red lamp blobs painted on 40 empty background patches produced no detection for any model.

Reading:

* The **red cue drives the `present` class**: painting lamps onto unmarked rears flips 6 to 7 of 8
  to `present`, and grayscale input sharply reduces `present` calls. Bright red objects alone do not
  trigger a detection; a vehicle context is needed. So the models are not simply bright-object
  detectors.
* The improved models **do not convert a missing cue into an `absent` flag**. With the lamps
  erased, E1 flags 1 of 98 rears as `absent` (the same as on the unedited images) and misses 38;
  E4 flags 7 and misses 30. The random-pixel control shows the erasing itself costs only a few
  detections. The original-style baseline B0 does flag cue-less rears (28), but it also raised 21
  false `absent` flags on the test set.
* In effect E1 and E4 are detectors of **lit vehicle rears**. Their precision gain over B0 comes
  largely from almost never predicting `absent`. They are not yet tools for finding unmarked
  vehicles, which is the purpose of the project. With 41 unmarked rears in the whole dataset this
  is a data limitation before it is a modelling one.

Note also that in ordinary night images a lit tail-lamp and a lit reflector look alike, so even a
perfect `present` detector is a detector of *visible red rear cues*, not of reflectors.

## 4. The 2025 claims

| Claim | Finding | Evidence |
|---|---|---|
| ~850 labelled night-time images | Cannot be checked: no images, labels or file list survive. The paper's own Table 2 shows the 850 included ~300 IRUVD images (a daylight set) and ~50 PVDN images (grayscale front views), so they were not all night-time rear views. Re-annotating the same public sources produced 259 usable images from 2,762 reviewed crops. | `docs/AUDIT.md`, `docs/DATASET_CARD.md` |
| Precision 0.81 | Single operating point on RVCE with no recall, threshold, IoU rule or test-set size. RVCE is 3 augmented copies of 510 images, so a random split leaks near-duplicates; that alone can produce high precision. Not reproducible and not comparable with this repository's numbers. | `docs/ORIGINAL_MODEL.md` |
| Performance falls below 20 lux | No illuminance was measured; image brightness was edited and labelled "lux", and the quantity reported was mean confidence. The reconstruction shows confidence is the wrong measure: as images darken, recall collapses while the confidence of the remaining correct detections barely changes (B0: 0.54 to 0.42 over four stops). Detection does degrade sharply with darkening (B0 F1 0.53 to 0.07 two stops darker on the held-out degradation), which supports the qualitative claim but not any lux threshold. | `results/comparison.md`, `results/darkness_sweep*.json` |
| False positive on a cow in image 612 | No record in any project file, the paper or its comment history. Cannot be verified and is not repeated. The reconstructed models show the same *class* of error: dark foliage, walls and pedestrians (including a pedestrian in a sari on an Indian street) detected as vehicle rears. | `docs/ERROR_ANALYSIS.md` |

## 5. Low-light robustness

**R4.** `scripts/darkness_sweep.py` darkened test images with `redline.augment.darken`
(`darkness_sweep.py`, call in `run()`), the same function E2 and E4 use during training
(`redline/augment.py`, `night_augment_v2`). The sweep therefore tested those models on their own
training transform. A held-out degradation (gamma-space scaling, Poisson shot noise, JPEG q60) was
added (`--heldout`). F1 by stops of darkening:

| Model | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| B0, original transform | 0.53 | 0.36 | 0.22 | 0.15 | 0.08 | 0.03 |
| B0, held-out | 0.53 | 0.22 | 0.07 | 0.03 | 0.00 | 0.00 |
| E2, original transform | 0.65 | 0.65 | 0.64 | 0.61 | 0.52 | 0.45 |
| E2, held-out | 0.65 | 0.62 | 0.59 | 0.48 | 0.20 | 0.07 |

The robustness gain from night augmentation holds for up to about three stops on an unseen
degradation; the earlier claim of F1 0.45 at five stops was mostly an in-distribution effect.
Both sweeps use the full (leaky) test set, so absolute values are optimistic; the comparison
between models is the informative part.

## 6. False-positive patterns

From `docs/ERROR_ANALYSIS.md` and the counterfactual probe: (a) dark foliage, walls and shadows
predicted as unmarked rears (B0 mainly); (b) pedestrians predicted as rears; (c) oncoming headlights
and long-exposure light streaks predicted as lit rears; (d) real rears that were never labelled
because the proposal model kept at most four boxes per image (R14). Category (d) means some
"false positives" are label errors, which biases precision downward by an unknown amount.

## 7. Reproducibility

* **R7.** `scripts/build_dataset.py`, `evaluate.py` and others read `data/work/selected.json`,
  which is git-ignored. A fresh clone could not rebuild the datasets even with the raw images,
  contrary to `docs/REPRODUCING.md`. Fixed: committed path-free manifest `annotations/images.csv`
  read through `redline/manifest.py`.
* **R12.** `docs/REPRODUCING.md` referred to `E2_night_aug_640`, omitted `--copies 2`, E4 and the
  selection step. Rewritten.
* Clean-environment test: fresh clone, new virtual environment, the README install commands, then
  the test suite. Passed (6 tests) on 28 November 2026.
* Training was CPU-only, single seed, with two runs resumed from checkpoints after interruptions
  (E2 twice, E4 once) and E4 stopped at epoch 45 of 60. Ultralytics resume restores optimiser and
  scheduler state, but resumed runs are not bit-identical to uninterrupted ones.

## 8. Paper and code consistency

* **R10.** `configs/B0_reconstructed_baseline.yaml` and the revised paper said "one offline
  augmented copy per training image"; the training directories hold 540 files for 180 images, i.e.
  two copies (`build_dataset.py --copies 2`). Corrected.
* **R11.** The revised paper said the threshold maximised "mean F1"; the code maximises pooled F1.
  Corrected.
* The 0-stop column of the darkening sweep differs slightly from the main table for enhanced models
  (images enhanced on the fly vs enhanced once and saved as JPEG). Disclosed.
* **R13.** `annotations/label_verification.csv` was generated with the `verified` column pre-filled
  with the current labels, so running `--apply` without reviewing would have marked every label as
  verified. The column is now blank and `--apply` refuses to run until every row is filled.

## 9. What should be claimed after this review

* A YOLOv8n detector can find lit vehicle rears in low-light images (leak-filtered F1 about 0.5
  to 0.65 on a small test set).
* Brightness normalisation before detection is the most promising change (F1 +0.16 on leak-free
  data, p = 0.07); it is suggestive, not established.
* Night augmentation improves tolerance to moderate darkening (up to about three stops) on an
  unseen degradation.
* The models do **not** yet detect missing reflectors reliably; public data contain too few unmarked
  rears to train or test that.
* None of the 2025 quantitative claims can be verified.

## 10. Completion check against the original brief

| Brief item | Status |
|---|---|
| 1. Audit and inventory | Done (`docs/AUDIT.md`) |
| 2. Reconstruct model, dataset, scripts, metrics, FP/FN analysis, low-light analysis | Done, as a documented reconstruction. Dataset is 259 images, not ~850 |
| 3. Improvements: low light, glare, small reflectors, FP reduction, vehicle types, generalisation | Partly. Low light, FP reduction and per-vehicle/source breakdowns done. Glare is in the augmentation but has no dedicated evaluation. The small-reflector experiment (640 px) was not completed. Cross-road generalisation could not be tested properly (no group split, little Indian night data) |
| 4. Demo with image and video upload | Done. Image path tested in a browser; video path tested with a 40-frame clip built from the held-out examples, through both `scripts/infer.py` and the demo's video function. Not yet tested on real road video |
| 5. GitHub repository | Local repository only, by the author's choice. All listed files present. Weights withheld pending a licence decision (ExDark) |
| 6. Revised paper | Done; corrected by this review |
| 7. Impact documentation | Done; near-miss figure unverified |
| 8. Final QC including clean install | Done, including the clean-environment test |

## 11. Grouped-split re-run (29 November 2026)

**What was done.** `audit/grouping.py` linked images that share a vehicle or scene (near-identical
whole-image hash, or a labelled rear with grayscale-crop cosine >= 0.75 to a rear in the other image)
into 185 groups; `scripts/make_group_splits.py` assigned whole groups to train / val / test (182 / 40 /
37 images; 6 unmarked rears each in val and test). The evaluation protocol was committed before any
model finished training (`docs/PROTOCOL_v2.md`). All four models were retrained from scratch.

**Leakage is gone.** No test or validation rear has a training rear above cosine 0.85
(`audit/instance_leakage*.json`), and no near-duplicate image crosses splits (`audit/leakage_pairs.json`).

**Results** (test, 37 images, 49 rears; validation-selected thresholds; `results/comparison.md`):

| Model | F1 [95% CI] | mAP@0.5 | dF1 vs B0 [95% CI] | unmarked rears found (of 6) |
|---|---|---|---|---|
| B0 | 0.66 [0.55, 0.76] | 0.45 | - | 0 |
| E1 (= R1) | 0.68 [0.57, 0.80] | 0.44 | +0.02 [-0.06, +0.11] | 1 |
| E2 | 0.61 [0.50, 0.72] | 0.40 | -0.05 [-0.14, +0.05] | 1 |
| E4 | 0.64 [0.53, 0.75] | 0.37 | -0.02 [-0.10, +0.06] | 0 |

mAP agrees with pycocotools to within 0.001 for every model (`audit/coco_crosscheck.json`).

**What changed relative to the first round.** The leak-filtered estimates in section 1 were a fair
warning: on clean data the apparent gain from brightness normalisation (+0.19 F1 on the leaky split,
+0.16 on the leak-filtered subset) shrinks to +0.02. The baseline's own score is higher than in the
first round (0.66 against 0.53), but the two test sets contain different images and the baseline was
retrained, so the change in its score has no single explanation and the rounds should not be compared
number for number.

**Cue probe** (83 marked and 12 unmarked rears in val + test; `audit/cue_probe.json`). Erasing lamps
turns marked rears into misses far more than into `absent` flags (B0: 26 missed vs 16 in the control,
6 flagged vs 2; E1: 31 vs 18 missed, 2 vs 3 flagged). Painting red lamps onto unmarked rears turns 10
of 12 into `present` for every model. Red blobs painted on empty background trigger detections for
the night-augmented models (E2 10 of 39 patches, E4 20 of 39) but rarely for B0 (3) and E1 (2): the
glare and darkening augmentation appears to have taught those models to treat isolated bright red
blobs as vehicle rears.

**Darkening, held-out degradation.** F1 two stops darker: 0.52 to 0.59 across models; three stops:
0.35 to 0.41; four stops: B0 0.08, E2 0.07, E1 0.22, E4 0.26. The two brightness-normalised models
degrade more slowly at the darkest levels; single runs without intervals.

**Conclusion of the review.** The pipeline is now sound: no leakage, verified metrics, a pre-committed
protocol and reproducible data. The scientific result is negative on the central question: the
detectors find lit rears and cannot yet flag unmarked ones, and none of the tested changes improves on
the rebuilt baseline. Progress needs data with many more unmarked rears, ideally consented Kanpur
night footage, not further model tuning.

