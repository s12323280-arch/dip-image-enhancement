"""Image quality metrics. FROM SCRATCH (NumPy only).

Full-reference (need a clean reference f and a test image g):
  MSE  = 1/(MN) * sum (f - g)^2
  PSNR = 10 log10( MAX^2 / MSE ),  MAX = 255
  SSIM = Wang et al. 2004, Gaussian window sigma = 1.5 (11x11),
         K1 = 0.01, K2 = 0.03, C1 = (K1*L)^2, C2 = (K2*L)^2
         SSIM(x,y) = (2 mu_x mu_y + C1)(2 s_xy + C2) / ((mu_x^2+mu_y^2+C1)(s_x^2+s_y^2+C2))
  EPI  = edge-preservation index: Pearson correlation between Sobel gradient
         magnitudes of reference and test image (1 = edges perfectly preserved).
No-reference descriptors (for real images without ground truth - these are
*descriptions*, not quality scores): mean brightness, RMS contrast, entropy,
estimated noise sigma.
"""
import numpy as np
from . import spatial
from .histogram import entropy

MAX = 255.0


def mse(ref, img):
    d = ref.astype(np.float64) - img.astype(np.float64)
    return float(np.mean(d * d))


def psnr(ref, img):
    e = mse(ref, img)
    if e == 0:
        return float("inf")
    return float(10 * np.log10(MAX ** 2 / e))


def ssim(ref, img, sigma=1.5, k=11, K1=0.01, K2=0.03, full=False):
    x = ref.astype(np.float64)
    y = img.astype(np.float64)
    C1, C2 = (K1 * MAX) ** 2, (K2 * MAX) ** 2

    def blur(a):
        return spatial.gaussian_filter(a, k, sigma, border="symmetric")

    mx, my = blur(x), blur(y)
    sxx = blur(x * x) - mx * mx
    syy = blur(y * y) - my * my
    sxy = blur(x * y) - mx * my
    s = ((2 * mx * my + C1) * (2 * sxy + C2)) / ((mx * mx + my * my + C1) * (sxx + syy + C2))
    r = (k - 1) // 2  # crop borders like skimage does
    mean = float(s[r:-r, r:-r].mean())
    return (mean, s) if full else mean


def edge_preservation(ref, img):
    a = spatial.sobel_magnitude(ref).ravel()
    b = spatial.sobel_magnitude(img).ravel()
    a = a - a.mean()
    b = b - b.mean()
    return float((a @ b) / (np.sqrt((a @ a) * (b @ b)) + 1e-12))


def estimate_noise_sigma(img):
    """Immerkaer (1996) fast noise variance estimation: convolve with a mask that
    cancels local structure (difference of two Laplacians) and average |response|.
    sigma = sqrt(pi/2) / (6 (W-2)(H-2)) * sum |I * N|"""
    Nk = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float64)
    h, w = img.shape
    r = spatial.correlate2d(img.astype(np.float64), Nk)[1:-1, 1:-1]
    return float(np.sqrt(np.pi / 2) * np.abs(r).sum() / (6 * (w - 2) * (h - 2)))


def full_reference(ref, img):
    return {"MSE": mse(ref, img), "PSNR": psnr(ref, img), "SSIM": ssim(ref, img),
            "EPI": edge_preservation(ref, img)}


def no_reference(img):
    return {"mean": float(img.mean()), "rms_contrast": float(img.std()),
            "entropy": entropy(img), "noise_sigma": estimate_noise_sigma(img)}
