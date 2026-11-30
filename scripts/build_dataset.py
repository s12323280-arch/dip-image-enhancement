"""Step 1 - build the processed dataset, fixed split and controlled degradations.

data/processed/clean/<id>.png   grayscale 8-bit clean references (longest side <= 512)
data/processed/real/<id>.png    real low-light photos, colour (longest side <= 512)
data/degraded/<type>/<id>.png   controlled degradations of every clean reference
data/splits.json                fixed dev/test split (seed 42, stratified)
data/provenance.csv             source, licence/origin and split of every image

Deterministic: the same inputs always give byte-identical outputs
(every degradation uses seed = image index).
"""
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dip import io_utils, degrade  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data")
SEED = 42
N_TEST_CLEAN, N_TEST_REAL = 6, 4

CLEAN_INFO = {  # taken from the skimage.data docstrings (licence/origin as stated there)
    "camera": "Cameraman; CC0 by photographer Lav Varshney",
    "astronaut": "Astronaut Eileen Collins; NASA Great Images, no known copyright restrictions",
    "coffee": "Coffee cup; CC0 by photographer Rachel Michetti",
    "chelsea": "Chelsea the cat; CC0 by photographer Stefan van der Walt",
    "rocket": "DSCOVR launch on Falcon 9; SpaceX photo released into the public domain",
    "coins": "Greek coins from Pompeii; Brooklyn Museum collection",
    "moon": "Surface of the moon; low-contrast test image (skimage)",
    "brick": "Brick wall; CC0Textures (Bricks25), CC0",
    "grass": "Grass; DeviantArt (linolafett), CC0",
    "gravel": "Gravel; CC0Textures (Gravel04), CC0",
    "motorcycle_left": "Motorcycle, left view of Middlebury 2014 stereo pair (skimage.data.stereo_motorcycle)",
    "retina": "Fundus photograph of normal left eye; Wikimedia, CC0 (M. Haggstrom)",
    "hubble_deep_field": "Hubble eXtreme Deep Field; NASA, public domain",
    "ihc": "Immunohistochemistry staining; CMMI, no known copyright restrictions",
    "cell": "Cell floating in saline, quantitative phase image (qpformat); skimage",
    "page": "Scanned printed page with uneven background illumination (skimage)",
    "text": "Gray-level text/corner image; Wikipedia, public domain",
}


def main():
    rng = np.random.default_rng(SEED)
    clean_files = sorted(os.listdir(os.path.join(RAW, "clean")))
    real_files = sorted(os.listdir(os.path.join(RAW, "real")))
    clean_ids = [os.path.splitext(f)[0] for f in clean_files]
    real_ids = [os.path.splitext(f)[0] for f in real_files]

    test_clean = sorted(rng.choice(clean_ids, N_TEST_CLEAN, replace=False).tolist())
    test_real = sorted(rng.choice(real_ids, N_TEST_REAL, replace=False).tolist())
    splits = {
        "seed": SEED,
        "dev_clean": [i for i in clean_ids if i not in test_clean],
        "test_clean": test_clean,
        "dev_real": [i for i in real_ids if i not in test_real],
        "test_real": test_real,
    }
    with open(os.path.join(OUT, "splits.json"), "w") as f:
        json.dump(splits, f, indent=2)

    rows = []
    for idx, (f, i) in enumerate(zip(clean_files, clean_ids)):
        img = io_utils.resize_max(io_utils.read(os.path.join(RAW, "clean", f)), 512)
        g = np.round(io_utils.to_gray(img))
        io_utils.write(os.path.join(OUT, "processed", "clean", i + ".png"), g)
        for name, fn in degrade.DEGRADATIONS.items():
            io_utils.write(os.path.join(OUT, "degraded", name, i + ".png"), fn(g, idx))
        rows.append([i, "clean_reference", "scikit-image sample data (skimage.data)", CLEAN_INFO.get(i, ""),
                     f"{g.shape[1]}x{g.shape[0]}", "test" if i in test_clean else "dev"])
    for f, i in zip(real_files, real_ids):
        img = io_utils.resize_max(io_utils.read(os.path.join(RAW, "real", f)), 512)
        io_utils.write(os.path.join(OUT, "processed", "real", i + ".png"), img)
        ds = i.split("_")[0]
        rows.append([i, "real_low_light", f"{ds} benchmark via github.com/Li-Chongyi/Zero-DCE (test_data/{ds})",
                     "Real night/low-light photograph, no clean reference",
                     f"{img.shape[1]}x{img.shape[0]}", "test" if i in test_real else "dev"])
    with open(os.path.join(OUT, "provenance.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "category", "source", "description_licence", "size_WxH", "split"])
        w.writerows(rows)
    print(json.dumps(splits, indent=1))
    print("images:", len(rows), "| degraded variants:", len(clean_ids) * len(degrade.DEGRADATIONS))


if __name__ == "__main__":
    main()
