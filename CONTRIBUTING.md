# Contributing

Thank you for helping. This project is research code with a road-safety purpose, so the bar is
correctness and honesty of results before features.

## Ground rules

1. **Never report a number you did not compute from files in this repository.** Every table in
   the README, paper and cards is generated or checked by a script in `scripts/` or `audit/`.
2. **Keep the test split untouched.** Choose thresholds, checkpoints and models on validation only.
3. **Respect the grouped split.** New images must be added to `annotations/groups.csv` so that the
   same vehicle or scene never appears in two splits (`tests/test_annotations.py` enforces this).
4. **Do not commit third-party images or crops of them** except CC BY 4.0 material with
   attribution (see `LICENSES.md`). Do not commit model weights; see `models/README.md`.
5. **Label conventions** are in `docs/ANNOTATION_GUIDE.md`; record who labelled and how.

## Development

```bash
pip install -e ".[dev,demo,data]"     # after installing torch for your platform
ruff check .
pytest -q tests
```

CI (`.github/workflows/ci.yml`) runs the linter and the annotation-integrity tests on every push;
they need no images or GPU.

## Reporting a problem with a result

Open an issue with the command you ran, the output, and the commit hash. Problems found by the
independent review are tracked in `docs/TECHNICAL_REVIEW.md`.
