"""Step 0 - collect the raw source images into data/raw/ (run once).

Clean references : scikit-image sample data (bundled with the package).
Real degraded    : real low-light photographs from the public LIME and DICM
                   benchmark sets, as redistributed in the Zero-DCE repository
                   (https://github.com/Li-Chongyi/Zero-DCE, data/test_data).
The raw files are committed to the repository, so this script is only needed
to re-create data/raw from scratch.

Usage: python scripts/fetch_sources.py [--zerodce PATH_TO_CLONE]
"""
import argparse
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
import skimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")

CLEAN = ["camera.png", "astronaut.png", "coffee.png", "chelsea.png", "rocket.jpg", "coins.png",
         "moon.png", "brick.png", "grass.png", "gravel.png", "motorcycle_left.png", "retina.jpg",
         "hubble_deep_field.jpg", "ihc.png", "cell.png", "page.png", "text.png"]
REAL = ["LIME/1.bmp", "LIME/2.bmp", "LIME/3.bmp", "LIME/6.bmp", "LIME/8.bmp", "LIME/9.bmp",
        "LIME/10.bmp", "DICM/01.jpg", "DICM/08.jpg", "DICM/14.jpg", "DICM/18.jpg", "DICM/19.jpg",
        "DICM/22.jpg", "DICM/25.jpg", "DICM/26.jpg", "DICM/27.jpg"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zerodce", default="/tmp/zdce")
    a = ap.parse_args()
    os.makedirs(os.path.join(RAW, "clean"), exist_ok=True)
    os.makedirs(os.path.join(RAW, "real"), exist_ok=True)
    skd = os.path.join(os.path.dirname(skimage.__file__), "data")
    for f in CLEAN:
        shutil.copy(os.path.join(skd, f), os.path.join(RAW, "clean", f))
    if not os.path.isdir(a.zerodce):
        subprocess.check_call(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                               "https://github.com/Li-Chongyi/Zero-DCE", a.zerodce])
        subprocess.check_call(["git", "-C", a.zerodce, "sparse-checkout", "set",
                               "Zero-DCE_code/data/test_data"])
    src = os.path.join(a.zerodce, "Zero-DCE_code", "data", "test_data")
    for f in REAL:
        ds, name = f.split("/")
        im = cv2.imread(os.path.join(src, ds, name))
        if im is None:
            sys.exit("missing " + f)
        # store losslessly as PNG; very large originals (LIME/5 is 2000px) are not used
        cv2.imwrite(os.path.join(RAW, "real", f"{ds}_{os.path.splitext(name)[0]}.png"), im)
    print("clean:", len(CLEAN), "real:", len(REAL))


if __name__ == "__main__":
    main()
