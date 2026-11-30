"""Histogram processing. FROM SCRATCH (NumPy only).

Histogram equalisation (HE) maps grey level r_k to
    s_k = T(r_k) = (L-1) * sum_{j<=k} p(r_j)          (Gonzalez & Woods, eq. 3-15)
which makes the CDF of the output approximately linear (output histogram
approximately uniform). OpenCV's equalizeHist uses a variant that subtracts the
CDF of the first non-empty bin so that the darkest present level maps to 0:
    s_k = round( (cdf_k - cdf_min) / (N - cdf_min) * (L-1) )
Both are implemented; method="cdfmin" reproduces OpenCV bit-exactly.
"""
import numpy as np

L = 256


def _as_levels(img):
    return np.clip(np.round(img), 0, L - 1).astype(np.int64)


def histogram_loop(img):
    """Pure-Python counting loop (slow, for teaching / verification only)."""
    h = np.zeros(L, dtype=np.int64)
    for v in _as_levels(img).ravel():
        h[v] += 1
    return h


def histogram(img):
    """h(r_k) = n_k, number of pixels with level r_k (vectorised counting)."""
    lv = _as_levels(img).ravel()
    h = np.zeros(L, dtype=np.int64)
    np.add.at(h, lv, 1)  # unbuffered "h[lv] += 1"
    return h


def pdf(img):
    h = histogram(img)
    return h / h.sum()


def cdf(img):
    return np.cumsum(pdf(img))


def equalization_mapping(img, method="cdfmin"):
    """Return the 256-entry transformation T and the intermediate tables."""
    h = histogram(img)
    n = h.sum()
    c = np.cumsum(h)
    if method == "gonzalez":
        t = np.round((L - 1) * c / n)
    elif method == "cdfmin":
        cmin = c[np.nonzero(h)[0][0]]
        if n == cmin:  # constant image
            t = np.arange(L, dtype=np.float64)
        else:
            t = np.round((c - cmin) / (n - cmin) * (L - 1))
            t = np.clip(t, 0, L - 1)
    else:
        raise ValueError(method)
    return t.astype(np.float64), {"hist": h, "cdf_counts": c, "n": n}


def equalize(img, method="cdfmin"):
    t, _ = equalization_mapping(img, method)
    return t[_as_levels(img)]


def entropy(img):
    """Shannon entropy (bits) of the grey-level distribution."""
    p = pdf(img)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())
