# Project Redline

![License: AGPL-3.0](https://img.shields.io/badge/code-AGPL--3.0-blue) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue) ![YOLOv8](https://img.shields.io/badge/model-YOLOv8n-red)

Detecting vehicles with no visible rear reflector in night-time road images, and the road-safety
work in Kanpur, India that grew out of it.

In India, being hit from behind is the most common way people die on the road (19.5% of road
deaths in 2022, MoRTH). Rickshaws, e-rickshaws and small goods carriers are the hardest vehicles to
see at night, and many of them have no working rear reflector. Redline trains a small object detector
to find vehicle rears in low-light images and to flag the ones that show no red reflector, tape or
lamp.

This repository builds on my 2025 working paper. It contains the dataset, the training and
evaluation code, four trained model configurations, a web demo and the paper.

**Paper:** [paper/redline_paper.pdf](paper/redline_paper.pdf) (LaTeX source in [paper/latex/](paper/latex))

![System overview](docs/figures/system_overview.png)

## Results

Test results on 37 held-out night-time images (49 vehicle rears). Images that show the same vehicle
or scene were kept in one split, so nothing in the test set was seen during training.

<!-- results:start -->
| Model | Type | Precision | Recall | F1 [95% CI] | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|---|---|
| `B0_reconstructed_baseline` | baseline | 0.69 | 0.63 | 0.66 [0.55, 0.76] | 0.45 | 0.36 |
| `E1_enhanced_input` (= `R1_improved`) | variant | 0.67 | 0.69 | 0.68 [0.57, 0.80] | 0.44 | 0.37 |
| `E2_night_aug` | variant | 0.69 | 0.55 | 0.61 [0.50, 0.72] | 0.40 | 0.34 |
| `E4_enhanced_night_aug` | variant | 0.65 | 0.63 | 0.64 [0.53, 0.75] | 0.37 | 0.29 |

Held-out test split: 37 images, 49 labelled rears, grouped so that no vehicle or scene in it appears in training. Thresholds and the choice of `R1_improved` use the validation split only.
<!-- results:end -->

![Precision, recall and F1 with 95% intervals](docs/figures/results_ci.png)

In short:

- The detector finds vehicle rears reasonably well: F1 0.66 to 0.70 for finding the rear, and 0.61
  to 0.68 once it also has to say whether a reflector is visible.
- None of the three changes I tried (brightness normalisation, night-time augmentation, or both)
  did better than the baseline once the numbers were tested properly.
- It mostly misses vehicles whose rear is completely unmarked, which is the case that matters most
  for safety. When I erased the lamps from marked vehicles in test images, the model usually lost
  the vehicle rather than flagging it.
- Performance holds for about two stops of darkening and drops sharply after three.

The full tables, per-class numbers and darkening experiments are in
[results/comparison.md](results/comparison.md), and the paper discusses them in detail.

Here is the best model on eight test frames. Titles in red are where it disagrees with the labels:

![Example predictions](docs/figures/examples_r1.png)

## Dataset

The aim was to rebuild a set of about 850 night-time images, the size of the 2025 dataset, from the
same public sources. Those sources turned out to contain far fewer usable rear views at night, so
the final set is **259 images with 340 labelled vehicle rears**, hand-annotated in LabelImg (299
with a visible red rear cue, 41 without).

![Review outcome](docs/figures/data_funnel.png)

Everything is in [dataset/](dataset/README.md), split into train, validation and test, with YOLO
labels and LabelImg XML for every image. The 102 images from CC BY 4.0 sources are included. ExDark
and IRUVD don't allow redistribution, so those 157 images are downloaded from their providers:

```bash
python scripts/download_sources.py --exdark --iruvd
python scripts/assemble_dataset.py --all
```

More detail: [dataset card](docs/DATASET_CARD.md) and [annotation guide](docs/ANNOTATION_GUIDE.md).

## Installation

```bash
git clone https://github.com/mihikasinghania14-max/project-redline-computer-vision.git
cd project-redline-computer-vision
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install torch==2.15.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pytest -q tests
```

Tested with Python 3.14 on Windows 11, CPU only.

## Usage

Run a model on images or a video:

```bash
python scripts/infer.py --model R1_improved --source demo/examples --out outputs
```

Or start the web demo, which takes an image or video and shows the boxes, confidence scores and
which vehicles are flagged:

```bash
python demo/app.py        # http://127.0.0.1:7860
```

![Web demo](docs/figures/demo_screenshot.jpg)

Model weights aren't stored in the repository (see [models/README.md](models/README.md)); train
them with the commands below, about one to two hours each on a laptop CPU.

## Training and evaluation

```bash
python scripts/build_dataset.py --variant plain --aug paper --copies 2     # repeat per config
python scripts/train.py configs/B0_reconstructed_baseline.yaml
python scripts/evaluate.py configs/B0_reconstructed_baseline.yaml
```

To run everything end to end (all four models, evaluation, figures and report):

```bash
bash scripts/finish_all.sh
```

| Config | What it changes |
|---|---|
| `B0_reconstructed_baseline` | YOLOv8n at 416 px, following the 2025 setup |
| `E1_enhanced_input` | brightens dark images (adaptive gamma + CLAHE) before detection |
| `E2_night_aug` | trains with realistic darkening, glare and sensor noise |
| `E4_enhanced_night_aug` | both of the above |

The evaluation rules were fixed before any final result existed ([docs/PROTOCOL_v2.md](docs/PROTOCOL_v2.md)),
and every step is listed in [docs/REPRODUCING.md](docs/REPRODUCING.md).

## Road-safety work in Kanpur

The research led to reflector-fitting drives with the Kanpur Traffic Police in late 2025. Working
with more than 16 officers, we fitted over 500 recycled reflectors to rickshaws and goods carriers
across six corridors, talked to drivers about being seen at night, and ran an "I commit to road
visibility" pledge during Yatayat Maah, the city's road-safety month.

| | |
|---|---|
| ![Fitting a reflector to an e-rickshaw with a traffic officer](impact/photos/erickshaw_officer_install.jpg) | ![With Kanpur Traffic Police officers](impact/photos/police_team.jpg) |

The next step is to use the detector on fixed-camera night footage to measure how many vehicles
on these corridors are still unmarked, before and after fitting. More in [impact/](impact/README.md).

## Repository structure

```
dataset/      images, YOLO labels and LabelImg XML, by split
annotations/  label tables, image manifest, groups and splits
configs/      one YAML file per model
redline/      library code: augmentation, enhancement, metrics, inference
scripts/      download, build, train, evaluate, figures
demo/         web demo and example images
results/      metrics, predictions and comparison tables
docs/         dataset and model cards, guides, figures
paper/        the paper (PDF and LaTeX)
impact/       the Kanpur deployment and photographs
audit/        checks for data leakage and model behaviour
tests/        unit tests
```

## Limitations

The dataset is small and has only 41 unmarked rears, so the model has very little to learn the
most important case from. A lit tail-lamp and a reflector look the same in an ordinary photo, so the
labels don't separate them. There are almost no night-time images of Indian informal vehicles in
public data, and that is what this project needs next. The model is a research tool and shouldn't be
used to penalise drivers.

## License

Code is AGPL-3.0, documentation, labels and results are CC BY 4.0, and the photographs are all
rights reserved. See [LICENSES.md](LICENSES.md) for details.

## Citation

If you use this work, please cite it using [CITATION.cff](CITATION.cff).

## Acknowledgements

Thanks to the Kanpur Traffic Police, the Office of the Mayor of Kanpur, the drivers who took part,
Ishan Mittal for reviewing the 2025 draft, and the authors of the RVCE, IRUVD, ExDark and Roboflow
night-vehicle datasets.
