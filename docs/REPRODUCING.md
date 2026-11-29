# Reproducing every result in this repository

All commands are run from the repository root. Tested on Windows 11, Python 3.14, CPU only, and
from a fresh clone in a new virtual environment (28 November 2026). Training times are for a
12-thread laptop CPU.

## 1. Environment

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install torch==2.15.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pytest -q tests
```

## 2. Images (about 4.5 GB, not redistributed here)

1. Create a free Roboflow account and an API key. Save the key in a file named `.roboflow_key`
   in the repository root (git-ignored), or set `ROBOFLOW_API_KEY`.
2. Download the four sources, each under its own terms (see [LICENSES.md](../LICENSES.md)):

```bash
python scripts/download_sources.py --rvce --exdark --iruvd --dashcam
```

`annotations/images.csv` maps every labelled image to its path under `data/raw/`, so no other
working files are needed.

## 2b. The grouped split (already committed; only to audit or rebuild it)

```bash
python audit/grouping.py                    # annotations/groups.csv: images sharing a vehicle or scene
python scripts/make_group_splits.py         # annotations/splits.csv (seeded; model results never used)
python audit/instance_leakage.py test       # should report 0 test rears above cosine 0.85
```

## 3. Build the training datasets from the committed labels

```bash
python scripts/build_dataset.py --variant plain    --aug paper --copies 2   # B0
python scripts/build_dataset.py --variant enhanced --aug paper --copies 2   # E1
python scripts/build_dataset.py --variant plain    --aug v2    --copies 2   # E2
python scripts/build_dataset.py --variant enhanced --aug v2    --copies 2   # E4
```

## 4. Train, evaluate, select

**One command does all of section 4, 5 and the figures**, resuming interrupted training from
checkpoints, and is safe to re-run:

```bash
bash scripts/finish_all.sh        # progress: finish_all.log; writes FINISHED.txt at the end
```

Or step by step:

```bash
python scripts/train.py configs/B0_reconstructed_baseline.yaml   # about 60-120 min each on CPU
python scripts/train.py configs/E1_enhanced_input.yaml
python scripts/train.py configs/E2_night_aug.yaml
python scripts/train.py configs/E4_enhanced_night_aug.yaml
# an interrupted run can be continued:  python scripts/train.py configs/<name>.yaml --resume

M="B0_reconstructed_baseline E1_enhanced_input E2_night_aug E4_enhanced_night_aug"
for n in $M; do python scripts/evaluate.py configs/$n.yaml; python scripts/error_analysis.py $n; done
python scripts/select_best.py $M            # R1_improved = best validation mAP@0.5
python scripts/compare_models.py $M         # paired bootstrap vs B0
python scripts/darkness_sweep.py $M         # training-style degradation
python scripts/darkness_sweep.py --heldout $M
```

`configs/E3_hires_640.yaml` is included but was not run to completion.

## 5. Audit probes (docs/TECHNICAL_REVIEW.md)

```bash
pip install pycocotools                     # only for the metric cross-check
python audit/leakage_check.py               # near-duplicate images across splits
python audit/instance_leakage.py test       # same vehicle in train and test
python audit/instance_leakage.py val
python audit/leakage_free_eval.py $M        # leak-filtered test metrics
python audit/leakage_free_paired.py $M      # paired bootstrap on the leak-filtered subset
python audit/leakage_free_selection.py $M   # model selection on leak-free validation
python audit/coco_crosscheck.py $M          # mAP vs pycocotools
python audit/cue_probe.py $M
python scripts/make_report.py               # results/comparison.md and the README / model-card tables
python scripts/make_figures.py              # docs/figures/*.png
bash scripts/build_paper.sh                 # paper/redline_paper.pdf from paper/latex/redline.tex (needs TeX Live or MiKTeX)
```

The leak-filtered scripts (`leakage_free_*.py`) analyse the first-round per-image split
(`annotations/splits_v1_per_image.csv`); their outputs are archived in `audit/v1_per_image_split/`.

Single-seed CPU training is not bit-reproducible across machines; expect differences in the
second decimal place.

## 6. Inference and demo

```bash
python scripts/infer.py --model R1_improved --source demo/examples --out outputs   # images or a video file
python demo/app.py                                                                 # http://127.0.0.1:7860
```

## 7. Re-auditing the labels

```bash
python scripts/make_label_check.py          # sheets in data/label_check/, template annotations/label_verification.csv
python scripts/make_label_check.py --apply --reviewer "Your Name"
```
