# PROJECT_STATUS

Living log of the Project Redline reconstruction. Newest entries first within each section.

## Decisions taken with the author (28 Nov 2026)

- Original dataset, labels, code and weights are lost. Author instructed: find images and hand-annotate ~850 images again.
- Licence: AGPL-3.0 for code (Ultralytics compatibility), CC BY 4.0 for documentation, paper and figures. Fieldwork photographs: all rights reserved.
- Fieldwork photographs may be included (identifiable phone number blurred). Louver-Optic invention described at a high level only: no CAD, dimensions or patent analysis, because the invention paper is marked confidential pending filing.
- GitHub: local repository only for now; the author will push.

## Stage log

| Stage | Status | Notes |
|---|---|---|
| 1. Audit | Done | `docs/AUDIT.md`. Original paper found; no data, code or weights survive. Cow/image-612 anecdote and 30% near-miss figure have no supporting records. |
| 2. Data sourcing | Done | RVCE, ExDark, IRUVD and a CC BY 4.0 night dashcam set; manifest `annotations/images.csv`. |
| 3. Annotation | Done | 2,762 crops reviewed; 259 images, 340 rears (299 marked, 41 unmarked). Target was the original ~850; 259 images qualified. Model-assisted first pass, then hand-annotated by the author in LabelImg (agreed). |
| 4. First round (per-image split) | Superseded | Leakage found by the review; archived in `results/v1_per_image_split/`. |
| 5. Independent review | Done | `docs/TECHNICAL_REVIEW.md` (sections 1-10, then 11 for the re-run). |
| 6. Grouped split + protocol | Done | 185 groups; train/val/test 182/40/37; protocol committed before results (`docs/PROTOCOL_v2.md`). |
| 7. Retraining and evaluation | Done | B0 F1 0.66; E1 0.68 (= R1); E2 0.61; E4 0.64. No variant improves on B0 (paired CIs span zero). Unmarked rears: best model finds 1 of 6. |
| 8. Probes | Done | Leakage 0; mAP matches pycocotools; cue probe: models detect lit rears, do not flag missing cues. |
| 9. Repository | Done | README with system diagram and generated results; model/dataset cards; CI (ruff + 13 tests); demo; figures from data; Word/PDF paper export. |
| 10. GitHub | Local repository ready | Upload zip and history bundle produced by `scripts/make_upload_zip.sh`; push by the author. |

## Unresolved issues

- Only 41 unmarked rears exist in the data; 6 in test. The target class is effectively not learned.
- No primary records for the 500+ reflectors, per-corridor counts, 16+ officers, inspection agreement, or the near-miss figure.
- Weights not published (ExDark non-commercial terms); decide before any release.

## Next steps

1. Add a second annotator on a sample to measure inter-annotator agreement.
2. Collect consented night footage from the Kanpur corridors, labelled to separate lamps from reflectors and rich in unmarked rears; add it with groups by drive.
3. Run the stepped-wedge study in `impact/NEAR_MISS_ANALYSIS.md`, using the detector only as a counting aid with human checks.
4. Finish E3 (640 px) and add seeds on a GPU; consider a dedicated rear-cue classifier on detected rears.
5. Locate records behind the deployment figures, or drop the near-miss figure from all materials.
