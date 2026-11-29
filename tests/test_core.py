import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from redline.annotate import read_decisions, yolo_line  # noqa: E402
from redline.augment import add_glare, darken, night_augment_v2, paper_augment  # noqa: E402
from redline.enhance import enhance  # noqa: E402
from redline.metrics import Box, average_precision, confusion, iou, prf_at  # noqa: E402


def test_iou():
    assert iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert iou((0, 0, 10, 10), (10, 10, 20, 20)) == 0.0
    assert abs(iou((0, 0, 10, 10), (5, 0, 15, 10)) - 50 / 150) < 1e-9


def test_perfect_detector():
    gts = {"a": [Box(0, (0, 0, 10, 10)), Box(1, (20, 20, 40, 40))]}
    preds = {"a": [Box(0, (0, 0, 10, 10), 0.9), Box(1, (20, 20, 40, 40), 0.8)]}
    assert average_precision(gts, preds, 0) > 0.99
    r = prf_at(gts, preds, 1, 0.5)
    assert r["precision"] == 1 and r["recall"] == 1
    m = confusion(gts, preds, 2, 0.5)
    assert m[0, 0] == 1 and m[1, 1] == 1 and m.sum() == 2


def test_ap_matches_coco_step_rule():
    # one GT, two predictions: a FP at 0.9 then the TP at 0.8 -> precision envelope 0.5 at recall 1
    gts = {"a": [Box(0, (0, 0, 10, 10))]}
    preds = {"a": [Box(0, (50, 50, 60, 60), 0.9), Box(0, (0, 0, 10, 10), 0.8)]}
    assert abs(average_precision(gts, preds, 0) - 0.5) < 1e-9
    # no predictions -> AP 0; no ground truth -> NaN
    assert average_precision(gts, {"a": []}, 0) == 0.0
    assert average_precision({"a": []}, preds, 0) != average_precision({"a": []}, preds, 0)


def test_class_confusion_and_background():
    gts = {"a": [Box(1, (0, 0, 10, 10))], "b": []}
    preds = {"a": [Box(0, (0, 0, 10, 10), 0.9)], "b": [Box(0, (0, 0, 5, 5), 0.9)]}
    m = confusion(gts, preds, 2, 0.5)
    assert m[1, 0] == 1  # absent predicted as present
    assert m[2, 0] == 1  # background predicted as present
    assert prf_at(gts, preds, 0, 0.5)["FP"] == 2


def test_darken_monotone_and_glare():
    img = np.full((32, 32, 3), 180, np.uint8)
    a, b = darken(img, 0.5), darken(img, 0.125)
    assert img.mean() > a.mean() > b.mean()
    rng = np.random.default_rng(0)
    assert add_glare(np.zeros((64, 64, 3), np.uint8), rng).max() > 100
    for fn in (paper_augment, night_augment_v2):
        out = fn(img, rng)
        assert out.shape == img.shape and out.dtype == np.uint8


def test_enhance_brightens_dark_image():
    img = np.random.default_rng(1).integers(0, 40, (64, 64, 3)).astype(np.uint8)
    assert enhance(img).mean() > img.mean()


def test_yolo_line_and_decisions(tmp_path):
    assert yolo_line(1, (0, 0, 50, 100), 100, 200) == "1 0.250000 0.250000 0.500000 0.500000"
    f = tmp_path / "d.txt"
    f.write_text("# comment\n0 PAF FX\n1 pau # rickshaws\n")
    d = read_decisions(f)
    assert d == {0: "PAFFX", 1: "pau"}
