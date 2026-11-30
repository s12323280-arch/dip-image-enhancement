"""Reproduce every result of the project from the raw images, in order:
dataset -> tests -> analysis -> experiments 1-5 -> report.

    python scripts/run_all.py            (about 7 minutes on a laptop)
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STEPS = [
    ("build_dataset.py", HERE),
    (os.path.join("..", "tests", "test_scratch.py"), HERE),
    ("run_analysis.py", HERE),
    ("exp1_intensity_vs_he.py", HERE),
    ("exp2_noise_filters.py", HERE),
    ("exp3_spatial_vs_frequency.py", HERE),
    ("exp4_processing_order.py", HERE),
    ("exp5_final_evaluation.py", HERE),
    ("build_report.py", HERE),
]

if __name__ == "__main__":
    for script, cwd in STEPS:
        t = time.time()
        print(f"=== {script}", flush=True)
        r = subprocess.run([sys.executable, script], cwd=cwd, stdout=subprocess.DEVNULL)
        if r.returncode:
            sys.exit(f"FAILED: {script}")
        print(f"    done in {time.time() - t:.1f} s", flush=True)
