"""Experiment 5 - evaluate the FROZEN pipeline on the held-out test images.

* 6 test references: MSE / PSNR / SSIM / EPI of degraded input and of the
  output for the target degradation (lowlight) and, to expose failure modes,
  for every other controlled degradation.
* 4 test REAL photos (no reference): outputs + intermediates saved; only
  descriptive no-reference statistics are computed (mean, RMS contrast,
  entropy, estimated noise sigma) - NOT quality scores. Quality is judged with
  the documented visual criteria in docs/VISUAL_CRITERIA.md.
* Runtime per image.
The configuration is read from config/final_pipeline.json and never modified here.
"""
import json
import os
import time

import numpy as np

from common import ROOT, OUTP, clean, degraded, real, save_fig, save_table, show, log, plt, splits
from dip import pipeline, metrics, io_utils


def main():
    cfg = pipeline.load_config(os.path.join(ROOT, "config", "final_pipeline.json"))
    steps = cfg["steps"]
    S = splits()
    rows = []
    for kind in ["lowlight", "illum", "gauss20", "sp05", "lowcon", "blur2"]:
        for i in S["test_clean"]:
            ref, d = clean(i), degraded(kind, i)
            t0 = time.perf_counter()
            out, inter, lg = pipeline.run_gray(d, steps)
            dt = time.perf_counter() - t0
            a, b = metrics.full_reference(ref, d), metrics.full_reference(ref, out)
            rows.append({"degradation": kind, "image": i, "MSE_in": a["MSE"], "MSE_out": b["MSE"],
                         "PSNR_in": a["PSNR"], "PSNR_out": b["PSNR"], "SSIM_in": a["SSIM"], "SSIM_out": b["SSIM"],
                         "EPI_in": a["EPI"], "EPI_out": b["EPI"], "runtime_ms": dt * 1e3,
                         "decisions": json.dumps([x["info"] for x in lg])})
            if kind == "lowlight":
                for n, im in inter:
                    io_utils.write(os.path.join(OUTP, "test_clean", i, n + ".png"), im)
                io_utils.write(os.path.join(OUTP, "test_clean", i, "reference.png"), ref)
    save_table(rows, "tab_exp5_test_clean.csv")
    summ = []
    for kind in dict.fromkeys(r["degradation"] for r in rows):
        rr = [r for r in rows if r["degradation"] == kind]
        summ.append({"degradation": kind, "n": len(rr),
                     **{f"{m}_{s}": float(np.mean([r[f"{m}_{s}"] for r in rr]))
                        for m in ("MSE", "PSNR", "SSIM") for s in ("in", "out")},
                     "n_SSIM_improved": int(sum(r["SSIM_out"] > r["SSIM_in"] for r in rr)),
                     "runtime_ms": float(np.mean([r["runtime_ms"] for r in rr]))})
    save_table(summ, "tab_exp5_summary.csv")

    # ---------- real test images
    rrows = []
    for i in S["test_real"]:
        im = real(i)
        t0 = time.perf_counter()
        out, inter, lg = pipeline.run(im, steps)
        dt = time.perf_counter() - t0
        for n, x in inter:
            io_utils.write(os.path.join(OUTP, "test_real", i, n + ".png"), x)
        a = metrics.no_reference(io_utils.split_luma(im)[0])
        b = metrics.no_reference(io_utils.split_luma(out)[0])
        rrows.append({"image": i, "size": f"{im.shape[1]}x{im.shape[0]}", "runtime_ms": dt * 1e3,
                      **{f"{k}_in": v for k, v in a.items()}, **{f"{k}_out": v for k, v in b.items()},
                      "decisions": json.dumps([x["info"] for x in lg])})
    save_table(rrows, "tab_exp5_test_real.csv", 3)

    # ---------- figures
    fig, ax = plt.subplots(3, 6, figsize=(13, 6.6))
    for j, i in enumerate(S["test_clean"]):
        ref, d = clean(i), degraded("lowlight", i)
        out, _, _ = pipeline.run_gray(d, steps)
        show(ax[0, j], ref, f"{i} reference")
        show(ax[1, j], d, f"lowlight: {metrics.psnr(ref, d):.1f} dB / {metrics.ssim(ref, d):.3f}")
        show(ax[2, j], out, f"output: {metrics.psnr(ref, out):.1f} dB / {metrics.ssim(ref, out):.3f}")
    save_fig(fig, "fig_exp5_test_clean.png")

    fig, ax = plt.subplots(2, 4, figsize=(12, 5.2))
    for j, i in enumerate(S["test_real"]):
        im = real(i)
        out, _, _ = pipeline.run(im, steps)
        show(ax[0, j], im, f"{i} input (real)")
        show(ax[1, j], out, "frozen pipeline output")
    save_fig(fig, "fig_exp5_test_real.png")

    # failure cases: dark-by-design content (hubble), blur not addressed, colour desaturation, lifted background (real)
    fig, ax = plt.subplots(2, 4, figsize=(12, 5.4))
    worst = sorted([r for r in rows if r["degradation"] in ("blur2", "lowcon", "illum")],
                   key=lambda r: r["SSIM_out"] - r["SSIM_in"])[:2]
    for j, r in enumerate(worst):
        ref, d = clean(r["image"]), degraded(r["degradation"], r["image"])
        out, _, _ = pipeline.run_gray(d, steps)
        show(ax[0, 2 * j], d, f"{r['image']} {r['degradation']} input\nSSIM {r['SSIM_in']:.3f}")
        show(ax[0, 2 * j + 1], out, f"output SSIM {r['SSIM_out']:.3f}\n(worse than input)")
    crops = [("LIME_10", (slice(0, 150), slice(0, 200))), ("LIME_9", None)]
    k = 0
    for i, cr in crops:
        im = real(i)
        out, _, _ = pipeline.run(im, steps)
        if cr is not None:
            show(ax[1, k], im[cr] * 3, f"{i} sky crop (input x3 for display)")
            show(ax[1, k + 1], out[cr], "output: sky/brick colours desaturated\n(only Y is boosted), fine texture softened")
        else:
            show(ax[1, k], im, f"{i} input")
            show(ax[1, k + 1], out, "output: dark background lifted to flat grey\n(RMS contrast 57.8 -> 51.4, night mood lost)")
        k += 2
    save_fig(fig, "fig_exp5_failures.png")

    # ---------- POST-HOC (found on test set, NOT used for any reported score):
    # shadow speckles caused by the infinite slope of gamma<1 at r=0
    import copy
    toe_steps = copy.deepcopy(steps)
    toe_steps[0]["toe"] = 8
    im = real("LIME_10")
    a, _, _ = pipeline.run(im, steps)
    b, _, _ = pipeline.run(im, toe_steps)
    cr = (slice(120, 220), slice(380, 512))
    fig, ax = plt.subplots(1, 3, figsize=(10, 2.6))
    g = 0.303
    r = np.arange(32)
    from dip import intensity
    ax[0].step(r, intensity.gamma_lut(g)[:32], where="mid", label="gamma 0.303")
    ax[0].step(r, intensity.gamma_toe_lut(g, 8)[:32], where="mid", label="gamma + linear toe (r0=8)")
    ax[0].set_xlabel("input level r (0..31)"); ax[0].set_ylabel("output s"); ax[0].legend(fontsize=6)
    ax[0].set_title("levels 0,1,2 -> 0,47,59: quantisation steps amplified")
    show(ax[1], a[cr], "frozen pipeline (crop)\nblack speckles at Y=0 pixels")
    show(ax[2], b[cr], "post-hoc: with linear toe")
    save_fig(fig, "fig_exp5_posthoc_toe.png")
    zero_frac = {i: float((np.round(io_utils.split_luma(real(i))[0]) <= 2).mean())
                 for i in S["dev_real"] + S["test_real"]}
    save_table([{"image": k, "frac_Y_le_2": v} for k, v in zero_frac.items()], "tab_exp5_dark_levels.csv")

    log("exp5_final_evaluation.py", {"config": cfg["steps"], "test_clean": S["test_clean"], "test_real": S["test_real"]},
        [f"{s['degradation']:8s} PSNR {s['PSNR_in']:.2f}->{s['PSNR_out']:.2f}  SSIM {s['SSIM_in']:.4f}->"
         f"{s['SSIM_out']:.4f}  improved {s['n_SSIM_improved']}/{s['n']}  {s['runtime_ms']:.1f} ms" for s in summ] +
        [f"real {r['image']}: mean {r['mean_in']:.1f}->{r['mean_out']:.1f}, noise {r['noise_sigma_in']:.2f}->"
         f"{r['noise_sigma_out']:.2f}, {r['runtime_ms']:.0f} ms" for r in rrows] +
        [f"worst cases: {[(w['image'], w['degradation']) for w in worst]}"])
    for s in summ:
        print(s)
    for r in rrows:
        print({k: v for k, v in r.items() if k != "decisions"})
    for r in rows:
        if r["degradation"] == "lowlight":
            print(r["image"], round(r["PSNR_in"], 2), round(r["PSNR_out"], 2), round(r["SSIM_in"], 3),
                  round(r["SSIM_out"], 3), r["decisions"])


if __name__ == "__main__":
    main()
