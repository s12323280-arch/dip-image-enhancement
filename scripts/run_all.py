"""Reproduce every result of the project from the raw images, in order:
dataset -> tests -> analysis -> experiments 1-5 (-> report, only with --build-report).

    python scripts/run_all.py                  (about 17 minutes on a laptop)
    python scripts/run_all.py --build-report   (also writes report/generated/Technical_Report.docx)

The hand-edited report/Technical_Report.docx is never overwritten.
"""
import argparse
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
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--build-report", action="store_true",
                    help="also regenerate the report into report/generated/ (never report/Technical_Report.docx)")
    a = ap.parse_args()
    steps = STEPS + ([("build_report.py", HERE)] if a.build_report else [])
    for script, cwd in steps:
        t = time.time()
        print(f"=== {script}", flush=True)
        r = subprocess.run([sys.executable, script], cwd=cwd, stdout=subprocess.DEVNULL)
        if r.returncode:
            sys.exit(f"FAILED: {script}")
        print(f"    done in {time.time() - t:.1f} s", flush=True)
