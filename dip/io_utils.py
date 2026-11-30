"""Image I/O and colour handling.

Colour images are processed on their luminance channel only (Y of YCrCb):
all enhancement/restoration acts on Y, chroma (Cr, Cb) is kept, so colours do
not shift when brightness changes.
"""
import os
import cv2
import numpy as np


def read(path, gray=False):
    """Read an image as float64 [0,255]. Colour images are returned RGB."""
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE if gray else cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(path)
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return img.astype(np.float64)


def to_uint8(img):
    """Round and clip to valid 8-bit range."""
    return np.clip(np.round(img), 0, 255).astype(np.uint8)


def write(path, img):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    out = to_uint8(img)
    if out.ndim == 3:
        out = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)
    cv2.imwrite(path, out)


def to_gray(img):
    """ITU-R BT.601 luma: Y = 0.299 R + 0.587 G + 0.114 B."""
    if img.ndim == 2:
        return img.astype(np.float64)
    return img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114


def split_luma(img):
    """RGB -> (Y, Cr, Cb) as float64. Grayscale -> (Y, None, None)."""
    if img.ndim == 2:
        return img.astype(np.float64), None, None
    ycc = cv2.cvtColor(to_uint8(img), cv2.COLOR_RGB2YCrCb).astype(np.float64)
    return ycc[..., 0], ycc[..., 1], ycc[..., 2]


def merge_luma(y, cr, cb):
    if cr is None:
        return y
    ycc = np.dstack([to_uint8(y), to_uint8(cr), to_uint8(cb)])
    return cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB).astype(np.float64)


def resize_max(img, max_side=512):
    """Downscale (area interpolation) so the longest side is <= max_side."""
    h, w = img.shape[:2]
    s = max_side / max(h, w)
    if s >= 1:
        return img
    return cv2.resize(img, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_AREA)
