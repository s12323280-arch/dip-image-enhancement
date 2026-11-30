"""Configurable enhancement/restoration pipeline.

A pipeline is an ordered list of steps; each step is a dict
    {"op": <name>, ...parameters...}
Ops: denoise, illum, enhance, sharpen. The order is part of the configuration
(Experiment 4 compares orders). Every intermediate result is recorded so the
CLI/GUI can save it. Colour images are processed on luminance (Y) only.
"""
import json
import time
import numpy as np

from . import intensity, histogram, spatial, frequency, metrics, adjacency, io_utils


# ------------------------------------------------------------------ step ops
def op_denoise(img, method="auto", k=3, sigma=None, **_):
    info = {}
    if method == "auto":
        # rule fixed on development images (see Experiment 2 / 4):
        # isolated 0/255 impulses -> median 3x3 ; otherwise Gaussian sized by noise level
        ext = ((img <= 0) | (img >= 255)).mean()
        iso = adjacency.isolated_impulses(img) if ext > 0.01 else 0.0
        if ext > 0.01 and iso > 0.3:
            method, k = "median", 3
        else:
            s = metrics.estimate_noise_sigma(img)
            info["noise_sigma"] = round(s, 2)
            if s < 3:
                method = "none"
            elif s < 8:
                method, k = "gaussian", 3
            elif s < 15:
                method, k = "gaussian", 5
            else:
                method, k = "gaussian", 7
        info.update({"chosen": method, "k": k, "impulse_fraction": round(float(ext), 4)})
    if method == "none":
        return img, info
    if method == "median":
        return spatial.median_filter(img, k), info
    if method == "gaussian":
        return spatial.gaussian_filter(img, k, sigma), info
    if method == "mean":
        return spatial.mean_filter(img, k), info
    if method == "gaussian_freq":
        return frequency.lowpass_filter(img, d0=k, kind="gaussian"), info
    raise ValueError(method)


def op_illum(img, method="homomorphic", d0=10, gamma_l=0.6, gamma_h=1.4, **_):
    if method == "none":
        return img, {}
    if method == "homomorphic":
        return frequency.homomorphic(img, d0, gamma_l, gamma_h), {}
    raise ValueError(method)


def op_enhance(img, method="gamma_auto", gamma=None, low_pct=1.0, high_pct=99.0, target=0.45, toe=0, **_):
    """toe > 0 replaces the gamma curve below level `toe` by a straight line
    (post-hoc fix for shadow speckles, see Experiment 5; default 0 = frozen behaviour)."""
    info = {}
    if method == "none":
        return img, info
    if method == "gamma_auto":
        g = intensity.auto_gamma(img, target)
        info["gamma"] = round(g, 3)
        if toe:
            return intensity.gamma_toe(img, g, int(toe)), info
        return intensity.gamma(img, g), info
    if method == "gamma":
        return intensity.gamma(img, gamma), info
    if method == "stretch":
        return intensity.contrast_stretch(img, low_pct, high_pct), info
    if method == "gamma_stretch":
        g = intensity.auto_gamma(img, target)
        info["gamma"] = round(g, 3)
        return intensity.contrast_stretch(intensity.gamma(img, g), low_pct, high_pct), info
    if method == "he":
        return histogram.equalize(img), info
    raise ValueError(method)


def op_sharpen(img, amount=0.5, k=5, **_):
    if amount <= 0:
        return img, {}
    return spatial.unsharp_mask(img, amount, k), {}


OPS = {"denoise": op_denoise, "illum": op_illum, "enhance": op_enhance, "sharpen": op_sharpen}


# ------------------------------------------------------------------ runner
def run_gray(img, steps):
    """Run steps on a single-channel image. Returns (output, intermediates, log)."""
    cur = np.asarray(img, dtype=np.float64)
    inter = [("00_input", cur)]
    log = []
    for i, st in enumerate(steps, 1):
        params = {k: v for k, v in st.items() if k != "op"}
        t0 = time.perf_counter()
        cur, info = OPS[st["op"]](cur, **params)
        cur = np.clip(cur, 0, 255)
        dt = time.perf_counter() - t0
        name = f"{i:02d}_{st['op']}"
        inter.append((name, cur))
        log.append({"step": name, "params": params, "info": info, "time_s": round(dt, 4)})
    return cur, inter, log


def run(img, steps):
    """Run on gray or RGB (luminance-only processing for colour)."""
    y, cr, cb = io_utils.split_luma(img)
    out_y, inter, log = run_gray(y, steps)
    out = io_utils.merge_luma(out_y, cr, cb)
    inter_rgb = [(n, io_utils.merge_luma(v, cr, cb)) for n, v in inter]
    return out, inter_rgb, log


def load_config(path):
    with open(path) as f:
        return json.load(f)


# Candidate processing orders compared in Experiment 4 (D = denoise, I = illumination, E = enhance)
ORDERS = {
    "D-E": [{"op": "denoise", "method": "auto"}, {"op": "enhance", "method": "gamma_auto"}],
    "E-D": [{"op": "enhance", "method": "gamma_auto"}, {"op": "denoise", "method": "auto"}],
    "D-I-E": [{"op": "denoise", "method": "auto"}, {"op": "illum", "method": "homomorphic"},
              {"op": "enhance", "method": "gamma_auto"}],
    "I-D-E": [{"op": "illum", "method": "homomorphic"}, {"op": "denoise", "method": "auto"},
              {"op": "enhance", "method": "gamma_auto"}],
    "E-I-D": [{"op": "enhance", "method": "gamma_auto"}, {"op": "illum", "method": "homomorphic"},
              {"op": "denoise", "method": "auto"}],
}
