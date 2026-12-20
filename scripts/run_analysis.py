"""Image analysis + from-scratch verification.

Outputs:
  fig_degradations.png       clean reference, the 6 controlled degradations and their histograms
  fig_histograms_real.png    histograms / intensity ranges of real low-light photos
  fig_adjacency.png          4- vs 8-adjacency connected components on a binarised page
  fig_borders.png            effect of boundary handling (zero vs reflect padding)
  fig_spectra.png            centred magnitude spectra of each degradation type
  tab_intensity_ranges.csv   min/max/percentiles/mean/std/entropy per representative image
  tab_neighbourhood.csv      5x5 neighbourhood around an impulse pixel (manual trace)
  tab_scratch_vs_opencv.csv  max |difference| and runtime, ours vs OpenCV
  tab_adjacency.csv          component counts and isolated-impulse fractions
"""
import os
import time

import cv2
import numpy as np

from common import (ROOT, clean, degraded, real, save_fig, save_table, show, log, plt, splits)
from dip import histogram, spatial, frequency, adjacency, metrics, io_utils


def timeit(fn, n=3):
    best = 1e9
    for _ in range(n):
        t = time.perf_counter()
        r = fn()
        best = min(best, time.perf_counter() - t)
    return r, best


def main():
    S = splits()
    kinds = ["gauss20", "sp05", "illum", "lowcon", "blur2", "lowlight"]
    names = {"gauss20": "Gaussian noise s=20", "sp05": "Salt&pepper 5%", "illum": "Uneven illum.",
             "lowcon": "Low contrast [80,160]", "blur2": "Gaussian blur s=2", "lowlight": "Low light (composite)"}
    ref = "camera"
    f = clean(ref)

    # ---------- degradations + histograms
    fig, ax = plt.subplots(2, 7, figsize=(13, 3.8), gridspec_kw={"height_ratios": [2.2, 1]})
    imgs = [("Clean reference", f)] + [(names[k], degraded(k, ref)) for k in kinds]
    for j, (t, im) in enumerate(imgs):
        show(ax[0, j], im, t)
        ax[1, j].bar(np.arange(256), histogram.histogram(im), width=1, color="k")
        ax[1, j].set_yticks([])
        ax[1, j].set_xlim(0, 255)
    save_fig(fig, "fig_degradations.png")

    # ---------- intensity ranges
    rows = []
    reps = [("camera (clean)", f), ("camera lowcon", degraded("lowcon", ref)),
            ("camera illum", degraded("illum", ref)), ("camera lowlight", degraded("lowlight", ref))]
    for r in ["LIME_1", "DICM_01", "DICM_22", "LIME_8"]:
        reps.append((f"{r} (real, Y)", io_utils.split_luma(real(r))[0]))
    for t, im in reps:
        p = np.percentile(im, [1, 50, 99])
        rows.append({"image": t, "min": float(im.min()), "p1": p[0], "median": p[1], "p99": p[2],
                     "max": float(im.max()), "mean": float(im.mean()), "std": float(im.std()),
                     "entropy_bits": histogram.entropy(np.round(im)),
                     "frac_below_50": float((im < 50).mean())})
    save_table(rows, "tab_intensity_ranges.csv", 2)

    fig, ax = plt.subplots(2, 4, figsize=(11, 4), gridspec_kw={"height_ratios": [2, 1]})
    for j, r in enumerate(["LIME_1", "DICM_01", "DICM_22", "LIME_8"]):
        im = real(r)
        y = io_utils.split_luma(im)[0]
        show(ax[0, j], im, r)
        h = histogram.histogram(y)
        ax[1, j].bar(np.arange(256), h, width=1, color="k")
        ax[1, j].plot(np.cumsum(h) / h.sum() * h.max(), "r", lw=1)
        ax[1, j].set_xlim(0, 255)
        ax[1, j].set_yticks([])
        ax[1, j].set_title(f"Y histogram (red: CDF), median={np.median(y):.0f}")
    save_fig(fig, "fig_histograms_real.png")

    # ---------- pixel neighbourhood of an impulse (manual trace material)
    sp = degraded("sp05", ref)
    ys, xs = np.where(sp == 255)
    # choose an isolated salt pixel inside a mostly smooth region (sky, top of image)
    cand = [(y, x) for y, x in zip(ys, xs) if 20 < y < 120 and 20 < x < 490]
    y0, x0 = cand[0]
    nb = adjacency.neighbourhood(sp, y0, x0, 2)
    nb_rows = [{"row": f"y{dy:+d}", **{f"x{dx:+d}": int(nb[dy + 2, dx + 2]) for dx in range(-2, 3)}}
               for dy in range(-2, 3)]
    save_table(nb_rows, "tab_neighbourhood.csv")
    c3 = nb[1:4, 1:4]
    trace = {"pixel": (int(y0), int(x0)), "value": int(sp[y0, x0]), "clean_value": int(f[y0, x0]),
             "3x3_sorted": sorted(c3.ravel().astype(int).tolist()),
             "median3": float(np.median(c3)), "mean3": float(c3.mean())}

    # ---------- adjacency on binarised page
    page = clean("page")
    bg = spatial.gaussian_filter(page, 31, 10)
    binary = (page < bg - 10)  # dark text on locally estimated background
    lab4, n4 = adjacency.label_components(binary, 4)
    lab8, n8 = adjacency.label_components(binary, 8)
    iso4 = adjacency.isolated_impulses(sp, connectivity=4)
    iso8 = adjacency.isolated_impulses(sp, connectivity=8)
    save_table([{"case": "page text (local threshold)", "components_4": n4, "components_8": n8},
                {"case": "camera sp05: isolated impulse fraction", "components_4": iso4,
                 "components_8": iso8}], "tab_adjacency.csv")
    rng = np.random.default_rng(1)
    cm = np.vstack([[0, 0, 0], rng.uniform(0.2, 1, (max(n4, n8) + 1, 3))])
    fig, ax = plt.subplots(1, 3, figsize=(11, 2.4))
    show(ax[0], page, "page (clean)")
    ax[1].imshow(cm[lab4])
    ax[1].set_title(f"4-adjacency: {n4} components")
    ax[2].imshow(cm[lab8])
    ax[2].set_title(f"8-adjacency: {n8} components")
    for a in ax[1:]:
        a.set_xticks([]); a.set_yticks([])
    save_fig(fig, "fig_adjacency.png")

    # ---------- scratch vs OpenCV
    cmp = []
    u8 = f.astype(np.uint8)
    o, t_o = timeit(lambda: histogram.equalize(f))
    r, t_r = timeit(lambda: cv2.equalizeHist(u8))
    cmp.append({"operation": "Histogram equalisation", "border": "-", "max_abs_diff": float(np.abs(o - r).max()),
                "ours_ms": t_o * 1e3, "opencv_ms": t_r * 1e3})
    k = spatial.gaussian_kernel(5, 1.2)
    cvb = {"zero": cv2.BORDER_CONSTANT, "replicate": cv2.BORDER_REPLICATE,
           "reflect": cv2.BORDER_REFLECT_101, "symmetric": cv2.BORDER_REFLECT}
    for m, b in cvb.items():
        o, t_o = timeit(lambda: spatial.convolve2d(f, k, m))
        r, t_r = timeit(lambda: cv2.filter2D(f, cv2.CV_64F, k[::-1, ::-1], borderType=b))
        cmp.append({"operation": "Convolution 5x5 Gaussian", "border": m,
                    "max_abs_diff": float(np.abs(o - r).max()), "ours_ms": t_o * 1e3, "opencv_ms": t_r * 1e3})
    o, t_o = timeit(lambda: spatial.gaussian_filter(f, 5, 1.2))
    r, t_r = timeit(lambda: cv2.GaussianBlur(f, (5, 5), 1.2))
    cmp.append({"operation": "Separable Gaussian 5x5", "border": "reflect",
                "max_abs_diff": float(np.abs(o - r).max()), "ours_ms": t_o * 1e3, "opencv_ms": t_r * 1e3})
    o, t_o = timeit(lambda: spatial.median_filter(sp, 3))
    r, t_r = timeit(lambda: cv2.medianBlur(sp.astype(np.uint8), 3))
    cmp.append({"operation": "Median 3x3", "border": "replicate", "max_abs_diff": float(np.abs(o - r).max()),
                "ours_ms": t_o * 1e3, "opencv_ms": t_r * 1e3})
    small = f[:64, :64]
    o, t_o = timeit(lambda: spatial.convolve2d_naive(small, k), 1)
    r = spatial.convolve2d(small, k)
    cmp.append({"operation": "Naive 4-loop conv (64x64 crop)", "border": "reflect",
                "max_abs_diff": float(np.abs(o - r).max()), "ours_ms": t_o * 1e3, "opencv_ms": float("nan")})
    save_table(cmp, "tab_scratch_vs_opencv.csv", 6)

    # ---------- boundary handling effect
    fig, ax = plt.subplots(1, 4, figsize=(10, 2.6))
    for j, m in enumerate(["zero", "replicate", "reflect", "symmetric"]):
        g = spatial.mean_filter(f, 21, m)
        show(ax[j], g[:96, :96], f"21x21 mean, {m}\nmean of 10-px border = {g[:10].mean():.0f}")
    save_fig(fig, "fig_borders.png")

    # ---------- spectra
    fig, ax = plt.subplots(2, 5, figsize=(11, 4.6))
    for j, (t, im) in enumerate([("Clean", f), ("Gaussian noise", degraded("gauss20", ref)),
                                 ("Salt & pepper", sp), ("Blur s=2", degraded("blur2", ref)),
                                 ("Uneven illum.", degraded("illum", ref))]):
        show(ax[0, j], im, t)
        ax[1, j].imshow(frequency.spectrum(im), cmap="gray")
        ax[1, j].set_xticks([]); ax[1, j].set_yticks([])
        ax[1, j].set_title("log(1+|F(u,v)|), centred")
    save_fig(fig, "fig_spectra.png")

    # high-frequency energy fraction (outside radius 64) per degradation - quantifies the spectra
    def hf_frac(im):
        P = frequency.spectrum(im, log=False) ** 2
        D = frequency.distance_grid(*im.shape)
        return float(P[D > 64].sum() / P.sum())
    hf = {t: hf_frac(im) for t, im in [("clean", f), ("gauss20", degraded("gauss20", ref)),
                                       ("sp05", sp), ("blur2", degraded("blur2", ref))]}

    log("run_analysis.py", {"reference": ref, "page_threshold": "page < gauss31(page) - 10"},
        [f"camera sp05 impulse trace: {trace}",
         f"page components: 4-adj={n4}, 8-adj={n8}; isolated impulses N4={iso4:.3f} N8={iso8:.3f}",
         "scratch vs OpenCV max|diff|: " + ", ".join(f"{c['operation']}/{c['border']}={c['max_abs_diff']:.2e}"
                                                  for c in cmp),
         f"high-frequency energy fraction (D>64): {hf}"])
    with open(os.path.join(ROOT, "results", "tables", "analysis_trace.txt"), "w") as fh:
        fh.write(repr(trace) + "\n" + repr(hf))
    print(trace, n4, n8, iso4, iso8, hf, sep="\n")
    for c in cmp:
        print(c)


if __name__ == "__main__":
    main()
