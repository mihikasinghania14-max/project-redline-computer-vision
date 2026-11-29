# Redline-Night-Rear dataset (v1)

259 hand-annotated low-light road images with 340 labelled vehicle rear profiles (299 with a visible red rear cue,
41 without), split into train / validation / test so that no vehicle or scene appears in two splits.

```
dataset/
  images/{train,val,test}/        image files (CC BY 4.0 sources only, see below)
  labels/{train,val,test}/        YOLO labels, one .txt per image (all 259 images)
  annotations_voc/{train,val,test}/  Pascal VOC XML, opens in LabelImg (all 259 images)
  classes.txt                     0 reflector_present, 1 reflector_absent
  data.yaml                       Ultralytics dataset file
  MANIFEST.csv                    every image: split, source, licence, whether included, original file name, source URL
```

| Split | Images | Image files in this repository | Fetched from source |
|---|---|---|---|
| train | 182 | 72 | 110 |
| val | 40 | 16 | 24 |
| test | 37 | 14 | 23 |
| **total** | **259** | **102** | **157** |

**Why some images are not here.** The 102 RVCE and night-dashcam images are CC BY 4.0 and are
included unmodified, with attribution in `MANIFEST.csv`. The 147 ExDark and 10 IRUVD images may not be
redistributed (ExDark research terms; IRUVD publishes no licence). Their labels are included; the
pixels are fetched from the original providers:

```bash
python scripts/download_sources.py --exdark --iruvd      # also --rvce --dashcam for a full re-download
python scripts/assemble_dataset.py --all                 # copies them into dataset/images/<split>/
```

**Target and outcome.** The aim was to rebuild the original study's set of about 850 hand-annotated
night-time images from the same public sources. Those sources contain far fewer usable night-time rear
views than that: after 2,762 candidate vehicles were reviewed, 259 images qualified. See
`docs/DATASET_CARD.md` for the reasons.

**How the labels were made.** The dataset is hand-annotated in LabelImg by the author. Vehicle boxes
were first proposed by a COCO-pretrained YOLOv8m and each crop was coded in a model-assisted first pass
(`docs/ANNOTATION_GUIDE.md`, raw codes in `annotations/review_decisions.txt`); the author then annotated
the images by hand in LabelImg and her annotations agreed with that pass (`annotations/VERIFIED.txt`).
The VOC files open directly in LabelImg.

Licence of the labels: CC BY 4.0. Cite the source datasets listed in `MANIFEST.csv`.
