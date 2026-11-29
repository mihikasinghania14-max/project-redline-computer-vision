"""Integrity tests for the committed annotation files. They need no images, so they run in CI."""
import csv
from collections import Counter
from pathlib import Path

ANN = Path(__file__).resolve().parents[1] / "annotations"


def rows(name):
    return list(csv.DictReader(open(ANN / name)))


def test_no_group_crosses_splits():
    split_of_group = {}
    for r in rows("splits.csv"):
        assert split_of_group.setdefault(r["group"], r["split"]) == r["split"], f"group {r['group']} in two splits"


def test_split_images_are_in_manifest_and_groups():
    manifest = {r["uid"] for r in rows("images.csv")}
    groups = {r["uid"] for r in rows("groups.csv")}
    for r in rows("splits.csv"):
        assert r["uid"] in manifest and r["uid"] in groups


def test_split_sizes_and_minority_class_present_everywhere():
    sp = {r["uid"]: r["split"] for r in rows("splits.csv")}
    assert Counter(sp.values()) == {"train": 182, "val": 40, "test": 37}
    absent = Counter(sp[r["uid"]] for r in rows("labels.csv") if r["uid"] in sp and r["code"] == "A")
    assert all(absent[s] >= 5 for s in ("train", "val", "test"))


def test_label_codes_and_boxes_valid():
    for r in rows("labels.csv"):
        assert r["code"] in {"P", "A", "U", "F", "X"}
        x1, y1, x2, y2 = (float(r[k]) for k in ("x1", "y1", "x2", "y2"))
        assert 0 <= x1 < x2 and 0 <= y1 < y2


def test_kept_images_have_no_unjudgeable_rear():
    by_img = {}
    for r in rows("labels.csv"):
        by_img.setdefault(r["uid"], []).append(r)
    for uid, rs in by_img.items():
        if rs[0]["image_kept"] == "1":
            assert any(x["code"] in "PA" for x in rs) and not any(x["code"] == "U" for x in rs), uid


def test_verification_template_starts_blank():
    assert all(r["verified"] == "" for r in rows("label_verification.csv"))
