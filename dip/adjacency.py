"""Pixel neighbourhoods, adjacency and connected components. FROM SCRATCH.

N4(p) = {(x+-1, y), (x, y+-1)}           4-neighbours
ND(p) = {(x+-1, y+-1)}                    diagonal neighbours
N8(p) = N4(p) U ND(p)                     8-neighbours
Two foreground pixels p, q are 4-adjacent if q in N4(p), 8-adjacent if q in N8(p).
A connected component is a maximal set of pixels linked by a path of adjacent
pixels. 8-adjacency merges diagonally-touching blobs that 4-adjacency keeps
separate, so  #components(8) <= #components(4).
"""
from collections import deque
import numpy as np

N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ND = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
N8 = N4 + ND


def neighbourhood(img, y, x, r=1):
    """Return the (2r+1)x(2r+1) neighbourhood values around (y, x) (replicate border)."""
    h, w = img.shape
    ys = np.clip(np.arange(y - r, y + r + 1), 0, h - 1)
    xs = np.clip(np.arange(x - r, x + r + 1), 0, w - 1)
    return img[np.ix_(ys, xs)]


def label_components(binary, connectivity=8):
    """Breadth-first-search labelling. Returns (labels, count)."""
    offs = N8 if connectivity == 8 else N4
    b = np.asarray(binary, dtype=bool)
    h, w = b.shape
    labels = np.zeros((h, w), dtype=np.int32)
    cur = 0
    for y0 in range(h):
        for x0 in range(w):
            if b[y0, x0] and labels[y0, x0] == 0:
                cur += 1
                labels[y0, x0] = cur
                q = deque([(y0, x0)])
                while q:
                    y, x = q.popleft()
                    for dy, dx in offs:
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and b[yy, xx] and labels[yy, xx] == 0:
                            labels[yy, xx] = cur
                            q.append((yy, xx))
    return labels, cur


def isolated_impulses(img, low=0, high=255, connectivity=8):
    """Fraction of extreme-valued pixels (0 or 255) that have NO extreme-valued
    neighbour in the chosen neighbourhood - i.e. isolated impulse noise points,
    which is exactly the situation a 3x3 median filter removes."""
    ext = (img <= low) | (img >= high)
    offs = N8 if connectivity == 8 else N4
    h, w = img.shape
    p = np.pad(ext, 1)
    nb = np.zeros_like(ext)
    for dy, dx in offs:
        nb |= p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
    n = ext.sum()
    return float((ext & ~nb).sum() / n) if n else 0.0
