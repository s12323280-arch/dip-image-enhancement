"""Experiment 1 - intensity transformations vs histogram equalisation under
low contrast and uneven illumination; when does enhancement make things worse?

Data   : development clean references (11), degradations 'lowcon' and 'illum'.
Methods: gamma 0.6 / 0.8 / 1.5, auto-gamma, min-max stretch, 1-99% stretch,
         global HE (from scratch), homomorphic filter (frequency domain).
Metrics: PSNR / SSIM vs the clean reference (mean over images), plus
         fraction of images where the method makes SSIM WORSE than the input.
Worsening study: (a) HE on a noisy low-contrast image (noise amplification
measured as the std in a flat 40x40 patch), (b) HE on clean, already
well-exposed images, (c) global methods on spatially varying illumination.
"""
import numpy as np

from common import clean, degraded, save_fig, save_table, show, log, plt, splits
from dip import intensity, histogram, frequency, metrics, degrade

METHODS = {
    "input (no processing)": lambda x: x,
    "gamma 0.6": lambda x: intensity.gamma(x, 0.6),
    "gamma 0.8": lambda x: intensity.gamma(x, 0.8),
    "gamma 1.5": lambda x: intensity.gamma(x, 1.5),
    "auto-gamma": lambda x: intensity.gamma(x, intensity.auto_gamma(x, 0.5)),
    "stretch min-max": lambda x: intensity.contrast_stretch(x, 0, 100),
    "stretch 1-99%": lambda x: intensity.contrast_stretch(x, 1, 99),
    "HE (scratch)": lambda x: histogram.equalize(x),
    "homomorphic D0=10": lambda x: frequency.homomorphic(x, 10, 0.6, 1.4),
}


def main():
    ids = splits()["dev_clean"]
    rows, per = [], {}
    for kind in ["lowcon", "illum"]:
        for name, fn in METHODS.items():
            ps, ss, worse = [], [], 0
            for i in ids:
                ref, d = clean(i), degraded(kind, i)
                g = fn(d)
                p, s = metrics.psnr(ref, g), metrics.ssim(ref, g)
                s_in = metrics.ssim(ref, d)
                worse += s < s_in - 1e-4
                ps.append(p); ss.append(s)
                per[(kind, name, i)] = (p, s)
            rows.append({"degradation": kind, "method": name, "PSNR_mean": float(np.mean(ps)),
                         "PSNR_std": float(np.std(ps)), "SSIM_mean": float(np.mean(ss)),
                         "SSIM_std": float(np.std(ss)), "n_worse_SSIM": int(worse), "n": len(ids)})
    save_table(rows, "tab_exp1_intensity.csv")

    # ---------- figure: camera under both degradations
    ref = clean("camera")
    sel = ["input (no processing)", "auto-gamma", "stretch 1-99%", "HE (scratch)", "homomorphic D0=10"]
    fig, ax = plt.subplots(4, 5, figsize=(11, 8.2), gridspec_kw={"height_ratios": [2, 0.8, 2, 0.8]})
    for r, kind in enumerate(["lowcon", "illum"]):
        d = degraded(kind, "camera")
        for j, m in enumerate(sel):
            g = METHODS[m](d)
            show(ax[2 * r, j], g, f"{kind}: {m}\nPSNR {metrics.psnr(ref, g):.1f} dB, SSIM {metrics.ssim(ref, g):.3f}")
            ax[2 * r + 1, j].bar(np.arange(256), histogram.histogram(g), width=1, color="k")
            ax[2 * r + 1, j].set_yticks([]); ax[2 * r + 1, j].set_xlim(0, 255)
    save_fig(fig, "fig_exp1_methods.png")

    # ---------- transformation curves
    fig, ax = plt.subplots(1, 2, figsize=(8, 3))
    r = np.arange(256)
    for g in (0.4, 0.6, 1.0, 1.5, 2.5):
        ax[0].plot(r, intensity.gamma_lut(g), label=f"gamma={g}")
    ax[0].plot(r, np.interp(r, [0, 80, 160, 255], [0, 0, 255, 255]), "k--", label="stretch [80,160]")
    ax[0].legend(fontsize=6); ax[0].set_xlabel("input r"); ax[0].set_ylabel("output s")
    ax[0].set_title("Point transformations s = T(r)")
    d = degraded("lowcon", "camera")
    T, _ = histogram.equalization_mapping(d)
    ax[1].plot(r, T, "r", label="HE mapping T(r), lowcon camera")
    ax[1].bar(r, histogram.histogram(d) / histogram.histogram(d).max() * 255, width=1, color="0.7",
              label="input histogram (scaled)")
    ax[1].legend(fontsize=6); ax[1].set_xlabel("input r"); ax[1].set_title("HE = scaled CDF")
    save_fig(fig, "fig_exp1_curves.png")

    # ---------- when enhancement worsens the image
    worse_rows = []
    # (a) noise amplification: lowcon + mild Gaussian noise, then HE
    lc = degraded("lowcon", "camera")
    noisy = degrade.gaussian_noise(lc, 5, seed=7)
    patch = (slice(40, 80), slice(40, 80))  # flat sky region
    for t, im in [("clean", ref), ("lowcon+noise s=5", noisy), ("HE(lowcon+noise)", histogram.equalize(noisy)),
                  ("stretch1-99(lowcon+noise)", intensity.contrast_stretch(noisy, 1, 99))]:
        worse_rows.append({"case": "a) noise amplification (camera sky patch)", "image": t,
                           "patch_std": float(im[patch].std()), "PSNR": metrics.psnr(ref, im),
                           "SSIM": metrics.ssim(ref, im)})
    # (b) HE applied to already good, clean images
    for i in ids:
        f = clean(i)
        h = histogram.equalize(f)
        worse_rows.append({"case": "b) HE on clean image", "image": i, "patch_std": float("nan"),
                           "PSNR": metrics.psnr(f, h), "SSIM": metrics.ssim(f, h)})
    save_table(worse_rows, "tab_exp1_worsening.csv")

    fig, ax = plt.subplots(1, 4, figsize=(11, 2.9))
    show(ax[0], noisy, f"lowcon + noise s=5\nsky std {noisy[patch].std():.1f}")
    he = histogram.equalize(noisy)
    show(ax[1], he, f"HE: sky std {he[patch].std():.1f}\n(noise amplified)")
    f = clean("moon"); h = histogram.equalize(f)
    show(ax[2], f, "moon (clean)")
    show(ax[3], h, f"HE(moon): SSIM {metrics.ssim(f, h):.3f}\nartificial texture, banding")
    save_fig(fig, "fig_exp1_worse.png")

    best = {k: max([r for r in rows if r["degradation"] == k], key=lambda r: r["SSIM_mean"]) for k in
            ["lowcon", "illum"]}
    log("exp1_intensity_vs_he.py", {"images": ids, "methods": list(METHODS)},
        [f"{r['degradation']:7s} {r['method']:22s} PSNR {r['PSNR_mean']:.2f}  SSIM {r['SSIM_mean']:.4f}  "
         f"worse-than-input {r['n_worse_SSIM']}/{r['n']}" for r in rows] +
        [f"best by SSIM: {k}: {v['method']}" for k, v in best.items()] +
        [f"worsening: {w['case']} {w['image']} std={w['patch_std']:.2f} PSNR={w['PSNR']:.2f} SSIM={w['SSIM']:.3f}"
         for w in worse_rows])
    for r in rows:
        print(r)
    for w in worse_rows:
        print(w)


if __name__ == "__main__":
    main()
