# Dataset card: Redline-Night-Rear v1 (November 2026)

A new set of night-time vehicle rears built from the public sources used in the 2025 working paper,
aiming for the same size as that study (~850 images). Results on it are not directly comparable with
the 2025 paper, which used a different set and protocol.

## Summary

| | |
|---|---|
| Task | Two-class object detection of vehicle **rear profiles**: `reflector_present`, `reflector_absent` (definitions in [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md)) |
| Target | ~850 hand-annotated images, the size of the 2025 dataset |
| Images kept | **259** (all that qualified; see below) |
| Annotation | hand-annotated by the author in LabelImg, after a model-assisted first pass with which her annotations agreed |
| Labelled rear profiles | **340** (`reflector_present` 299, `reflector_absent` 41) |
| Crops reviewed to obtain them | 2,762 vehicle proposals on 58 review sheets |
| Splits (grouped: images sharing a vehicle or scene stay together; see below) | train 182 / val 40 / test 37 images, 185 groups |
| Label files | `annotations/labels.csv`, `annotations/splits.csv`, `annotations/groups.csv`, `annotations/images.csv` (manifest), `annotations/voc/*.xml` (LabelImg), `annotations/review_decisions.txt` (raw reviewer codes) |
| Images | The 102 CC BY 4.0 images are in `dataset/`. ExDark and IRUVD images are fetched with `scripts/download_sources.py` (their terms do not allow redistribution). |

### Composition

| Source | Licence of images | Kept images | present | absent | Notes |
|---|---|---|---|---|---|
| ExDark (Car/Bus/Motorbike folders) | non-commercial research only | 147 | 172 | 29 | worldwide web photos, low light |
| Night dashcam (Roboflow `dlcv-ubmpl/night-vehicle-0loxh` v3) | CC BY 4.0 | 89 | 101 | 12 | following-vehicle view at night; **added source, not in the 2025 paper** |
| RVCE (Roboflow `rvce-bangalore/nighttime-vehicle-detection` v1) | CC BY 4.0 | 13 | 14 | 0 | only 53 low-light colour source images exist |
| IRUVD (West Bengal) | no licence published | 10 | 12 | 0 | daylight; mostly front/side views |
| PVDN | CC0 | 0 | 0 | 0 | excluded: grayscale, oncoming vehicles only |

Split detail (boxes): train 216 P / 29 A; val 40 P / 6 A; test 43 P / 6 A.

**How the split was made.** `audit/grouping.py` links two images when their whole-image hashes are
near-identical or when any labelled rear in one closely matches a rear in the other (grayscale crop
cosine >= 0.75), and takes connected components as groups. `scripts/make_group_splits.py` assigns
whole groups to splits (70/15/15 per source, minority class spread across splits, seeded; model
results never consulted). Groups larger than 20 images (one long dashcam drive) go to training.
After splitting, no test or validation rear has a training rear above cosine 0.85
(`audit/instance_leakage.py`). The earlier per-image split is kept as
`annotations/splits_v1_per_image.csv`; it leaked (`docs/TECHNICAL_REVIEW.md`).

## Why the dataset is much smaller than 850 images

The target was ~850 hand-annotated images. Every candidate that the selection rule produced
was reviewed (2,762 crops), and only images with at least one judgeable rear profile and no
unjudgeable one were kept. Of 392 judgeable rears found, 340 are in kept images. The yield was low for reasons that are themselves findings:

1. **The paper's sources contain few night-time rear views.** ExDark and RVCE are mostly
   front, side and parked-vehicle photographs; IRUVD is daylight street photography taken
   facing traffic (3% of its crops were rear profiles). Only the dashcam source, added here, is dominated by rear views.
2. **At night almost every visible rear is lit.** Of the 392 judgeable rear profiles found in review, 349 (89%) show
   a red cue (almost always a lit tail-lamp). Unlit, unmarked rears (the condition the project
   cares about) are rare in public data because photographers and dashcams record vehicles that
   are visible. The paper's 85% "absent" figure for rickshaws came from a daylight sample and
   measures something different (fitted reflectors in daylight, not visible cues at night).
3. Very few Indian three-wheelers appear at night in any of the sources: one judgeable
   rickshaw rear was found in review, and its image was not kept.

Padding the set to 850 with unjudgeable or front-view images would have produced wrong labels,
so it was not done.

## Known limitations

* Hand-annotated by one annotator (the author, in LabelImg) after a model-assisted first pass;
  no second human annotator, so no inter-annotator agreement. Boxes come from a COCO-pretrained
  proposal model, so rears it did not propose are unlabelled.
* Grouping relies on visual similarity; frames from one drive that look dissimilar can still share
  a scene. The test set has 6 unmarked rears, so per-class results for them remain indicative only.
* Severe class imbalance (41 unmarked of 340); per-class absent metrics have very wide uncertainty. Bootstrap CIs are reported.
* Lamps and reflectors are not distinguished (see the annotation guide).
* Little Indian night data; results do not establish performance on Indian roads.
* ExDark's terms restrict any model trained on it to non-commercial research use.

## Intended use

Research on low-light rear-visibility detection; as a seed set for a properly collected Indian
night-time dataset. **Not** for enforcement or for judging individual drivers.
