"""Interactive application (Gradio web UI, opens in the browser).

Run:  python app/gui.py          -> http://127.0.0.1:7860

Tab 1 "Pipeline": upload any (unseen) image, run the frozen final pipeline or
       change order and every stage parameter; shows final result, every
       intermediate step, histograms, spectra, metrics (MSE/PSNR/SSIM/EPI when a
       clean reference is uploaded) and saves all outputs to disk.
Tab 2 "Operation lab": apply ONE operation (gamma, stretching, HE, mean /
       median / Gaussian / Laplacian with a chosen border, ideal / Butterworth /
       Gaussian low- or high-pass, homomorphic) - meant for the practical
       defence: predict the effect of a kernel / gamma / cut-off change, run it,
       and explain the histogram and spectrum.
"""
import datetime
import json
import os
import sys

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
import gradio as gr  # noqa: E402
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dip import pipeline, metrics, io_utils, histogram, intensity, spatial, frequency  # noqa: E402

OUT = os.path.join(ROOT, "results", "outputs", "app_runs")
FINAL = pipeline.load_config(os.path.join(ROOT, "config", "final_pipeline.json"))


def _f(img):
    return None if img is None else np.asarray(img).astype(np.float64)[..., :3] if np.asarray(img).ndim == 3 \
        else np.asarray(img).astype(np.float64)


def hist_spec_plot(inp, out):
    yi, yo = io_utils.split_luma(inp)[0], io_utils.split_luma(out)[0]
    fig, ax = plt.subplots(2, 2, figsize=(8, 5))
    for j, (t, y) in enumerate([("input", yi), ("output", yo)]):
        h = histogram.histogram(y)
        ax[0, j].bar(np.arange(256), h, width=1, color="k")
        ax[0, j].plot(np.cumsum(h) / h.sum() * h.max(), "r", lw=1)
        ax[0, j].set_xlim(0, 255); ax[0, j].set_yticks([])
        ax[0, j].set_title(f"{t} histogram (mean {y.mean():.0f}, std {y.std():.0f})")
        ax[1, j].imshow(frequency.spectrum(y), cmap="gray")
        ax[1, j].set_title(f"{t} centred log spectrum"); ax[1, j].axis("off")
    fig.tight_layout()
    return fig


def make_steps(use_final, order, enh, target, gam, toe, den, k, ill, d0, gl, gh, sharp):
    if use_final:
        steps = json.loads(json.dumps(FINAL["steps"]))
        if toe:
            steps[[s["op"] for s in steps].index("enhance")]["toe"] = int(toe)
        return steps
    steps = []
    for o in order.split("-"):
        if o == "E":
            steps.append({"op": "enhance", "method": enh, "target": target, "gamma": gam, "toe": int(toe)})
        elif o == "D":
            steps.append({"op": "denoise", "method": den, "k": int(k)})
        elif o == "I":
            steps.append({"op": "illum", "method": ill, "d0": d0, "gamma_l": gl, "gamma_h": gh})
        elif o == "S":
            steps.append({"op": "sharpen", "amount": sharp})
    return steps


def run_pipeline(img, ref, use_final, order, enh, target, gam, toe, den, k, ill, d0, gl, gh, sharp):
    if img is None:
        raise gr.Error("Upload an image first")
    img = _f(img)
    steps = make_steps(use_final, order, enh, target, gam, toe, den, k, ill, d0, gl, gh, sharp)
    out, inter, log = pipeline.run(img, steps)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    d = os.path.join(OUT, stamp)
    for n, im in inter:
        io_utils.write(os.path.join(d, n + ".png"), im)
    io_utils.write(os.path.join(d, "final.png"), out)
    rep = {"steps": steps, "log": log,
           "no_reference_in": metrics.no_reference(io_utils.split_luma(img)[0]),
           "no_reference_out": metrics.no_reference(io_utils.split_luma(out)[0])}
    if ref is not None:
        r = io_utils.to_gray(_f(ref))
        if r.shape != io_utils.to_gray(img).shape:
            raise gr.Error("Reference must have the same size as the input")
        rep["full_reference_in"] = metrics.full_reference(r, io_utils.to_gray(img))
        rep["full_reference_out"] = metrics.full_reference(r, io_utils.to_gray(out))
    with open(os.path.join(d, "log.json"), "w") as f:
        json.dump(rep, f, indent=2)
    gallery = [(io_utils.to_uint8(im), n) for n, im in inter]
    summary = f"Saved to {d}\n" + json.dumps(rep, indent=1)
    return io_utils.to_uint8(out), gallery, hist_spec_plot(img, out), summary


def run_op(img, op, gam, lo, hi, k, border, kind, d0, order_bw, gl, gh):
    if img is None:
        raise gr.Error("Upload an image first")
    y = io_utils.to_gray(_f(img))
    k = int(k)
    if op == "Gamma":
        o = intensity.gamma(y, gam)
    elif op == "Contrast stretching":
        o = intensity.contrast_stretch(y, lo, hi)
    elif op == "Histogram equalisation":
        o = histogram.equalize(y)
    elif op == "Mean filter":
        o = spatial.mean_filter(y, k, border)
    elif op == "Median filter":
        o = spatial.median_filter(y, k, border)
    elif op == "Gaussian filter":
        o = spatial.gaussian_filter(y, k, None, border)
    elif op == "Laplacian sharpening":
        o = spatial.laplacian_sharpen(y, border=border)
    elif op == "Low-pass (frequency)":
        o = frequency.lowpass_filter(y, d0, kind, order_bw)
    elif op == "High-pass (frequency)":
        h = frequency.highpass_filter(y, d0, kind, order_bw)
        o = (h - h.min()) / max(h.max() - h.min(), 1e-9) * 255
    elif op == "Homomorphic":
        o = frequency.homomorphic(y, d0, gl, gh)
    else:
        raise gr.Error(op)
    o = np.clip(o, 0, 255)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    io_utils.write(os.path.join(OUT, "lab", f"{stamp}_{op.replace(' ', '_')}.png"), o)
    info = {"operation": op, "mean_in": float(y.mean()), "mean_out": float(o.mean()),
            "std_in": float(y.std()), "std_out": float(o.std()),
            "noise_sigma_in": metrics.estimate_noise_sigma(y), "noise_sigma_out": metrics.estimate_noise_sigma(o)}
    return io_utils.to_uint8(o), hist_spec_plot(y, o), json.dumps(info, indent=1)


def build():
    with gr.Blocks(title="Robust Image Enhancement and Restoration") as demo:
        gr.Markdown("## Robust Image Enhancement and Restoration System\nClassical DIP only - "
                    "intensity transforms, histogram processing, spatial and frequency-domain filtering.")
        with gr.Tab("Pipeline"):
            with gr.Row():
                with gr.Column():
                    img = gr.Image(label="Input image (any unseen image)", type="numpy")
                    ref = gr.Image(label="Optional clean reference (same size) for MSE/PSNR/SSIM", type="numpy")
                    use_final = gr.Checkbox(True, label=f"Use FROZEN final pipeline: {json.dumps(FINAL['steps'])}")
                    order = gr.Dropdown(["E-D", "D-E", "D-I-E", "I-D-E", "E-I-D", "I-E-D", "E-D-S", "D-E-S"],
                                        value="E-D", label="Order (E enhance, D denoise, I illumination, S sharpen)")
                    with gr.Accordion("Enhancement (E)", open=False):
                        enh = gr.Dropdown(["gamma_auto", "gamma", "stretch", "gamma_stretch", "he", "none"],
                                          value="gamma_auto", label="method")
                        target = gr.Slider(0.2, 0.7, 0.45, step=0.01, label="auto-gamma target mean")
                        gam = gr.Slider(0.2, 3.0, 0.6, step=0.05, label="fixed gamma (method=gamma)")
                        toe = gr.Slider(0, 16, 0, step=1, label="linear toe below level (0 = off)")
                    with gr.Accordion("Denoising (D)", open=False):
                        den = gr.Dropdown(["auto", "median", "gaussian", "mean", "none"], value="auto", label="method")
                        k = gr.Slider(3, 11, 3, step=2, label="kernel size k")
                    with gr.Accordion("Illumination (I) - homomorphic", open=False):
                        ill = gr.Dropdown(["homomorphic", "none"], value="homomorphic", label="method")
                        d0 = gr.Slider(2, 60, 10, step=1, label="D0")
                        gl = gr.Slider(0.2, 1.0, 0.6, step=0.05, label="gamma_L (<1)")
                        gh = gr.Slider(1.0, 2.5, 1.4, step=0.05, label="gamma_H (>1)")
                    with gr.Accordion("Sharpening (S)", open=False):
                        sharp = gr.Slider(0, 2, 0.5, step=0.1, label="unsharp amount")
                    btn = gr.Button("Run pipeline", variant="primary")
                with gr.Column():
                    out = gr.Image(label="Final output")
                    gal = gr.Gallery(label="Intermediate outputs", columns=4, height=220)
                    plot = gr.Plot(label="Histograms and spectra")
                    txt = gr.Textbox(label="Log / metrics", lines=12)
            btn.click(run_pipeline, [img, ref, use_final, order, enh, target, gam, toe, den, k, ill, d0, gl, gh,
                                     sharp], [out, gal, plot, txt])
        with gr.Tab("Operation lab"):
            with gr.Row():
                with gr.Column():
                    img2 = gr.Image(label="Input", type="numpy")
                    op = gr.Dropdown(["Gamma", "Contrast stretching", "Histogram equalisation", "Mean filter",
                                      "Median filter", "Gaussian filter", "Laplacian sharpening",
                                      "Low-pass (frequency)", "High-pass (frequency)", "Homomorphic"],
                                     value="Gamma", label="Operation (from-scratch implementations)")
                    g2 = gr.Slider(0.1, 3.0, 0.5, step=0.05, label="gamma")
                    lo = gr.Slider(0, 20, 1, step=0.5, label="stretch low percentile")
                    hi = gr.Slider(80, 100, 99, step=0.5, label="stretch high percentile")
                    k2 = gr.Slider(3, 15, 3, step=2, label="kernel size")
                    border = gr.Dropdown(list(spatial.BORDER_MODES), value="reflect", label="border handling")
                    kind = gr.Dropdown(["ideal", "butterworth", "gaussian"], value="gaussian", label="filter type")
                    d02 = gr.Slider(2, 200, 30, step=1, label="cut-off D0")
                    nbw = gr.Slider(1, 6, 2, step=1, label="Butterworth order n")
                    gl2 = gr.Slider(0.2, 1.0, 0.6, step=0.05, label="homomorphic gamma_L")
                    gh2 = gr.Slider(1.0, 2.5, 1.4, step=0.05, label="homomorphic gamma_H")
                    btn2 = gr.Button("Apply", variant="primary")
                with gr.Column():
                    out2 = gr.Image(label="Result")
                    plot2 = gr.Plot(label="Histograms and spectra")
                    txt2 = gr.Textbox(label="Statistics", lines=8)
            btn2.click(run_op, [img2, op, g2, lo, hi, k2, border, kind, d02, nbw, gl2, gh2], [out2, plot2, txt2])
    return demo


if __name__ == "__main__":
    build().launch(server_name="127.0.0.1", server_port=int(os.environ.get("PORT", 7860)))
