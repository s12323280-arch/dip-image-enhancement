# Visual assessment criteria for real images (no clean reference)

Real low-light photographs have no ground truth, so PSNR/SSIM cannot be computed
for them and **no invented reference scores are reported**. Instead every output
is judged against five documented criteria, viewed at 100 % and at full-image
scale, side by side with the input (input brightened linearly only for viewing).
The numbers quoted next to a verdict are measurements, not quality scores.

| ID | Criterion | Pass if ... | Measured support |
|----|-----------|-------------|------------------|
| C1 | Shadow visibility | objects that are invisible/near-black in the input become recognisable | % of pixels with Y <= 5 before/after |
| C2 | Highlight preservation | no NEW clipping of bright regions (lamps, sky) | % of pixels with Y >= 250 before/after |
| C3 | Noise / artefacts | no visibly amplified grain, speckles, blocking or blotches at 100 % | Immerkaer noise sigma before/after |
| C4 | Colour naturalness | no colour cast introduced, saturation not visibly reduced | visual |
| C5 | Global tone / contrast | no grey "veil"; dark-by-nature regions stay darker than lit ones | RMS contrast before/after |

## Held-out real test images (frozen pipeline, Experiment 5)

| Image | C1 | C2 | C3 | C4 | C5 | Notes |
|-------|----|----|----|----|----|-------|
| LIME_10 | Pass (Y<=5: 24.8 % -> 0.2 %) | Pass (Y>=250: 0.096 % -> 0.085 %) | **Partial**: black speckles in crushed building shadows (pixels at Y = 0 stay 0 while level 1 maps to about 47); Gaussian 3x3 softens brick texture | **Partial**: blue sky and walls look desaturated/greyish (only Y is boosted) | Pass | Speckles explained and fixed post hoc by a linear toe (Fig. exp5_posthoc_toe) |
| LIME_2 | Pass (14.7 % -> 0.4 %) | Pass (0.011 % -> 0.014 %; the moon was already clipped) | Pass (sigma 1.09 -> 2.04, not visible at 100 %) | Pass | Pass | Best result; cliff texture clearly visible |
| LIME_3 | Pass (2.0 % -> 0.2 %) | Pass (0 % -> 0 %) | Pass | **Partial**: colour-checker patches slightly less saturated | Pass | |
| LIME_9 | Pass (51.6 % -> 0.0 %) | Pass (2.87 % -> 2.89 %; the lamp was already clipped in the input) | Pass | **Partial**: slightly washed | **Fail**: dark background lifted to a flat grey, RMS contrast 57.8 -> 51.4, night ambience lost | Mean-based auto-gamma assumes a mid-grey scene; a lamp scene is dark by design |

Summary: C1 and C2 pass on 4/4 images. The recurring weaknesses are colour
desaturation (C4, 3/4 partial), caused by luminance-only processing, and
over-brightening of scenes that are meant to be dark (C5, 1/4 fail).

> Re-check these verdicts yourselves on your own screen before submission: visual
> assessment is subjective, and you must be able to defend every verdict in the discussion.
