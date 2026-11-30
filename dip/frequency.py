"""Frequency-domain filtering using the FFT (numpy.fft) - the DFT itself is not
computed manually, as allowed by the brief; filter transfer functions, padding,
centering and the full filtering procedure are implemented here.

Procedure (Gonzalez & Woods, Sec. 4.7.3):
 1. zero-pad the M x N image to P x Q = 2M x 2N (avoids wrap-around error),
 2. compute F(u,v) = DFT(f) and centre it (fftshift == multiply by (-1)^(x+y)),
 3. multiply by a real, symmetric transfer function H(u,v),
 4. inverse-shift, inverse DFT, take the real part, crop to M x N.

D(u,v) = distance from the centre of the (P x Q) frequency rectangle.
Cut-off D0 is expressed in frequency samples of the padded grid.
"""
import numpy as np

L = 256


def spectrum(img, log=True):
    """Centred magnitude spectrum |F(u,v)|, log(1+|F|) for display."""
    F = np.fft.fftshift(np.fft.fft2(img))
    mag = np.abs(F)
    return np.log1p(mag) if log else mag


def distance_grid(P, Q):
    u = np.arange(P) - P / 2
    v = np.arange(Q) - Q / 2
    V, U = np.meshgrid(v, u)
    return np.sqrt(U ** 2 + V ** 2)


def lowpass(shape, d0, kind="gaussian", order=2):
    D = distance_grid(*shape)
    if kind == "ideal":
        return (D <= d0).astype(np.float64)
    if kind == "gaussian":
        return np.exp(-(D ** 2) / (2 * d0 ** 2))
    if kind == "butterworth":
        return 1.0 / (1.0 + (D / d0) ** (2 * order))
    raise ValueError(kind)


def highpass(shape, d0, kind="gaussian", order=2):
    return 1.0 - lowpass(shape, d0, kind, order)


def apply_filter(img, H_fn, pad=True, **kw):
    """Filter img with transfer function produced by H_fn((P,Q), **kw)."""
    M, N = img.shape
    P, Q = (2 * M, 2 * N) if pad else (M, N)
    fp = np.zeros((P, Q))
    fp[:M, :N] = img
    F = np.fft.fftshift(np.fft.fft2(fp))
    H = H_fn((P, Q), **kw)
    g = np.real(np.fft.ifft2(np.fft.ifftshift(H * F)))
    return g[:M, :N]


def lowpass_filter(img, d0, kind="gaussian", order=2, pad=True):
    """d0 is given relative to the UNPADDED image size; it is doubled internally
    when padding so the physical cut-off frequency is the same either way."""
    d = d0 * (2 if pad else 1)
    return apply_filter(img, lowpass, pad=pad, d0=d, kind=kind, order=order)


def highpass_filter(img, d0, kind="gaussian", order=2, pad=True):
    d = d0 * (2 if pad else 1)
    return apply_filter(img, highpass, pad=pad, d0=d, kind=kind, order=order)


def high_frequency_emphasis(img, d0=30, k1=1.0, k2=0.5, pad=True):
    """H_hfe = k1 + k2 * H_hp  (sharpening while keeping the DC/low frequencies)."""
    d = d0 * (2 if pad else 1)
    g = apply_filter(img, lambda s, d0: k1 + k2 * highpass(s, d0, "gaussian"), pad=pad, d0=d)
    return np.clip(g, 0, L - 1)


def homomorphic(img, d0=30, gamma_l=0.5, gamma_h=1.5, c=1.0, pad=True):
    """Homomorphic filtering for uneven illumination.

    Image model f = i * r (illumination x reflectance). ln f = ln i + ln r turns
    the product into a sum; illumination varies slowly (low frequencies) and
    reflectance carries detail (high frequencies). The filter
        H = (gH - gL) * (1 - exp(-c D^2 / D0^2)) + gL
    attenuates low frequencies (gL < 1, flattens illumination) and boosts high
    frequencies (gH > 1, contrast of detail). Output = exp(filtered) - 1, then
    min-max rescaled to [0, 255].
    """
    d = d0 * (2 if pad else 1)
    z = np.log1p(img.astype(np.float64))

    def H(shape, d0):
        D = distance_grid(*shape)
        return (gamma_h - gamma_l) * (1 - np.exp(-c * D ** 2 / d0 ** 2)) + gamma_l

    # mean-subtract so zero padding does not create an artificial dark border
    mu = z.mean()
    s = apply_filter(z - mu, H, pad=pad, d0=d) + gamma_l * mu
    g = np.expm1(s)
    lo, hi = np.percentile(g, [0.5, 99.5])
    return np.clip((g - lo) / max(hi - lo, 1e-9) * (L - 1), 0, L - 1)


def gaussian_sigma_to_d0(sigma, n):
    """A spatial Gaussian of std sigma (pixels) has a DFT that is a Gaussian of
    std D0 = n / (2*pi*sigma) frequency samples on an n-point grid."""
    return n / (2 * np.pi * sigma)
