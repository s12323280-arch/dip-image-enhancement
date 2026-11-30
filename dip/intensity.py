"""Point-wise intensity transformations s = T(r). FROM SCRATCH (NumPy only).

All transforms are implemented as 256-entry look-up tables (LUTs): for 8-bit
input, T is evaluated once per grey level and then indexed, which is exactly how
a point operation is defined (output depends only on the pixel value).
"""
import numpy as np

L = 256


def apply_lut(img, lut):
    idx = np.clip(np.round(img), 0, L - 1).astype(np.int64)
    return lut[idx].astype(np.float64)


def negative(img):
    """s = (L-1) - r"""
    return (L - 1) - img


def log_transform(img, c=None):
    """s = c * log(1 + r); c chosen so that 255 -> 255."""
    if c is None:
        c = (L - 1) / np.log(L)
    return c * np.log1p(img)


def gamma_lut(gamma, c=1.0):
    r = np.arange(L) / (L - 1)
    return (L - 1) * c * np.power(r, gamma)


def gamma(img, g, c=1.0):
    """Power-law: s = (L-1) * c * (r/(L-1))^g.  g<1 brightens dark images, g>1 darkens."""
    return np.clip(apply_lut(img, gamma_lut(g, c)), 0, L - 1)


def gamma_toe_lut(g, r0=8):
    """Gamma with a linear 'toe' below level r0 (like the sRGB curve).

    For g < 1 the power law has infinite slope at r = 0, so the first few
    quantisation levels 0,1,2,... are pulled apart (0 -> 0 but 1 -> ~47 for
    g = 0.3), which shows up as black speckles / grain in crushed shadows.
    Below r0 the curve is replaced by the straight chord from (0,0) to
    (r0, T(r0)); the curve stays continuous and monotonic."""
    lut = gamma_lut(g)
    lut[:r0] = np.arange(r0) * lut[r0] / r0
    return lut


def gamma_toe(img, g, r0=8):
    return np.clip(apply_lut(img, gamma_toe_lut(g, r0)), 0, L - 1)


def auto_gamma(img, target_mean=0.5):
    """Choose gamma so the mean normalised intensity m maps to target_mean:
    m^g = target  ->  g = log(target)/log(m).  Clamped to [0.25, 2.5]."""
    m = float(np.clip(img.mean() / (L - 1), 1e-3, 0.999))
    g = np.log(target_mean) / np.log(m)
    return float(np.clip(g, 0.25, 2.5))


def contrast_stretch(img, low_pct=0.0, high_pct=100.0):
    """Linear stretch of [r_lo, r_hi] to [0, 255].

    low_pct/high_pct = 0/100 is classic min-max stretching; e.g. 1/99 is the
    robust (saturating) version that ignores a few outlier pixels.
    """
    lo, hi = np.percentile(img, [low_pct, high_pct])
    if hi - lo < 1e-6:
        return img.copy()
    return np.clip((img - lo) * (L - 1) / (hi - lo), 0, L - 1)


def piecewise_linear(img, r1, s1, r2, s2):
    """Gonzalez & Woods piecewise-linear contrast stretching through
    (0,0)-(r1,s1)-(r2,s2)-(255,255)."""
    xp = [0, r1, r2, L - 1]
    fp = [0, s1, s2, L - 1]
    lut = np.interp(np.arange(L), xp, fp)
    return apply_lut(img, lut)
