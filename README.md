# Project Redline

**Finding vehicles that cannot be seen from behind at night.** Redline is a computer-vision study
and road-safety project from Kanpur, India. It trains a lightweight detector to find vehicle rear
profiles in low-light images and to flag those with no visible red rear reflector, tape or lamp, and
connects that work to reflector-fitting drives carried out with the Kanpur Traffic Police.

In India, being hit from behind is the largest single category of road-crash deaths (19.5% of
fatalities in 2022, MoRTH). Informal vehicles such as rickshaws and goods carriers often run
without working rear reflectors, although Rule 104 of the Central Motor Vehicles Rules requires them.

![System overview](docs/figures/system_overview.png)

**Paper:** [paper/redline_paper.pdf](paper/redline_paper.pdf) (LaTeX source in [paper/latex/](paper/latex)).

> **Status.** This repository is a documented reconstruction of a 2025 working paper whose data,
> code and weights were lost. Every result is labelled **ORIGINAL** (reported in 2025, unverifiable),
> **RECONSTRUCTED** (our rebuild of the 2025 setup) or **NEW** (an improvement experiment), and every
> number in this README is generated from files in the repository. An independent technical review
> ([docs/TECHNICAL_REVIEW.md](docs/TECHNICAL_REVIEW.md)) found and fixed several problems, including
> leakage between training and test images; the results below are from the corrected, grouped split.

## What we found

1. **A small detector finds lit vehicle rears at night reasonably well.** On a held-out test set in
   which no vehicle or scene appears in training (37 images, 49 rears), the rebuilt 2025 baseline
   reaches F1 0.66 (95% CI 0.55 to 0.76); with reflector status ignored, rear detection reaches F1 0.70.
2. **It does not yet find the vehicles that matter most.** Of the 6 unmarked rears in the test set,
   the baseline flags none and the best model one. A counterfactual test explains why: when the lamps
   are erased from 83 marked rears, the models mostly lose the vehicle (B0 misses 26 against 16 in a
   random-pixel control) instead of flagging it as unmarked (6 against 2).
3. **None of the three improvements beats the baseline.** Brightness normalisation, night
   augmentation and both together change F1 by +0.02, -0.05 and -0.02; every 95% interval includes
   zero. This was the test fixed in [docs/PROTOCOL_v2.md](docs/PROTOCOL_v2.md) before any result existed.
4. **Earlier gains were an artefact of leakage.** On the first, per-image split the same vehicles
   appeared in training and test, and brightness normalisation looked like a +0.19 F1 gain. With a
   grouped split it is +0.02. The review that found this is in [docs/TECHNICAL_REVIEW.md](docs/TECHNICAL_REVIEW.md).
5. **Darkness is the main failure mode.** On a darkening the models never saw in training, F1 holds
   at 0.52 to 0.59 two stops darker and falls to 0.35 to 0.41 at three stops; at four stops the
   baseline and E2 drop to 0.08 and 0.07 while the brightness-normalised E1 and E4 keep 0.22 and 0.26
   (single runs, no interval, so treat this as a lead). Night-augmented models also fire on bright red blobs painted on empty background (E4:
   20 of 39 patches; baseline: 3).
6. **The public data barely contain the case that matters.** The aim was to rebuild the original
   ~850-image set; reviewing 2,762 vehicle crops from four public night-time datasets gave 259
   hand-annotated images with 340 usable rears, of which only 41 show no red cue: cameras record what is
   visible. The 2025 paper's ~850 images, 0.81 precision, "below 20 lux" threshold and the
   image-612 anecdote cannot be verified from any surviving file.
7. **The road-safety work is documented separately and graded by evidence.** The model did not choose
   the Kanpur corridors, and the "~30% fewer near misses" figure has no records behind it.

## Results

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

![Precision, recall and F1 with 95% bootstrap intervals](docs/figures/results_ci.png)

More: per-class results, recall by lighting / vehicle type / source, paired tests and both
darkening sweeps in [results/comparison.md](results/comparison.md).

## What the detector actually sees

Real predictions of `R1_improved` on held-out night frames (none of these vehicles or scenes appear
in training). Green: a red rear cue is visible. Red: flagged, no red rear cue.

![Example predictions](docs/figures/examples_r1.png)

The counterfactual test below is the most important result for anyone planning to use the model.
Rears that show a red cue were edited: the lamps were erased, the same number of random pixels
were erased as a control, or colour was removed.

![Cue probe](docs/figures/cue_probe.png)

![Darkening with an unseen degradation](docs/figures/darkness_heldout.png)

## The data

![What review of the proposed crops found](docs/figures/data_funnel.png)

Images come from four public datasets and are **not redistributed** here; `scripts/download_sources.py`
fetches them under each provider's terms. The organised dataset (images from the CC BY 4.0 sources, YOLO and LabelImg labels for all 259 images,
per split) is in [dataset/](dataset/README.md); the source tables are in [annotations/](annotations). See the [dataset card](docs/DATASET_CARD.md) and the
[annotation guide](docs/ANNOTATION_GUIDE.md). The dataset is hand-annotated by the author in LabelImg,
after a model-assisted first pass with which her annotations agreed. The original study used about 850
hand-annotated images; the same public sources yield 259 images with judgeable night-time rears.

## Real-world work in Kanpur

| | |
|---|---|
| ![Fitting a reflector to an e-rickshaw with a traffic officer](impact/photos/erickshaw_officer_install.jpg) | ![With Kanpur Traffic Police officers](impact/photos/police_team.jpg) |

Working with the Kanpur Traffic Police, the project ran reflector-fitting drives on informal vehicles
in late 2025 (documented by photographs); the project reports more than 500 recycled reflectors across
six corridors with more than 16 officers (not independently recorded). The detector motivated this
work but did not choose the corridors and was not trained on Kanpur footage. A previously quoted
"~30% fewer near misses" has no surviving records and is **not** reported as a result. Evidence grading,
all photographs and a study design for measuring the effect properly: [impact/](impact/README.md).

## Quick start

```bash
git clone <this repository> && cd project-redline-computer-vision
python -m venv .venv && source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install torch==2.15.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pytest -q tests                                            # 13 tests, no data needed
```

Weights are not in git ([models/README.md](models/README.md)): obtain them from the author or retrain.
Then:

```bash
python scripts/infer.py --model R1_improved --source demo/examples --out outputs   # images or a video file
python demo/app.py                                                                 # web demo at http://127.0.0.1:7860
```

![Web demo](docs/figures/demo_screenshot.jpg)

## Reproducing everything

[docs/REPRODUCING.md](docs/REPRODUCING.md) lists every command, from download to figures. In short:

```bash
python scripts/download_sources.py --rvce --exdark --iruvd --dashcam          # ~4.5 GB, needs a Roboflow key
python scripts/build_dataset.py --variant plain --aug paper --copies 2        # one per experiment
bash scripts/run_queue.sh B0_reconstructed_baseline E1_enhanced_input E2_night_aug E4_enhanced_night_aug
python scripts/evaluate.py configs/<model>.yaml                               # for each model
python scripts/select_best.py ... && python scripts/make_report.py && python scripts/make_figures.py
```

Training takes about 1 to 2 hours per model on a laptop CPU. Datasets rebuild byte-identically from
the committed manifest; CPU training is deterministic per machine but not bit-identical across machines.

## Repository layout

```
dataset/       organised dataset: images (CC BY sources), YOLO labels and LabelImg XML per split, manifest
annotations/   source label tables, image manifest, groups, split, verification template
audit/         scripts behind every finding of the technical review
configs/       one YAML per experiment
demo/          Gradio web app and CC BY 4.0 example images
docs/          dataset & model cards, annotation guide, reproduction guide, review, figures
impact/        Kanpur deployment record, evidence grading, near-miss analysis, photographs
paper/         revised paper (PDF + LaTeX source) and the critical review of the 2025 paper
redline/       library: augmentation, enhancement, metrics, manifest, inference, plotting style
results/       metrics, predictions, comparison tables; v1_per_image_split/ = superseded results
scripts/       download, annotate, split, build, train, evaluate, sweep, report, figures
tests/         unit tests and annotation-integrity tests (run in CI)
```

## Limitations and responsible use

* Small dataset: 259 hand-annotated images (the original study had ~850) and 340 labelled rears, only 41 without a red cue.
* The detectors find lit vehicle rears; they do not yet reliably flag unmarked ones.
* A lit tail-lamp and a reflector look alike in ordinary photographs; the labels do not separate them.
* Very little Indian night-time imagery of informal vehicles exists in public data.
* Single training run per model, CPU only.
* **Not for enforcement** or for any decision about an individual driver. See the [model card](docs/MODEL_CARD.md).

## Licence, citation, acknowledgements

Code AGPL-3.0; documentation, annotations and results CC BY 4.0; fieldwork photographs all rights
reserved; details in [LICENSES.md](LICENSES.md). Cite with [CITATION.cff](CITATION.cff). Contributions:
[CONTRIBUTING.md](CONTRIBUTING.md).

Thanks to the Kanpur Traffic Police, the Office of the Mayor of Kanpur, the drivers who took part,
and the authors of RVCE, IRUVD, ExDark, PVDN and the Roboflow night-vehicle dataset. Ishan Mittal
reviewed the 2025 draft.
