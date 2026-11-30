"""Spatial-domain filtering. FROM SCRATCH (NumPy only).

Boundary handling is explicit: before filtering, the image is padded by
r = k//2 pixels on every side using one of the modes below (shown for a row
"abcd" padded by 3):

    zero       000|abcd|000     (cv2.BORDER_CONSTANT, value 0)
    replicate  aaa|abcd|ddd     (cv2.BORDER_REPLICATE)
    reflect    dcb|abcd|cba     (cv2.BORDER_REFLECT_101, OpenCV default)
    symmetric  cba|abcd|dcb     (cv2.BORDER_REFLECT)

Convolution  g(x,y) = sum_s sum_t w(s,t) f(x-s, y-t)   (kernel rotated 180 deg)
Correlation  g(x,y) = sum_s sum_t w(s,t) f(x+s, y+t)   (what cv2.filter2D does)
For symmetric kernels (box, Gaussian, Laplacian) both are identical.
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

BORDER_MODES = ("zero", "replicate", "reflect", "symmetric")


# ---------------------------------------------------------------- padding
def _pad_index(n, r, mode):
    """Source index for every padded position -r .. n-1+r."""
    i = np.arange(-r, n + r)
    if mode == "replicate":
        return np.clip(i, 0, n - 1)
    if mode == "reflect":
        if n == 1:
            return np.zeros_like(i)
        p = 2 * (n - 1)
        j = np.mod(i, p)
        return np.where(j > n - 1, p - j, j)
    if mode == "symmetric":
        p = 2 * n
        j = np.mod(i, p)
        return np.where(j >= n, p - 1 - j, j)
    raise ValueError(mode)


def pad(img, r, mode="reflect"):
    """Pad a 2-D image by r pixels (rows and columns) with the given border mode."""
    if isinstance(r, int):
        r = (r, r)
    ry, rx = r
    h, w = img.shape
    if mode == "zero":
        out = np.zeros((h + 2 * ry, w + 2 * rx), dtype=np.float64)
        out[ry:ry + h, rx:rx + w] = img
        return out
    rows = _pad_index(h, ry, mode)
    cols = _pad_index(w, rx, mode)
    return img[np.ix_(rows, cols)].astype(np.float64)


# ---------------------------------------------------------------- kernels
def box_kernel(k):
    return np.full((k, k), 1.0 / (k * k))


def gaussian_kernel_1d(k, sigma=None):
    """Sampled Gaussian. If sigma is None use OpenCV's rule
    sigma = 0.3*((k-1)*0.5 - 1) + 0.8 so results are comparable."""
    if sigma is None or sigma <= 0:
        sigma = 0.3 * ((k - 1) * 0.5 - 1) + 0.8
    x = np.arange(k) - (k - 1) / 2
    g = np.exp(-(x ** 2) / (2 * sigma ** 2))
    return g / g.sum()


def gaussian_kernel(k, sigma=None):
    g = gaussian_kernel_1d(k, sigma)
    return np.outer(g, g)  # separable: G(x,y) = g(x) g(y)


LAPLACIAN_4 = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
LAPLACIAN_8 = np.array([[1, 1, 1], [1, -8, 1], [1, 1, 1]], dtype=np.float64)
SOBEL_X = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)
SOBEL_Y = SOBEL_X.T


# ---------------------------------------------------------------- linear filtering
def correlate2d(img, kernel, border="reflect"):
    """2-D correlation, vectorised as a sum of shifted, weighted copies:
    for each kernel tap (a,b) add w[a,b] * padded[a:a+H, b:b+W].
    Cost O(H*W*m*n) like the textbook double loop, but runs in NumPy."""
    kernel = np.asarray(kernel, dtype=np.float64)
    m, n = kernel.shape
    assert m % 2 == 1 and n % 2 == 1, "odd kernel sizes only"
    h, w = img.shape
    p = pad(img, (m // 2, n // 2), border)
    out = np.zeros((h, w), dtype=np.float64)
    for a in range(m):
        for b in range(n):
            if kernel[a, b] != 0:
                out += kernel[a, b] * p[a:a + h, b:b + w]
    return out


def convolve2d(img, kernel, border="reflect"):
    """True 2-D convolution = correlation with the kernel rotated by 180 deg."""
    return correlate2d(img, np.asarray(kernel)[::-1, ::-1], border)


def convolve2d_naive(img, kernel, border="reflect"):
    """Textbook quadruple loop - only for tiny images (verification / hand traces)."""
    kernel = np.asarray(kernel, dtype=np.float64)[::-1, ::-1]
    m, n = kernel.shape
    h, w = img.shape
    p = pad(img, (m // 2, n // 2), border)
    out = np.zeros((h, w))
    for y in range(h):
        for x in range(w):
            acc = 0.0
            for a in range(m):
                for b in range(n):
                    acc += kernel[a, b] * p[y + a, x + b]
            out[y, x] = acc
    return out


def mean_filter(img, k=3, border="reflect"):
    return correlate2d(img, box_kernel(k), border)


def gaussian_filter(img, k=5, sigma=None, border="reflect"):
    """Separable implementation: rows then columns (2k instead of k^2 multiplies)."""
    g = gaussian_kernel_1d(k, sigma)
    tmp = correlate2d(img, g[None, :], border)
    return correlate2d(tmp, g[:, None], border)


def median_filter(img, k=3, border="replicate"):
    """Non-linear order-statistic filter: each output is the median of the k x k
    neighbourhood. sliding_window_view gives an (H, W, k, k) view of the padded
    image without copying; the median is taken over the last two axes."""
    r = k // 2
    is_int = np.allclose(img, np.round(img))
    p = pad(img, r, border)
    if is_int:
        p = p.astype(np.uint8 if p.max() <= 255 and p.min() >= 0 else np.int32)
    win = sliding_window_view(p, (k, k)).reshape(img.shape[0], img.shape[1], k * k)
    mid = (k * k) // 2
    return np.partition(win, mid, axis=2)[:, :, mid].astype(np.float64)


def laplacian(img, kernel=LAPLACIAN_4, border="reflect"):
    return correlate2d(img, kernel, border)


def laplacian_sharpen(img, c=-1.0, kernel=LAPLACIAN_4, border="reflect"):
    """g = f + c * lap(f); c = -1 because the kernel centre is negative."""
    return np.clip(img + c * laplacian(img, kernel, border), 0, 255)


def unsharp_mask(img, amount=1.0, k=5, sigma=None, border="reflect"):
    """g = f + amount * (f - blur(f))   (amount > 1: high-boost filtering)."""
    blur = gaussian_filter(img, k, sigma, border)
    return np.clip(img + amount * (img - blur), 0, 255)


def sobel_magnitude(img, border="reflect"):
    gx = correlate2d(img, SOBEL_X, border)
    gy = correlate2d(img, SOBEL_Y, border)
    return np.hypot(gx, gy)
