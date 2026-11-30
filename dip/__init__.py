"""dip - Robust Image Enhancement and Restoration System.

Classical digital image processing only (no learned models).
Convention: every function takes and returns images as float64 arrays with
intensities in [0, 255] (grayscale, shape HxW) unless stated otherwise.
Functions marked "FROM SCRATCH" use only NumPy array arithmetic.
"""
from . import intensity, histogram, spatial, frequency, metrics, degrade, adjacency, io_utils, pipeline  # noqa: F401

__version__ = "1.0.0"
