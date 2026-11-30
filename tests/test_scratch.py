"""Correctness tests: from-scratch implementations vs OpenCV / scikit-image.
Run:  python -m pytest -q tests/      (or: python tests/test_scratch.py)
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dip import histogram, spatial, metrics, adjacency  # noqa: E402

rng = np.random.default_rng(0)
IMG = rng.integers(0, 256, (64, 80)).astype(np.float64)
CV_BORDER = {"zero": cv2.BORDER_CONSTANT, "replicate": cv2.BORDER_REPLICATE,
             "reflect": cv2.BORDER_REFLECT_101, "symmetric": cv2.BORDER_REFLECT}


def test_padding_matches_numpy_and_cv():
    row = np.array([[1, 2, 3, 4]], dtype=float)
    assert spatial.pad(row, (0, 3), "replicate")[0].tolist() == [1, 1, 1, 1, 2, 3, 4, 4, 4, 4]
    assert spatial.pad(row, (0, 3), "reflect")[0].tolist() == [4, 3, 2, 1, 2, 3, 4, 3, 2, 1]
    assert spatial.pad(row, (0, 3), "symmetric")[0].tolist() == [3, 2, 1, 1, 2, 3, 4, 4, 3, 2]
    for m, b in CV_BORDER.items():
        ref = cv2.copyMakeBorder(IMG, 4, 4, 4, 4, b, value=0)
        assert np.array_equal(spatial.pad(IMG, 4, m), ref), m


def test_histogram():
    assert np.array_equal(histogram.histogram(IMG), histogram.histogram_loop(IMG))
    ref = cv2.calcHist([IMG.astype(np.uint8)], [0], None, [256], [0, 256]).ravel()
    assert np.array_equal(histogram.histogram(IMG), ref)


def test_equalize_bit_exact_vs_opencv():
    for seed in range(5):
        im = np.clip(np.random.default_rng(seed).normal(90, 25, (100, 120)), 0, 255).round()
        ours = histogram.equalize(im, "cdfmin")
        ref = cv2.equalizeHist(im.astype(np.uint8))
        assert np.array_equal(ours.astype(np.uint8), ref)


def test_convolution_vs_opencv_all_borders():
    k = rng.normal(size=(5, 5))  # non-symmetric kernel exposes flip errors
    for m, b in CV_BORDER.items():
        ours = spatial.convolve2d(IMG, k, m)
        # filter2D is correlation -> flip kernel; anchor must be adjusted for flip
        ref = cv2.filter2D(IMG, cv2.CV_64F, k[::-1, ::-1], borderType=b)
        assert np.abs(ours - ref).max() < 1e-9, m


def test_naive_equals_vectorised():
    small = IMG[:12, :10]
    k = rng.normal(size=(3, 3))
    assert np.allclose(spatial.convolve2d(small, k), spatial.convolve2d_naive(small, k))


def test_gaussian_and_mean_and_median():
    # explicit sigma: with sigma=0 OpenCV uses fixed binomial tables for k<=7
    ref = cv2.GaussianBlur(IMG, (5, 5), 1.2, borderType=cv2.BORDER_REFLECT_101)
    assert np.abs(spatial.gaussian_filter(IMG, 5, 1.2) - ref).max() < 1e-9
    ref = cv2.blur(IMG, (5, 5), borderType=cv2.BORDER_REFLECT_101)
    assert np.abs(spatial.mean_filter(IMG, 5) - ref).max() < 1e-9
    for k in (3, 5, 7):
        ref = cv2.medianBlur(IMG.astype(np.uint8), k)
        assert np.array_equal(spatial.median_filter(IMG, k).astype(np.uint8), ref)


def test_metrics_vs_skimage():
    from skimage.metrics import peak_signal_noise_ratio, structural_similarity
    a = rng.integers(0, 256, (96, 96)).astype(np.float64)
    b = np.clip(a + rng.normal(0, 15, a.shape), 0, 255)
    assert abs(metrics.psnr(a, b) - peak_signal_noise_ratio(a, b, data_range=255)) < 1e-9
    ref = structural_similarity(a, b, data_range=255, gaussian_weights=True, sigma=1.5,
                                use_sample_covariance=False)
    assert abs(metrics.ssim(a, b) - ref) < 1e-6


def test_components_4_vs_8():
    b = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    assert adjacency.label_components(b, 4)[1] == 3
    assert adjacency.label_components(b, 8)[1] == 1
    big = rng.random((60, 60)) > 0.6
    n4 = adjacency.label_components(big, 4)[1]
    n8 = adjacency.label_components(big, 8)[1]
    assert n4 == cv2.connectedComponents(big.astype(np.uint8), connectivity=4)[0] - 1
    assert n8 == cv2.connectedComponents(big.astype(np.uint8), connectivity=8)[0] - 1


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
