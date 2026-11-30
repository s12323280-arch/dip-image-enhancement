"""Experiment 4 - processing order and final pipeline selection (DEV images only).

Part A: compare five orders of Denoise (D), Illumination correction (I,
        homomorphic) and Enhancement (E, auto-gamma) on the composite
        'lowlight' degradation of the 11 development references.
Part B: for the best order, a small grid over the parameters of each stage.
        Selection criterion: highest mean SSIM (ties -> higher PSNR).
Part C: qualitative check of the chosen pipeline on the 12 development REAL
        low-light photos (montage for visual inspection).
The winning configuration is frozen to config/final_pipeline.json and is not
changed after this point (Experiment 5 uses it on held-out images).
"""
import copy
import itertools
import json
import os
import time

import numpy as np

from common import ROOT, clean, degraded, real, save_fig, save_table, show, log, plt, splits
from dip import pipeline, metrics

CFG = os.path.join(ROOT, "config", "final_pipeline.json")


def evaluate(steps, ids, kind="lowlight"):
    res, t = [], 0.0
    for i in ids:
        d = degraded(kind, i)
        t0 = time.perf_counter()
        out, _, _ = pipeline.run_gray(d, steps)
        t += time.perf_counter() - t0
        res.append(metrics.full_reference(clean(i), out))
    return {m: float(np.mean([r[m] for r in res])) for m in ("PSNR", "SSIM", "EPI")} | {
        "ms_per_image": t / len(ids) * 1e3}


def main():
    ids = splits()["dev_clean"]
    base = [metrics.full_reference(clean(i), degraded("lowlight", i)) for i in ids]
    rows = [{"order": "input (degraded)", **{m: float(np.mean([b[m] for b in base])) for m in ("PSNR", "SSIM", "EPI")},
             "ms_per_image": 0.0}]
    for name, steps in pipeline.ORDERS.items():
        rows.append({"order": name, **evaluate(steps, ids)})
        print(rows[-1])
    save_table(rows, "tab_exp4_orders.csv")
    best_order = max(rows[1:], key=lambda r: (round(r["SSIM"], 4), r["PSNR"]))["order"]

    # ---------- Part B: parameter grid on the best order
    den_opts = {"auto": {"method": "auto"}, "gauss5": {"method": "gaussian", "k": 5},
                "median3": {"method": "median", "k": 3}, "none": {"method": "none"}}
    ill_opts = {"none": {"method": "none"}, "homo5": {"method": "homomorphic", "d0": 5},
                "homo10": {"method": "homomorphic", "d0": 10}, "homo20": {"method": "homomorphic", "d0": 20}}
    enh_opts = {"agamma.45": {"method": "gamma_auto", "target": 0.45},
                "agamma.50": {"method": "gamma_auto", "target": 0.50},
                "agamma+stretch": {"method": "gamma_stretch", "target": 0.45},
                "HE": {"method": "he"}}
    template = pipeline.ORDERS[best_order]
    grid = []
    for (dn, dv), (iname, iv), (en, ev) in itertools.product(den_opts.items(), ill_opts.items(), enh_opts.items()):
        steps = []
        for st in template:
            if st["op"] == "denoise":
                steps.append({"op": "denoise", **dv})
            elif st["op"] == "enhance":
                steps.append({"op": "enhance", **ev})
        if "illum" in [s["op"] for s in template]:
            pos = [s["op"] for s in template].index("illum")
            steps.insert(pos, {"op": "illum", **iv})
        elif iname != "none":
            # order has no illumination stage: also test inserting a (milder) homomorphic
            # stage at every position, so the illumination option is not excluded by construction
            for pos in range(len(steps) + 1):
                s2 = copy.deepcopy(steps)
                s2.insert(pos, {"op": "illum", **iv, "gamma_l": 0.8, "gamma_h": 1.2})
                r = evaluate(s2, ids)
                grid.append({"denoise": dn, "illum": f"{iname}(mild)@pos{pos}", "enhance": en, **r,
                             "steps": json.dumps(s2)})
            continue
        r = evaluate(steps, ids)
        grid.append({"denoise": dn, "illum": iname, "enhance": en, **r, "steps": json.dumps(steps)})
        print(dn, iname, en, round(r["PSNR"], 2), round(r["SSIM"], 4))
    grid.sort(key=lambda r: (-round(r["SSIM"], 4), -r["PSNR"]))
    save_table([{k: v for k, v in g.items() if k != "steps"} for g in grid], "tab_exp4_grid.csv")
    best = grid[0]
    final_steps = json.loads(best["steps"])

    # ---------- robustness check: same config on single degradations (dev) - informs failure analysis
    rob = []
    for kind in ["lowlight", "illum", "gauss20", "sp05", "lowcon", "blur2"]:
        b = [metrics.full_reference(clean(i), degraded(kind, i)) for i in ids]
        r = evaluate(final_steps, ids, kind)
        rob.append({"degradation": kind, "PSNR_in": float(np.mean([x["PSNR"] for x in b])), "PSNR_out": r["PSNR"],
                    "SSIM_in": float(np.mean([x["SSIM"] for x in b])), "SSIM_out": r["SSIM"]})
    save_table(rob, "tab_exp4_dev_robustness.csv")

    os.makedirs(os.path.dirname(CFG), exist_ok=True)
    with open(CFG, "w") as f:
        json.dump({"name": "final_lowlight_pipeline", "frozen_on": "development set only (Experiment 4)",
                   "order": best_order, "selection": "max mean SSIM on dev 'lowlight', tie -> PSNR",
                   "dev_scores": {k: best[k] for k in ("PSNR", "SSIM", "EPI")}, "steps": final_steps}, f, indent=2)

    # ---------- figure: orders on one dev image
    i = "chelsea"
    ref, d = clean(i), degraded("lowlight", i)
    fig, ax = plt.subplots(1, 7, figsize=(13, 2.4))
    show(ax[0], ref, "clean")
    show(ax[1], d, f"lowlight input\nSSIM {metrics.ssim(ref, d):.3f}")
    for j, (name, steps) in enumerate(pipeline.ORDERS.items()):
        o, _, _ = pipeline.run_gray(d, steps)
        show(ax[j + 2], o, f"{name}\nPSNR {metrics.psnr(ref, o):.1f}  SSIM {metrics.ssim(ref, o):.3f}")
    save_fig(fig, "fig_exp4_orders.png")

    # ---------- Part C: dev real images with final pipeline (colour, luminance processing)
    rs = splits()["dev_real"]
    fig, ax = plt.subplots(4, 6, figsize=(13, 7.2))
    for j, r in enumerate(rs):
        im = real(r)
        out, _, _ = pipeline.run(im, final_steps)
        show(ax[(j // 6) * 2, j % 6], im, r)
        show(ax[(j // 6) * 2 + 1, j % 6], out, "final pipeline")
    save_fig(fig, "fig_exp4_dev_real.png")

    log("exp4_processing_order.py", {"images": ids, "degradation": "lowlight", "orders": list(pipeline.ORDERS)},
        [f"{r['order']:16s} PSNR {r['PSNR']:.2f} SSIM {r['SSIM']:.4f} EPI {r['EPI']:.4f} {r['ms_per_image']:.0f} ms"
         for r in rows] + [f"best order: {best_order}"] +
        [f"grid top-5: {g['denoise']}/{g['illum']}/{g['enhance']} PSNR {g['PSNR']:.2f} SSIM {g['SSIM']:.4f}"
         for g in grid[:5]] + [f"FROZEN: {json.dumps(final_steps)}"] +
        [f"dev robustness {x}" for x in rob])
    print("best order", best_order)
    print("FINAL", final_steps, best)
    for x in rob:
        print(x)


if __name__ == "__main__":
    main()
