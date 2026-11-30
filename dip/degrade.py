"""Controlled, reproducible degradation models (all seeded).

  gaussian_noise  g = f + n,  n ~ N(0, sigma^2)
  salt_pepper     a fraction p of pixels set to 0 or 255 (half each)
  uneven_illum    g = f * i(x,y), i = smooth gradient x vignette in [i_min, 1]
  low_contrast    g = a + (b-a) * f/255  (range compressed into [a, b])
  blur            g = h * f, h = Gaussian PSF with std sigma
  low_light       realistic night capture: f -> dark gamma -> uneven illumination
                  -> sensor (Gaussian) noise -> 8-bit quantisation
"""
import numpy as np
from . import spatial


def _q(img):
    return np.clip(np.round(img), 0, 255)


def gaussian_noise(img, sigma=20, seed=0):
    rng = np.random.default_rng(seed)
    return _q(img + rng.normal(0, sigma, img.shape))


def salt_pepper(img, p=0.05, seed=0):
    rng = np.random.default_rng(seed)
    out = img.copy()
    u = rng.random(img.shape)
    out[u < p / 2] = 0
    out[(u >= p / 2) & (u < p)] = 255
    return out


def illumination_field(shape, i_min=0.25, angle_deg=30, seed=0):
    """Smooth multiplicative illumination: linear ramp along a direction times a
    radial fall-off centred at a random point. Values in [i_min, 1]."""
    rng = np.random.default_rng(seed)
    h, w = shape
    y, x = np.mgrid[0:h, 0:w]
    y = y / (h - 1)
    x = x / (w - 1)
    a = np.deg2rad(angle_deg)
    ramp = x * np.cos(a) + y * np.sin(a)
    ramp = (ramp - ramp.min()) / (ramp.max() - ramp.min())
    cy, cx = rng.uniform(0.3, 0.7, 2)
    rad = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / 0.35)
    field = 0.6 * ramp + 0.4 * rad
    field = (field - field.min()) / (field.max() - field.min())
    return i_min + (1 - i_min) * field


def uneven_illumination(img, i_min=0.25, angle_deg=30, seed=0):
    return _q(img * illumination_field(img.shape, i_min, angle_deg, seed))


def low_contrast(img, a=80, b=160):
    return _q(a + (b - a) * img / 255.0)


def blur(img, sigma=2.0):
    k = int(2 * np.ceil(3 * sigma) + 1)
    return _q(spatial.gaussian_filter(img, k, sigma))


def low_light(img, gamma=2.0, scale=0.6, i_min=0.3, noise_sigma=6, seed=0):
    """Composite degradation that mimics a poorly lit capture."""
    dark = 255 * scale * (img / 255.0) ** gamma
    dark = dark * illumination_field(img.shape, i_min, seed=seed)
    rng = np.random.default_rng(seed + 1000)
    return _q(dark + rng.normal(0, noise_sigma, img.shape))


# Registry used by the dataset script (name -> callable(img, seed))
DEGRADATIONS = {
    "gauss20": lambda f, s: gaussian_noise(f, 20, s),
    "sp05": lambda f, s: salt_pepper(f, 0.05, s),
    "illum": lambda f, s: uneven_illumination(f, 0.25, 30 + 40 * (s % 4), s),
    "lowcon": lambda f, s: low_contrast(f, 80, 160),
    "blur2": lambda f, s: blur(f, 2.0),
    "lowlight": lambda f, s: low_light(f, 2.0, 0.6, 0.3, 6, s),
}
