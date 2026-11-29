"""Download the public image sources used to rebuild the Redline dataset.

None of these images may be redistributed in this repository. Each source has its own terms:

* RVCE Nighttime Vehicle Detection (Roboflow Universe, workspace ``rvce-bangalore``).
  Needs a Roboflow API key, read from ``.roboflow_key`` or ``ROBOFLOW_API_KEY``.
* ExDark (Loh & Chan, 2019). Non-commercial academic research use only; no redistribution.
* IRUVD (Ali, Sarkar & Das, 2023). Research dataset; no licence file published, so treat as
  all-rights-reserved and do not redistribute.

Usage::

    python scripts/download_sources.py --rvce --exdark --iruvd
"""
from __future__ import annotations

import argparse
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

EXDARK_GDRIVE_ID = "1BHmPgu8EsHoFDDkMGLVoXIlCth2dW6Yx"  # from the official ExDark README
IRUVD_GDRIVE_FOLDER = "https://drive.google.com/drive/folders/1WQzpYrYaqbfmeg7d1fSTWIAZRSK2mqwt"
IRUVD_ZIP_ID = "18mhVcvKKPdPkkcBUWYQVcWhuGlgbmx7V"  # IRUVD.zip inside the folder above


def read_roboflow_key() -> str:
    key = os.environ.get("ROBOFLOW_API_KEY", "").strip()
    keyfile = ROOT / ".roboflow_key"
    if not key and keyfile.exists():
        key = keyfile.read_text(encoding="utf-8").strip()
    if not key:
        raise SystemExit("No Roboflow key: set ROBOFLOW_API_KEY or create .roboflow_key")
    return key


def get_rvce() -> None:
    from roboflow import Roboflow

    dest = RAW / "rvce"
    if dest.exists() and any(dest.rglob("*.jpg")):
        print("RVCE already present")
        return
    rf = Roboflow(api_key=read_roboflow_key())
    project = rf.workspace("rvce-bangalore").project("nighttime-vehicle-detection")
    print("RVCE versions:", [v.version for v in project.versions()])
    project.version(1).download("yolov8", location=str(dest))


def get_dashcam() -> None:
    """Night dashcam frames following vehicles from behind (Roboflow ``dlcv-ubmpl``, CC BY 4.0).

    Added in the reconstruction (not used in the 2025 paper) because the paper's own sources
    contain very few rear views; see docs/DATASET_CARD.md.
    """
    from roboflow import Roboflow

    dest = RAW / "dashcam"
    if dest.exists() and any(dest.rglob("*.jpg")):
        print("dashcam already present")
        return
    rf = Roboflow(api_key=read_roboflow_key())
    rf.workspace("dlcv-ubmpl").project("night-vehicle-0loxh").version(3).download("yolov8", location=str(dest))


def get_exdark() -> None:
    import gdown

    dest = RAW / "exdark"
    if dest.exists() and any(dest.rglob("*.*g")):
        print("ExDark already present")
        return
    dest.mkdir(parents=True, exist_ok=True)
    zpath = RAW / "ExDark.zip"
    if not zpath.exists():
        gdown.download(id=EXDARK_GDRIVE_ID, output=str(zpath), quiet=False)
    with zipfile.ZipFile(zpath) as z:
        # only the vehicle classes are needed
        wanted = [n for n in z.namelist() if any(f"/{c}/" in n for c in ("Car", "Bus", "Motorbike", "Bicycle"))]
        for n in wanted:
            z.extract(n, dest)
    print(f"ExDark: extracted {len(wanted)} files")


def get_iruvd() -> None:
    import gdown

    dest = RAW / "iruvd"
    if dest.exists() and any(dest.rglob("*.jpg")):
        print("IRUVD already present")
        return
    dest.mkdir(parents=True, exist_ok=True)
    # The public IRUVD folder holds a single archive, IRUVD.zip.
    zpath = RAW / "IRUVD.zip"
    if not zpath.exists():
        gdown.download(id=IRUVD_ZIP_ID, output=str(zpath), quiet=False)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(dest)
    print("IRUVD extracted")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rvce", action="store_true")
    ap.add_argument("--exdark", action="store_true")
    ap.add_argument("--iruvd", action="store_true")
    ap.add_argument("--dashcam", action="store_true")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    if a.rvce:
        get_rvce()
    if a.exdark:
        get_exdark()
    if a.iruvd:
        get_iruvd()
    if a.dashcam:
        get_dashcam()
    shutil.disk_usage(RAW)
