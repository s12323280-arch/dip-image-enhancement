# Robust Image Enhancement and Restoration System

Digital Image Processing semester project (An-Najah National University, Computer Engineering).
**Domain:** poorly illuminated (low-light / night) photographs.
Classical DIP only: intensity transformations, histogram processing, spatial filtering and
frequency-domain filtering. No pre-trained or learned models.

## Quick start
```bash
pip install -r requirements.txt
python app/gui.py                         # interactive app -> http://127.0.0.1:7860
python app/cli.py path/to/image.jpg       # command line, frozen final pipeline
python scripts/run_all.py                 # reproduce EVERY result (about 17 min); add --build-report for the report
python tests/test_scratch.py              # from-scratch vs OpenCV / scikit-image checks
```

## Repository layout
```
dip/                    the library (NumPy). FROM SCRATCH: histogram, HE, padding/borders,
                        convolution, mean/Gaussian/median, Laplacian, gamma/stretching, metrics
                        (MSE, PSNR, SSIM, EPI, noise estimate), 4/8-adjacency labelling.
                        FFT via numpy.fft (allowed); filters, padding and homomorphic filter are our own code.
  intensity.py  histogram.py  spatial.py  frequency.py  metrics.py
  adjacency.py  degrade.py    pipeline.py io_utils.py
app/cli.py              command-line pipeline (all parameters exposed, saves intermediates + log.json)
app/gui.py              Gradio GUI: "Pipeline" tab + "Operation lab" tab for the practical defence
config/final_pipeline.json   FROZEN final pipeline (chosen on dev images in Experiment 4)
scripts/
  fetch_sources.py      collect raw images (already done; raw files are in data/raw)
  build_dataset.py      processed images, fixed split, controlled degradations, provenance
  run_analysis.py       histograms, intensity ranges, neighbourhoods, 4/8-adjacency, spectra,
                        from-scratch vs OpenCV verification
  exp1_..exp5_*.py      the five controlled experiments of the brief
  build_report.py       generates report/generated/Technical_Report.docx (+ PDF) from the results
  run_all.py            runs everything in order; the report is NOT regenerated unless --build-report
                        is given, and then goes to report/generated/ (the hand-edited
                        report/Technical_Report.docx is never overwritten)
tests/test_scratch.py   unit tests (bit-exact HE, convolution for all 4 border modes, median, SSIM ...)
data/
  raw/{clean,real}      original source files (17 clean references, 16 real low-light photos)
  processed/            grayscale references (<=512 px) and colour real photos (<=512 px)
  degraded/<type>/      gauss20, sp05, illum, lowcon, blur2, lowlight (seeded, reproducible)
  splits.json           fixed dev/test split (seed 42): 11+12 dev, 6+4 test (10 held out)
  provenance.csv        origin / licence / split for every image
results/figures, results/tables   every figure and table in the report (CSV)
results/outputs/        intermediate + final outputs for all test images
docs/
  EXPERIMENT_LOG.md     appended automatically by every script run (parameters + results)
  VISUAL_CRITERIA.md    documented criteria + verdicts for real images without references
  DEFENSE_GUIDE.md      predictions, manual traces and likely questions for the oral defence
  CONTRIBUTIONS.md      individual contribution statement (to fill in)
  AI_DISCLOSURE.md      disclosure of AI assistance (required by the brief)
report/                 Technical_Report.docx / .pdf
```

## Final pipeline (frozen)
`enhance: auto-gamma (mean -> 0.45)`  ->  `denoise: auto (median 3x3 for isolated impulses, else
Gaussian 3/5/7 chosen by estimated noise sigma)`; colour images are processed on Y (YCrCb) only.
Held-out low-light test images: PSNR 11.7 -> 19.6 dB, SSIM 0.29 -> 0.63 (6/6 improved).

## Data sources
- Clean references: scikit-image sample images (licences in `data/provenance.csv`).
- Real low-light photos: LIME and DICM benchmark images as redistributed in the Zero-DCE repository
  (github.com/Li-Chongyi/Zero-DCE, `data/test_data`). Only for academic use.
- To add your OWN photos: put them in `data/raw/real/` and re-run `python scripts/run_all.py`;
  the split is regenerated with the same seed (note: this changes which images are held out).
