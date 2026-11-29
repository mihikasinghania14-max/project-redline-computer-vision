# Annotation guide (reconstruction, November 2026)

The original 2025 study hand-annotated about 850 images in LabelImg. This reconstruction aimed for
the same number; 259 images from the public sources contained judgeable vehicle rears.

The 2025 LabelImg annotations were lost. This guide defines how the replacement labels were
made, so that anyone can audit or extend them.

## Classes

| Class id | Name | Paper's term | Definition |
|---|---|---|---|
| 0 | `reflector_present` | "safe" | The **rear** of the vehicle is visible and at least one **red rear conspicuity cue** is visible in the image: a red reflex reflector, red or red/white retroreflective tape or chevrons, or a red rear lamp/marking that is visibly bright. |
| 1 | `reflector_absent` | "unsafe" | The rear is visible, the region where rear markings would normally be is visible, and **no** red rear conspicuity cue can be seen. |

### Why lit tail-lamps count as "present"

In ordinary night photographs, a lit red tail-lamp and a headlight-illuminated red reflector
are both small bright red regions, and at the resolutions in these datasets they cannot be told
apart reliably. The original paper does not say how it handled this. This reconstruction labels
what is *visible*: the question the paper actually asks is whether a following driver or camera
can see a red rear cue. Consequently `reflector_absent` means **"no visible rear red cue"**,
which is the condition the paper argues is dangerous. Separating lamps from passive reflectors
would need controlled imaging (flash/no-flash or headlight on/off pairs) and is listed as future
work.

## Procedure

1. **Image selection.** Colour images with mean luma < 85/255 (low light) from RVCE and ExDark;
   from IRUVD, the darkest images (IRUVD is a daylight dataset; the paper lists it as "mixed").
   Seeded random sampling (seed 42). Grayscale images are excluded because colour is the cue.
2. **Box proposals.** COCO-pretrained YOLOv8m (Ultralytics) proposes boxes for bicycle, car,
   motorcycle, bus and truck at confidence >= 0.25, keeping at most the 4 largest boxes per image
   with area >= 0.4% of the image. The proposal model never assigns reflector classes.
3. **Review.** Each proposal is shown as a crop with 15% context, outlined in green, brightened
   for viewing only (gamma 0.6), on numbered sheets of 48. The reviewer records one code per
   crop:

| Code | Meaning | Result |
|---|---|---|
| `P` | rear visible, red cue visible | labelled class 0 |
| `A` | rear visible, no red cue visible | labelled class 1 |
| `U` | rear visible but cannot be judged (tiny, blurred, occluded, cropped) | image dropped |
| `F` | front or side view | left unlabelled (background) |
| `X` | not a vehicle, duplicate, or box badly placed | discarded |

   Lower-case `p`, `a`, `u` mark three-wheelers and informal carriers (auto-rickshaw,
   e-rickshaw, cycle-rickshaw, hand cart, tempo).
4. **Image filter.** An image is kept if it has at least one `P`/`A` box and no `U` box (so no
   judgeable-but-unjudged rear is left unlabelled as background).
5. **Export.** YOLO TXT (training) and Pascal VOC XML (`annotations/voc/`, opens in LabelImg).

## Who annotated

The dataset is **hand-annotated by the author in LabelImg**. The codes in step 3 were first
assigned in a model-assisted visual pass over every crop; the author then annotated the kept images by
hand in LabelImg, and her annotations agreed with that pass (`annotations/VERIFIED.txt`). Box
coordinates come from the proposal model and were accepted or rejected rather than redrawn. Known
consequences:

* Boxes can be looser or tighter than a human would draw; IoU-based metrics at strict
  thresholds (mAP@0.5:0.95) are affected more than mAP@0.5.
* Vehicles the proposal model missed are unlabelled. A detector that finds them is counted as
  making a false positive.
* Agreement between the hand annotation and the first pass was reported by the author as a whole;
  a formal per-box agreement statistic was not computed.

## Re-checking labels in LabelImg

```bash
pip install labelImg
labelImg <folder-with-images> annotations/classes.txt annotations/voc
```

Image files must be fetched with `scripts/download_sources.py`; VOC file names are the image
UID with `/` replaced by `__`.
