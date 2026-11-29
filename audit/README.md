# Audit probes

Scripts behind every finding in [`docs/TECHNICAL_REVIEW.md`](../docs/TECHNICAL_REVIEW.md). Each
writes a JSON next to it; `v1_per_image_split/` holds the outputs from the first (leaky) split.

| Script | Question it answers |
|---|---|
| `leakage_check.py` | Are near-duplicate images (difference hash) in two splits? |
| `instance_leakage.py [test\|val]` | Does the same vehicle (rear crop similarity) appear in training? |
| `grouping.py` | Builds `annotations/groups.csv`: images sharing a vehicle or scene |
| `leakage_free_eval.py`, `leakage_free_paired.py`, `leakage_free_selection.py` | Results and model choice with leaking images removed (v1 split) |
| `coco_crosscheck.py` | Does our mAP match pycocotools? |
| `cue_probe.py` | Does the model use the red rear cue? Erase / paint lamps, grayscale, controls |

Image sheets the scripts produce (`*.jpg`) contain third-party image crops and are not committed.
