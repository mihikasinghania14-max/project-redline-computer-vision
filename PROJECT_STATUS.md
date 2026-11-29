# PROJECT_STATUS

Working log for Project Redline. Newest entries first within each section.

## Decisions (28 Nov 2026)

- Dataset: build a new set of night-time rear views from the 2025 public sources, aiming for ~850 hand-annotated images.
- Licence: AGPL-3.0 for code (Ultralytics compatibility), CC BY 4.0 for documentation, paper and figures. Fieldwork photographs: all rights reserved.
- Fieldwork photographs included (phone number blurred). Louver-Optic described at a high level only, with no CAD, dimensions or patent analysis, while a patent filing is considered.

## Stage log

| Stage | Status | Notes |
|---|---|---|
| 1. Review of the 2025 paper | Done | Set-up and reported results in `docs/ORIGINAL_MODEL.md`. |
| 2. Data sourcing | Done | RVCE, ExDark, IRUVD and a CC BY 4.0 night dashcam set; manifest `annotations/images.csv`. |
| 3. Annotation | Done | 2,762 crops reviewed; 259 images, 340 rears (299 marked, 41 unmarked). Target was ~850; 259 images qualified. Model-assisted first pass, then hand-annotated by the author in LabelImg. |
| 4. First round (per-image split) | Superseded | Repeated vehicles across splits; archived in `results/v1_per_image_split/`. |
| 5. Technical review | Done | `docs/TECHNICAL_REVIEW.md` (sections 1-10, then 11 for the re-run). |
| 6. Grouped split + protocol | Done | 185 groups; train/val/test 182/40/37; protocol committed before results (`docs/PROTOCOL_v2.md`). |
| 7. Retraining and evaluation | Done | B0 F1 0.66; E1 0.68 (= R1); E2 0.61; E4 0.64. No variant improves on B0 (paired CIs span zero). Unmarked rears: best model finds 1 of 6. |
| 8. Probes | Done | No leakage; mAP matches pycocotools; cue probe: models detect lit rears, do not flag missing cues. |
| 9. Repository | Done | README, model and dataset cards, CI (ruff + 13 tests), demo, figures generated from results, LaTeX paper. |
| 10. GitHub | Done | Published at github.com/mihikasinghania14-max/project-redline-computer-vision. |

## Open issues

- Only 41 unmarked rears exist in the data; 6 in test. The target class is effectively not learned.
- Weights not published (ExDark non-commercial terms); decide before any release.

## Next steps

1. Add a second annotator on a sample to measure inter-annotator agreement.
2. Collect consented night footage from the Kanpur corridors, labelled to separate lamps from reflectors and rich in unmarked rears; add it with groups by drive.
3. Run the stepped-wedge study in `impact/STUDY_DESIGN.md`, using the detector only as a counting aid with human checks.
4. Finish E3 (640 px) and add seeds on a GPU; consider a dedicated rear-cue classifier on detected rears.
