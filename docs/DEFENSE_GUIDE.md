# Practical-defence preparation guide (20 marks)

In the defence each student must: process an unseen image, **predict** the effect
of changing a kernel / gamma / cut-off, **run** the change, and **explain** the
output. The instructor may ask for a **manual trace** of a small neighbourhood
filter or a histogram mapping. Practise every section below without the code.

---

## 1. Live demo script (2 minutes)

```bash
python app/gui.py                      # browser opens at http://127.0.0.1:7860
python app/cli.py their_image.jpg      # same frozen pipeline from the terminal
```
1. **Pipeline** tab: upload their image, run the frozen pipeline (E-D). Show the intermediate
   outputs, histogram before/after (shifted right, wider) and the log (chosen gamma, estimated noise sigma, chosen filter).
2. **Operation lab** tab: change ONE parameter at a time and state your prediction *before* clicking Apply.

## 2. Prediction rules - say these before you click

| Change | Prediction | Why |
|--------|------------|-----|
| gamma 1 -> 0.5 | brighter; dark tones expanded, bright tones compressed; histogram moves right | slope of s = r^g is > 1 for small r when g < 1 |
| gamma 1 -> 2 | darker; bright tones expanded | slope > 1 near r = 1 when g > 1 |
| very small gamma (0.3) on a crushed dark image | black speckles / grain in shadows | infinite slope at r = 0: levels 0,1,2 -> 0,47,59 (our Exp. 5 failure) |
| HE on a low-contrast image | full range used, histogram roughly flat, CDF roughly a straight line | T(r) = (L-1)·CDF(r) |
| HE on a noisy flat region | noise amplified (camera sky std 4.9 -> 22.5 in Exp. 1) | HE stretches the levels where most pixels are, i.e. the flat region |
| HE twice | same result as once | HE output already has an (approximately) uniform histogram |
| mean k 3 -> 9 | more noise removed, much more blur; edges spread over k pixels | averaging k² pixels: noise variance / k², step edges become ramps |
| median on salt & pepper | impulses gone, edges stay sharp | an outlier never becomes the median if fewer than half the window pixels are impulses |
| median on Gaussian noise | worse than Gaussian filter (Exp. 2) | Gaussian noise is not outliers; the average is the better estimator |
| median k too large | thin lines / corners disappear | structures smaller than half the window are removed |
| Gaussian sigma up | smoother; PSNR rises then falls (best sigma ≈ 1 for noise sigma 20) | noise-vs-detail trade-off |
| zero padding, big kernel | dark frame around the image | zeros are averaged in (21x21 mean: 10-px border mean much lower; Fig. borders) |
| ideal LPF, D0 down | blurrier and **ringing** (ripples parallel to edges) | ideal filter = sinc in space; side lobes give ±9-10 % overshoot (Gibbs) |
| Gaussian LPF, D0 down | blurrier, **no ringing** | Gaussian transforms to a Gaussian: no negative lobes |
| Butterworth n up | approaches the ideal filter, ringing appears | sharper transition |
| HPF D0 up | only finer detail (edges) remains; image mostly black/grey | more low frequencies removed |
| no zero padding in FFT filtering | wrap-around: the top edge contaminated by the bottom | DFT assumes periodic image (Exp. 3: 40 grey levels mean error on the top rows at D0 = 10) |
| homomorphic gamma_L down | flatter illumination, but global tone darker / greyer | low frequencies (illumination) attenuated in the log domain |

## 3. Manual traces (practise by hand)

### 3.1 Histogram equalisation, 4x4 image, 3 bits (L = 8), s_k = round(7·CDF)
```
f = 0 1 1 2        k    : 0      1      2      3      4      5      6      7
    1 1 2 2        n_k  : 1      5      5      3      0      0      1      1
    1 2 3 3        p_k  : .0625  .3125  .3125  .1875  0      0      .0625  .0625
    2 3 6 7        CDF  : .0625  .375   .6875  .875   .875   .875   .9375  1
                   7·CDF: 0.44   2.63   4.81   6.13   6.13   6.13   6.56   7
                   s_k  : 0      3      5      6      6      6      7      7
g = 0 3 3 5
    3 3 5 5        Note: 6 and 7 both map to 7 -> HE can MERGE levels (it is not invertible).
    3 5 6 6
    5 6 7 7
```
OpenCV's variant: s_k = round((cdf_k - cdf_min)/(N - cdf_min)·(L-1)); our code reproduces it bit-exactly.

### 3.2 Median vs mean on a real impulse (camera, salt & pepper 5 %, pixel (21,113), clean value 201)
3x3 neighbourhood sorted: `199 200 200 200 200 201 201 201 255`
- median = 5th value = **200** (error 1)
- mean = 1857 / 9 = **206.3** (error 5.3: the 255 outlier pulls the average)

### 3.3 Boundary handling: 3x3 mean at the top-left pixel of
```
10 20 30
40 50 60
70 80 90
```
| mode | 3x3 window used | result |
|------|-----------------|--------|
| zero | 0 0 0 / 0 10 20 / 0 40 50 | 120/9 = **13.3** |
| replicate | 10 10 20 / 10 10 20 / 40 40 50 | 210/9 = **23.3** |
| reflect (101) | 50 40 50 / 20 10 20 / 50 40 50 | 330/9 = **36.7** |
| symmetric | same as replicate for a radius of 1 | **23.3** |

### 3.4 Convolution vs correlation
Convolution rotates the kernel by 180°. For symmetric kernels (box, Gaussian, Laplacian) both give the
same result. `cv2.filter2D` performs correlation, so to compare with our `convolve2d` we pass the flipped kernel.

### 3.5 Gamma, PSNR, Gaussian kernel
- gamma 0.5, r = 64: s = 255·(64/255)^0.5 = 255·0.501 = **127.8 -> 128**
- MSE = 100 -> PSNR = 10·log10(255²/100) = 10·log10(650.25) = **28.13 dB**; PSNR +6 dB <=> RMSE halved
- 3-tap Gaussian, sigma = 1: exp(-x²/2) at x = -1,0,1 -> 0.607, 1, 0.607 -> normalised **0.274 0.452 0.274**.
  2-D kernel = outer product (separable: 2k instead of k² multiplications per pixel).

### 3.6 4- vs 8-adjacency
```
1 0 0
0 1 0      4-adjacency: 3 components (diagonal pixels are not 4-neighbours)
0 0 1      8-adjacency: 1 component
```
On the binarised scanned page: 273 components (4-adj.) vs 249 (8-adj.); characters whose strokes touch only diagonally are merged under 8-adjacency.
An impulse is "isolated" if no extreme-valued pixel is in its N8: that is exactly the case a 3x3 median removes (65 % of impulses in N8, 80 % in N4 at p = 5 %).

## 4. Questions you should be able to answer

**Why E-D (enhance, then denoise) and not D-E?** Decided by data (Exp. 4, dev set): E-D had the
best SSIM (0.715 vs 0.698). After gamma the noise is amplified *and* the image has normal
brightness, so the noise estimator sees it better and the filter size is chosen correctly.
Denoising first works on a dark image where noise and signal are both small.

**Why not homomorphic filtering in the final pipeline?** It was tested in 3 orders and, for the
best order, inserted at every position with 3 cut-offs (Exp. 4 grid): it always lowered SSIM.
It flattens illumination but also compresses global contrast, which a reference-based metric penalises.

**Why auto-gamma rather than HE?** On low-light images HE made SSIM worse (grid: 0.63 vs 0.72)
and amplifies noise in flat regions (Exp. 1). Gamma is monotonic, smooth, keeps the tone order
and never creates new clipping (255 -> 255).

**How is gamma chosen?** g = log(0.45)/log(mean/255), clamped to [0.25, 2.5], so the mean
brightness maps to 45 % grey. This assumes a mid-grey scene, which is why genuinely dark
scenes (Hubble, lamp at night) fail.

**How does "auto" denoising decide?** If more than 1 % of pixels are 0/255 and more than 30 % of those are
isolated (N8) -> impulse noise -> median 3x3. Otherwise noise sigma is estimated (Immerkaer:
the image is filtered with a mask that cancels smooth structure) -> none / Gaussian 3 / 5 / 7.

**Why process only the luminance (Y)?** Processing R, G and B separately with different
gammas/HE mappings changes colour ratios (hue shifts). Cost: saturation looks lower when Y
rises and chroma is kept (failure C4).

**Why are PSNR and SSIM sometimes contradictory?** PSNR is a per-pixel squared error (it
rewards the correct global brightness); SSIM compares local mean, contrast and structure
(it punishes noise and blur). Exp. 1(a): HE raised PSNR (13.9 -> 19.9) but lowered SSIM (0.55 -> 0.34).

**Is the 38 dB of min-max stretching in Exp. 1 realistic?** No: our low-contrast degradation is
linear, so linear stretching is its exact inverse. That result is optimistic; we say so in the report.

**Why padding to 2M x 2N for the FFT?** The DFT treats the image as periodic; without padding the
filter mixes opposite borders (wrap-around error).

**Spatial Gaussian vs GLPF: which to use?** Mathematically equivalent (D0 = N/(2πσ);
the difference was 8e-9 grey levels with matching borders). The spatial route is faster for small
kernels; the FFT cost is independent of kernel size (about 80 ms padded at 512²), so it wins for very large sigma.

**How did you avoid tuning on the test set?** A fixed seeded split (seed 42); all choices were made
on dev images; the config was frozen before Exp. 5. The toe fix was found on test images,
so it is reported as post-hoc and NOT used in any score.

**What would you improve?** A linear toe in the gamma curve; chroma scaling with the luminance gain;
local (tile-based / CLAHE-like) histogram processing; edge-preserving denoising
(bilateral); a scene-dependent gamma target.
