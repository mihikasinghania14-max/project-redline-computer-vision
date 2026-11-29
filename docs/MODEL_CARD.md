# Model card: Redline rear-visibility detectors

## Models

| Name | Status | What it is |
|---|---|---|
| `B0_reconstructed_baseline` | RECONSTRUCTED | Rebuild of the 2025 setup: YOLOv8n, 416 px, paper-style photometric augmentation |
| `E1_enhanced_input` | NEW | B0 + adaptive gamma and CLAHE on luminance at train and inference time |
| `E2_night_aug` | NEW | B0 with physically motivated night augmentation |
| `E3_hires_640` | NOT RUN | E2 at 640 px input; stopped at epoch 7 (too slow on CPU) |
| `E4_enhanced_night_aug` | NEW | E1 + E2 combined |
| `R1_improved` | NEW | Copy of the candidate with the best **validation** mAP@0.5 (see `results/R1_improved/SELECTED_FROM.txt`) |

The 2025 model (ORIGINAL) no longer exists; see [ORIGINAL_MODEL.md](ORIGINAL_MODEL.md).

* **Architecture:** Ultralytics YOLOv8n (3.0 M parameters), COCO-pretrained, fine-tuned.
* **Classes:** `reflector_present` (rear visible with a red rear cue), `reflector_absent`
  (rear visible, no red cue). Front and side views are background.
* **Training data:** 182 images / 245 rear profiles (grouped split), plus two augmented copies of each (see [DATASET_CARD.md](DATASET_CARD.md)).
* **Training:** CPU, seed 42, single run per configuration (no seed variance estimated).
* **Threshold:** chosen on validation by pooled F1 and stored in `results/<model>/metrics.json`.

## Intended use

* Research on low-light conspicuity and dataset bias.
* Counting or sampling vehicle rears without visible red cues in **aggregate** night footage, as
  an outcome measure in a properly designed road-safety study (with human checking).

## Out-of-scope uses

* Enforcement, fines, or any decision about an individual driver or vehicle.
* Daytime images (red cues in daylight are not what the model learned).
* Claims about Indian roads specifically: the training data contain very little Indian night
  imagery.
* Distinguishing passive reflectors from lit tail-lamps: the labels do not separate them.

## Performance (held-out test split, grouped so no test vehicle or scene appears in training)

<!-- results:start -->
| Model | Status | Precision | Recall | F1 [95% CI] | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|---|---|
| 2025 paper, RVCE subset | ORIGINAL, UNVERIFIED | 0.81 | not reported | not reported | not reported | not reported |
| `B0_reconstructed_baseline` | RECONSTRUCTED | 0.69 | 0.63 | 0.66 [0.55, 0.76] | 0.45 | 0.36 |
| `E1_enhanced_input` (= `R1_improved`) | NEW | 0.67 | 0.69 | 0.68 [0.57, 0.80] | 0.44 | 0.37 |
| `E2_night_aug` | NEW | 0.69 | 0.55 | 0.61 [0.50, 0.72] | 0.40 | 0.34 |
| `E4_enhanced_night_aug` | NEW | 0.65 | 0.63 | 0.64 [0.53, 0.75] | 0.37 | 0.29 |

Held-out test split: 37 images, 49 labelled rears, grouped so that no vehicle or scene in it appears in training. Thresholds and the choice of `R1_improved` use the validation split only. The 2025 row comes from different, unrecoverable data and protocol.
<!-- results:end -->

CPU inference time for YOLOv8n at 416 px: about 46 ms per image (Ultralytics log, 12-thread laptop CPU).
Per-class, per-lighting, per-source and darkening-sweep results: [`results/comparison.md`](../results/comparison.md).
The first-round results on a leaky per-image split are archived in `results/v1_per_image_split/` and
should not be quoted.

No variant is better than the baseline: paired F1 differences against B0 are E1 +0.02 [-0.06, +0.11],
E2 -0.05 [-0.14, +0.05], E4 -0.02 [-0.10, +0.06] (`results/paired_comparison.json`). `R1_improved` (E1)
is the model chosen on validation, not a demonstrated improvement.

**What the models actually detect.** Counterfactual edits (`audit/cue_probe.json`) show they use the
red rear cue to call a rear marked: painting red lamps onto unmarked rears turns 10 of 12 into
`reflector_present` for every model. But when the cue is erased from a marked rear, they usually miss
the vehicle rather than flag it as unmarked. On the 6 unmarked rears in the test split, the best model
flags one. **Treat them as detectors of lit vehicle rears, not of missing reflectors.**

**The `reflector_absent` class has only 6 test instances.** Per-class results for it are indicative only.

## Known failure modes

See [ERROR_ANALYSIS.md](ERROR_ANALYSIS.md): front views with lit headlights predicted as marked rears;
unlit front views and vehicles in fog predicted as unmarked; unmarked rears missed or called marked;
scooters, motorcycles and low-resolution vehicles missed. Performance collapses beyond about three
stops of darkening. The night-augmented models (E2, E4) also respond to isolated bright red blobs.

## Ethical considerations

A false "no reflector" flag on a real vehicle could lead to unfair attention to its driver, who
is likely to be a low-income informal worker. Any deployment must keep a human in the loop,
report aggregate counts rather than identify vehicles, and avoid storing faces or number plates.

## Licence

Weights inherit a non-commercial research restriction from the ExDark training images; see
[LICENSES.md](../LICENSES.md).
