"""Command-line pipeline: process one or more (unseen) images, expose every
parameter, save intermediate + final outputs, a JSON log and a before/after sheet.

Examples
  python app/cli.py photo.jpg                                  # frozen final pipeline
  python app/cli.py a.jpg b.png --out runs/test1
  python app/cli.py photo.jpg --order E,D --target 0.5 --denoise median --k 5
  python app/cli.py photo.jpg --order D,I,E --illum homomorphic --d0 15 --enhance he
  python app/cli.py noisy.png --ref clean.png                  # also report MSE/PSNR/SSIM
  python app/cli.py photo.jpg --toe 8                          # post-hoc shadow fix
"""
import argparse
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dip import pipeline, metrics, io_utils, histogram  # noqa: E402

FINAL = os.path.join(ROOT, "config", "final_pipeline.json")


def build_steps(a):
    """Frozen config unless --order (or any stage option) is given."""
    custom = a.order or any(v is not None for v in (a.enhance, a.denoise, a.illum, a.k, a.target,
                                                     a.gamma, a.d0, a.sharpen))
    if not custom:
        steps = pipeline.load_config(a.config)["steps"]
        if a.toe:
            for s in steps:
                if s["op"] == "enhance":
                    s["toe"] = a.toe
        return steps
    order = (a.order or "E,D").upper().split(",")
    steps = []
    for o in order:
        if o == "E":
            e = {"op": "enhance", "method": a.enhance or ("gamma" if a.gamma else "gamma_auto"),
                 "target": a.target or 0.45, "toe": a.toe}
            if a.gamma:
                e["gamma"] = a.gamma
            steps.append(e)
        elif o == "D":
            steps.append({"op": "denoise", "method": a.denoise or "auto", "k": a.k or 3})
        elif o == "I":
            steps.append({"op": "illum", "method": a.illum or "homomorphic", "d0": a.d0 or 10,
                          "gamma_l": a.gamma_l, "gamma_h": a.gamma_h})
        elif o == "S":
            steps.append({"op": "sharpen", "amount": a.sharpen or 0.5})
        else:
            raise SystemExit(f"unknown stage '{o}' (use E, D, I, S)")
    return steps


def save_sheet(path, inp, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(9, 6), gridspec_kw={"height_ratios": [3, 1]})
    for j, (t, im) in enumerate([("input", inp), ("output", out)]):
        ax[0, j].imshow(io_utils.to_uint8(im), cmap=None if im.ndim == 3 else "gray", vmin=0, vmax=255)
        ax[0, j].set_title(t); ax[0, j].axis("off")
        y = io_utils.split_luma(im)[0]
        ax[1, j].bar(np.arange(256), histogram.histogram(y), width=1, color="k")
        ax[1, j].set_xlim(0, 255); ax[1, j].set_yticks([])
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def process(path, steps, out_root, ref_path=None):
    name = os.path.splitext(os.path.basename(path))[0]
    out_dir = os.path.join(out_root, name)
    if os.path.isdir(out_dir):  # remove results of a previous run (stale intermediates)
        for f in os.listdir(out_dir):
            if f.endswith((".png", ".json")):
                os.remove(os.path.join(out_dir, f))
    img = io_utils.read(path)
    t0 = time.perf_counter()
    out, inter, log = pipeline.run(img, steps)
    dt = time.perf_counter() - t0
    for n, im in inter:
        io_utils.write(os.path.join(out_dir, n + ".png"), im)
    io_utils.write(os.path.join(out_dir, "final.png"), out)
    save_sheet(os.path.join(out_dir, "before_after.png"), img, out)
    rec = {"input": os.path.abspath(path), "steps": steps, "log": log, "runtime_s": round(dt, 4),
           "no_reference_in": metrics.no_reference(io_utils.split_luma(img)[0]),
           "no_reference_out": metrics.no_reference(io_utils.split_luma(out)[0])}
    if ref_path:
        ref = io_utils.to_gray(io_utils.read(ref_path))
        rec["full_reference_in"] = metrics.full_reference(ref, io_utils.to_gray(img))
        rec["full_reference_out"] = metrics.full_reference(ref, io_utils.to_gray(out))
    with open(os.path.join(out_dir, "log.json"), "w") as f:
        json.dump(rec, f, indent=2)
    return out_dir, rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "outputs", "app_runs"))
    ap.add_argument("--config", default=FINAL, help="pipeline JSON (default: frozen final pipeline)")
    ap.add_argument("--order", help="comma-separated stages: E=enhance D=denoise I=illumination S=sharpen")
    ap.add_argument("--enhance", choices=["gamma_auto", "gamma", "stretch", "gamma_stretch", "he", "none"])
    ap.add_argument("--target", type=float, help="auto-gamma target mean in (0,1)")
    ap.add_argument("--gamma", type=float, help="fixed gamma (implies --enhance gamma)")
    ap.add_argument("--toe", type=int, default=0, help="linear toe below this level (0 = off)")
    ap.add_argument("--denoise", choices=["auto", "median", "gaussian", "mean", "none"])
    ap.add_argument("--k", type=int, help="kernel size (odd)")
    ap.add_argument("--illum", choices=["homomorphic", "none"])
    ap.add_argument("--d0", type=float, help="homomorphic cut-off D0")
    ap.add_argument("--gamma-l", dest="gamma_l", type=float, default=0.6)
    ap.add_argument("--gamma-h", dest="gamma_h", type=float, default=1.4)
    ap.add_argument("--sharpen", type=float, help="unsharp amount (stage S)")
    ap.add_argument("--ref", help="clean reference image -> MSE/PSNR/SSIM/EPI")
    a = ap.parse_args(argv)
    steps = build_steps(a)
    print("steps:", json.dumps(steps))
    for p in a.inputs:
        d, rec = process(p, steps, a.out, a.ref)
        msg = f"{p} -> {d}  ({rec['runtime_s'] * 1e3:.0f} ms)"
        if "full_reference_out" in rec:
            i, o = rec["full_reference_in"], rec["full_reference_out"]
            msg += (f"  PSNR {i['PSNR']:.2f}->{o['PSNR']:.2f} dB  SSIM {i['SSIM']:.4f}->{o['SSIM']:.4f}"
                    f"  MSE {i['MSE']:.1f}->{o['MSE']:.1f}")
        print(msg)


if __name__ == "__main__":
    main()
