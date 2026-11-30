"""Shared helpers for analysis/experiment scripts: paths, loading, tables, log."""
import csv
import datetime
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dip import io_utils  # noqa: E402

DATA = os.path.join(ROOT, "data")
FIG = os.path.join(ROOT, "results", "figures")
TAB = os.path.join(ROOT, "results", "tables")
OUTP = os.path.join(ROOT, "results", "outputs")
LOG = os.path.join(ROOT, "docs", "EXPERIMENT_LOG.md")
for d in (FIG, TAB, OUTP):
    os.makedirs(d, exist_ok=True)

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "figure.dpi": 110,
                     "savefig.dpi": 160, "savefig.bbox": "tight"})


def splits():
    with open(os.path.join(DATA, "splits.json")) as f:
        return json.load(f)


def clean(i):
    return io_utils.read(os.path.join(DATA, "processed", "clean", i + ".png"), gray=True)


def degraded(kind, i):
    return io_utils.read(os.path.join(DATA, "degraded", kind, i + ".png"), gray=True)


def real(i, gray=False):
    return io_utils.read(os.path.join(DATA, "processed", "real", i + ".png"), gray=gray)


def save_fig(fig, name):
    fig.savefig(os.path.join(FIG, name))
    plt.close(fig)


def save_table(rows, name, floatfmt=4):
    """rows: list of dicts. Writes CSV (full precision) and returns the path."""
    path = os.path.join(TAB, name)
    keys = list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, floatfmt) if isinstance(v, float) else v) for k, v in r.items()})
    return path


def show(ax, img, title=None, cmap="gray"):
    if img.ndim == 3:
        ax.imshow(io_utils.to_uint8(img))
    else:
        ax.imshow(img, cmap=cmap, vmin=0, vmax=255)
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title)


def log(script, params, summary):
    """Append an entry to the experiment log (docs/EXPERIMENT_LOG.md)."""
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    new = not os.path.exists(LOG)
    with open(LOG, "a") as f:
        if new:
            f.write("# Experiment log\n\nAppended automatically by every analysis/experiment script "
                    "(timestamp, script, parameters, key results).\n")
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        f.write(f"\n## {ts} - {script}\n\n**Parameters:** `{json.dumps(params)}`\n\n**Results:**\n\n")
        for line in summary:
            f.write(f"- {line}\n")
