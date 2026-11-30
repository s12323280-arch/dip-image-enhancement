"""Experiment 3 - spatial vs frequency-domain smoothing; cut-off, ringing,
detail loss, processing time; plus high-pass filtering.

Data   : development clean references with Gaussian noise sigma=20.
Spatial: separable Gaussian (from scratch) sigma in {0.5,1,1.5,2,3,4}, k = 2*ceil(3 sigma)+1.
Freq.  : ideal (ILPF), Butterworth n=2 (BLPF), Gaussian (GLPF) low-pass with
         D0 in {10,20,30,40,60,80,120} (frequency samples, unpadded grid);
         FFT with 2x zero padding.
Theory : a spatial Gaussian of std sigma == GLPF with D0 = N/(2 pi sigma).
"""
import time

import cv2
import numpy as np

from common import clean, degraded, save_fig, save_table, show, log, plt, splits
from dip import spatial, frequency, metrics

SIGMAS = [0.5, 1, 1.5, 2, 3, 4]
D0S = [10, 20, 30, 40, 60, 80, 120]
KINDS = ["ideal", "butterworth", "gaussian"]


def ksize(s):
    return int(2 * np.ceil(3 * s) + 1)


def best_time(fn, n=5):
    t = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        t.append(time.perf_counter() - t0)
    return min(t) * 1e3


def main():
    ids = splits()["dev_clean"]
    data = [(clean(i), degraded("gauss20", i)) for i in ids]
    rows = []
    for s in SIGMAS:
        r = [metrics.full_reference(c, spatial.gaussian_filter(d, ksize(s), s)) for c, d in data]
        rows.append({"domain": "spatial", "filter": "gaussian", "param": f"sigma={s}",
                     "equiv_D0_N512": round(frequency.gaussian_sigma_to_d0(s, 512), 1),
                     **{m: float(np.mean([x[m] for x in r])) for m in ("PSNR", "SSIM", "EPI")}})
        print(rows[-1])
    for kind in KINDS:
        for d0 in D0S:
            r = [metrics.full_reference(c, frequency.lowpass_filter(d, d0, kind)) for c, d in data]
            rows.append({"domain": "frequency", "filter": kind, "param": f"D0={d0}", "equiv_D0_N512": d0,
                         **{m: float(np.mean([x[m] for x in r])) for m in ("PSNR", "SSIM", "EPI")}})
            print(rows[-1])
    save_table(rows, "tab_exp3_quality.csv")

    # ---------- equivalence check: spatial sigma=2 vs GLPF with D0 = N/(2 pi sigma)
    c, d = clean("camera"), degraded("gauss20", "camera")
    sp = spatial.gaussian_filter(d, 25, 2.0, border="zero")
    fq = frequency.lowpass_filter(d, frequency.gaussian_sigma_to_d0(2.0, 512), "gaussian", pad=True)
    inner = (slice(20, -20), slice(20, -20))
    equiv_diff = float(np.abs(sp - fq)[inner].mean())

    # ---------- runtime (camera 512x512), sigma=2 / equivalent D0
    times = []
    for s in [1, 2, 4, 8]:
        k = ksize(s)
        d0 = frequency.gaussian_sigma_to_d0(s, 512)
        times.append({"sigma": s, "kernel": k,
                      "spatial_scratch_2D_ms": best_time(lambda: spatial.correlate2d(d, spatial.gaussian_kernel(k, s)), 2),
                      "spatial_scratch_separable_ms": best_time(lambda: spatial.gaussian_filter(d, k, s)),
                      "spatial_opencv_ms": best_time(lambda: cv2.GaussianBlur(d, (k, k), s)),
                      "freq_fft_padded_ms": best_time(lambda: frequency.lowpass_filter(d, d0, "gaussian", pad=True)),
                      "freq_fft_unpadded_ms": best_time(lambda: frequency.lowpass_filter(d, d0, "gaussian", pad=False))})
        print(times[-1])
    save_table(times, "tab_exp3_runtime.csv", 2)

    # ---------- ringing on a synthetic step (vertical bar) and on camera
    step = np.zeros((256, 256))
    step[:, 96:160] = 200.0
    prof = {}
    fig, ax = plt.subplots(1, 4, figsize=(11, 2.6))
    ax[0].plot(step[128], "k", lw=1, label="input")
    ring_rows = []
    for kind, col in zip(KINDS, ["r", "b", "g"]):
        g = frequency.lowpass_filter(step, 20, kind)
        prof[kind] = g[128]
        ax[0].plot(g[128], col, lw=1, label=f"{kind} D0=20")
        over = (g[128].max() - 200) / 200 * 100
        under = g[128][:80].min()
        ring_rows.append({"filter": kind, "D0": 20, "overshoot_pct": float(over), "undershoot_min": float(under)})
    ax[0].set_xlim(60, 196); ax[0].legend(fontsize=6); ax[0].set_title("Row profile across a step edge")
    for j, kind in enumerate(KINDS):
        g = frequency.lowpass_filter(c, 30, kind)
        show(ax[j + 1], g[60:260, 150:350], f"{kind} LPF D0=30 (clean camera)")
    save_fig(fig, "fig_exp3_ringing.png")
    for d0 in [10, 40, 80]:
        g = frequency.lowpass_filter(step, d0, "ideal")
        ring_rows.append({"filter": "ideal", "D0": d0, "overshoot_pct": float((g[128].max() - 200) / 2),
                          "undershoot_min": float(g[128][:80].min())})
    save_table(ring_rows, "tab_exp3_ringing.csv", 2)

    # ---------- transfer functions + cut-off sweep visual
    fig, ax = plt.subplots(2, 4, figsize=(11, 5))
    Dline = np.arange(0, 128)
    for j, kind in enumerate(KINDS):
        H = frequency.lowpass((256, 256), 30, kind)
        ax[0, j].imshow(H, cmap="gray"); ax[0, j].set_title(f"{kind} LPF H(u,v), D0=30")
        ax[0, j].set_xticks([]); ax[0, j].set_yticks([])
        ax[0, 3].plot(Dline, frequency.lowpass((256, 256), 30, kind)[128, 128:], label=kind)
    ax[0, 3].legend(fontsize=6); ax[0, 3].set_title("radial profile H(D)"); ax[0, 3].set_xlabel("D")
    for j, d0 in enumerate([10, 30, 60, 120]):
        g = frequency.lowpass_filter(d, d0, "gaussian")
        show(ax[1, j], g, f"GLPF D0={d0}: PSNR {metrics.psnr(c, g):.1f}, EPI {metrics.edge_preservation(c, g):.2f}")
    save_fig(fig, "fig_exp3_cutoff.png")

    # ---------- spectra before / after + wrap-around (no padding)
    g = frequency.lowpass_filter(d, 40, "gaussian")
    nopad = frequency.lowpass_filter(c, 10, "gaussian", pad=False)
    withpad = frequency.lowpass_filter(c, 10, "gaussian", pad=True)
    fig, ax = plt.subplots(1, 5, figsize=(12, 2.6))
    ax[0].imshow(frequency.spectrum(d), cmap="gray"); ax[0].set_title("noisy spectrum")
    ax[1].imshow(frequency.spectrum(g), cmap="gray"); ax[1].set_title("after GLPF D0=40")
    show(ax[2], g, "GLPF D0=40 output")
    show(ax[3], nopad, "GLPF D0=10 NO padding\n(top/bottom wrap-around)")
    show(ax[4], withpad, "GLPF D0=10 with 2x padding")
    for a in ax[:2]:
        a.set_xticks([]); a.set_yticks([])
    save_fig(fig, "fig_exp3_spectra_wrap.png")
    wrap_top = float(np.abs(nopad[:8] - withpad[:8]).mean())

    # ---------- high-pass filtering
    fig, ax = plt.subplots(1, 5, figsize=(12, 2.6))
    show(ax[0], c, "clean camera")
    for j, kind in enumerate(["ideal", "gaussian"]):
        h = frequency.highpass_filter(c, 30, kind)
        ax[j + 1].imshow(h, cmap="gray"); ax[j + 1].set_title(f"{kind} HPF D0=30 (rescaled)")
        ax[j + 1].set_xticks([]); ax[j + 1].set_yticks([])
    hfe = frequency.high_frequency_emphasis(degraded("blur2", "camera"), 30, 1.0, 1.0)
    show(ax[3], degraded("blur2", "camera"), f"blurred s=2: PSNR {metrics.psnr(c, degraded('blur2', 'camera')):.2f}")
    show(ax[4], hfe, f"HF emphasis k1=1,k2=1: PSNR {metrics.psnr(c, hfe):.2f}")
    save_fig(fig, "fig_exp3_highpass.png")
    hfe_rows = []
    for k2 in [0.5, 1.0, 2.0]:
        r = [metrics.full_reference(clean(i), frequency.high_frequency_emphasis(degraded("blur2", i), 30, 1.0, k2))
             for i in ids]
        b = [metrics.full_reference(clean(i), degraded("blur2", i)) for i in ids]
        hfe_rows.append({"k2": k2, "PSNR_blurred": float(np.mean([x["PSNR"] for x in b])),
                         "PSNR_hfe": float(np.mean([x["PSNR"] for x in r])),
                         "SSIM_blurred": float(np.mean([x["SSIM"] for x in b])),
                         "SSIM_hfe": float(np.mean([x["SSIM"] for x in r]))})
    save_table(hfe_rows, "tab_exp3_hfe.csv")

    log("exp3_spatial_vs_frequency.py", {"images": ids, "sigmas": SIGMAS, "D0": D0S, "padding": "2x"},
        [f"{x['domain']:9s} {x['filter']:11s} {x['param']:10s} PSNR {x['PSNR']:.2f} SSIM {x['SSIM']:.4f} "
         f"EPI {x['EPI']:.4f}" for x in rows] +
        [f"equivalence spatial sigma=2 vs GLPF D0={frequency.gaussian_sigma_to_d0(2, 512):.1f}: mean |diff| "
         f"(interior) = {equiv_diff:.4f} grey levels",
         f"wrap-around: mean |nopad - pad| on top 8 rows = {wrap_top:.2f}"] +
        [f"runtime {t}" for t in times] + [f"ringing {r}" for r in ring_rows] + [f"HFE {h}" for h in hfe_rows])
    print("equiv", equiv_diff, "wrap", wrap_top, ring_rows, hfe_rows, sep="\n")


if __name__ == "__main__":
    main()
