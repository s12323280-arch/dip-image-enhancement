"""Experiment 2 - mean vs median vs Gaussian filtering at kernel sizes 3..11
for two noise types (Gaussian sigma=20, salt & pepper 5%).

Data   : development clean references (11).
Filters: from-scratch implementations (reflect border for linear filters,
         replicate for median - same as OpenCV defaults).
         Gaussian sigma follows OpenCV's rule sigma = 0.3((k-1)/2 - 1) + 0.8.
Metrics: PSNR, SSIM (noise removal) and EPI = correlation of Sobel gradient
         magnitudes with the clean image (edge preservation).
"""
import numpy as np

from common import clean, degraded, save_fig, save_table, show, log, plt, splits
from dip import spatial, metrics

FILTERS = {
    "mean": lambda x, k: spatial.mean_filter(x, k),
    "median": lambda x, k: spatial.median_filter(x, k),
    "gaussian": lambda x, k: spatial.gaussian_filter(x, k),
}
KS = [3, 5, 7, 9, 11]
NOISES = {"gauss20": "Gaussian noise (sigma=20)", "sp05": "Salt & pepper (p=5%)"}


def main():
    ids = splits()["dev_clean"]
    rows = []
    for nz in NOISES:
        base = [metrics.full_reference(clean(i), degraded(nz, i)) for i in ids]
        rows.append({"noise": nz, "filter": "none", "k": 0,
                     **{m: float(np.mean([b[m] for b in base])) for m in ("PSNR", "SSIM", "EPI")}})
        for fname, fn in FILTERS.items():
            for k in KS:
                res = []
                for i in ids:
                    res.append(metrics.full_reference(clean(i), fn(degraded(nz, i), k)))
                rows.append({"noise": nz, "filter": fname, "k": k,
                             **{m: float(np.mean([r[m] for r in res])) for m in ("PSNR", "SSIM", "EPI")}})
                print(rows[-1])
    save_table(rows, "tab_exp2_filters.csv")

    # ---------- curves
    fig, ax = plt.subplots(2, 3, figsize=(11, 5.2))
    for r, nz in enumerate(NOISES):
        none = [x for x in rows if x["noise"] == nz and x["filter"] == "none"][0]
        for c, m in enumerate(["PSNR", "SSIM", "EPI"]):
            for fname in FILTERS:
                v = [x[m] for x in rows if x["noise"] == nz and x["filter"] == fname]
                ax[r, c].plot(KS, v, "o-", label=fname)
            ax[r, c].axhline(none[m], color="k", ls=":", label="noisy input")
            ax[r, c].set_title(f"{NOISES[nz]} - {m}")
            ax[r, c].set_xlabel("kernel size k")
            ax[r, c].set_xticks(KS)
            ax[r, c].grid(alpha=0.3)
        ax[r, 0].legend(fontsize=6)
    fig.tight_layout()
    save_fig(fig, "fig_exp2_curves.png")

    # ---------- visual crops (camera, around the tripod / face)
    ref = clean("camera")
    crop = (slice(60, 260), slice(150, 350))
    fig, ax = plt.subplots(2, 5, figsize=(11, 4.6))
    for r, nz in enumerate(NOISES):
        d = degraded(nz, "camera")
        show(ax[r, 0], d[crop], f"{nz} input\nPSNR {metrics.psnr(ref, d):.1f}")
        show(ax[r, 1], ref[crop], "clean")
        for j, (fname, k) in enumerate([("mean", 5), ("median", 5), ("gaussian", 5)]):
            g = FILTERS[fname](d, k)
            show(ax[r, 2 + j], g[crop],
                 f"{fname} {k}x{k}\nPSNR {metrics.psnr(ref, g):.1f}  EPI {metrics.edge_preservation(ref, g):.3f}")
    save_fig(fig, "fig_exp2_visual.png")

    best = []
    for nz in NOISES:
        for m in ("PSNR", "SSIM", "EPI"):
            b = max([x for x in rows if x["noise"] == nz and x["filter"] != "none"], key=lambda x: x[m])
            best.append(f"{nz}: best {m} = {b['filter']} k={b['k']} ({b[m]:.4f})")
    log("exp2_noise_filters.py", {"images": ids, "kernel_sizes": KS, "noises": list(NOISES)},
        [f"{x['noise']:7s} {x['filter']:8s} k={x['k']:2d}  PSNR {x['PSNR']:.2f}  SSIM {x['SSIM']:.4f}  "
         f"EPI {x['EPI']:.4f}" for x in rows] + best)
    print("\n".join(best))


if __name__ == "__main__":
    main()
