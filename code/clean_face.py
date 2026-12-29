#!/usr/bin/env python3
"""clean_face: does this surface sit on a continuous papyrus face? CT only, no ink model.

Input: the CT sampled on 24 parallel planes around a surface (1 plane per voxel, centred on the mesh),
as a uint8 array (24, H, W). That is what vc_render_tifxyz writes with 24 slices.

What it does, for each direction along the surface normal:
  1. smooth each plane 5x5 and keep one pixel in four;
  2. on every ray, keep sharp air-to-papyrus steps: two samples of air (< 92), then a crossing of 100,
     with some value < 65 before it and some value >= 115 after it;
  3. join crossings of neighbouring rays whose heights differ by less than 1.5 voxels;
  4. report the largest connected piece as a percentage of the sheet.

Two numbers describe that piece. `largest_pct` is the score used in the README and in every table: the
crossings of the piece, divided by the number of rays. A ray can meet the same piece at two heights (for
instance under a lifted flake) and then counts twice. `covered_pct` counts each ray once, so it is the share
of the sheet that the piece covers, and it is never larger. In the 31 renders we kept it is lower by 0.06
points at the median and by 0.77 at most; no sheet changes sides of the 15% line.

A large piece means one lamella with free air in front of it: a place where the surface can be located
without guessing. It says nothing about ink, and a low value does not mean "unreadable" (see the README).

The thresholds are for the masked uint8 volumes of the open data at 8.64 and 9.362 um. Do not reuse them
on other volumes without checking them on known surfaces first.

usage:
  python clean_face.py layers.npz            # first array in the file, shape (24, H, W)
  python clean_face.py folder_with_24_tifs/  # sorted by name
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

AIR, CROSS, LOW, HIGH, JOIN = 92, 100, 65, 115, 1.5


def _shrink(planes):
    """5x5 mean with zero border, sampled every 4 pixels."""
    n, h, w = planes.shape
    h, w = h // 4 * 4, w // 4 * 4
    out = np.empty((n, h // 4, w // 4), np.float32)
    for k in range(n):
        im = planes[k, :h, :w]
        tmp = np.zeros((h // 4, w + 4), np.uint16)
        rows = tmp[:, 2:-2]
        rows[:] = im[::4]
        rows[1:] += im[2:-2:4]
        rows[1:] += im[3:-1:4]
        rows += im[1::4]
        rows += im[2::4]
        a = tmp.astype(np.float32)
        a /= 5
        b = a[:, :w:4].astype(np.float64)
        for j in range(1, 5):
            b += a[:, j:j + w:4]
        out[k] = b / 5
    return out


def _one_side(u, sign, want_mask):
    v = u[::sign]
    n, h, w = v.shape
    a, b, c = v[:-2], v[1:-1], v[2:]
    z, y, x = np.where((a > 0) & (a < AIR) & (b > 0) & (b < AIR) & (c >= CROSS))
    lo = np.minimum(a[z, y, x], b[z, y, x])
    hi = c[z, y, x]
    for j in (1, 2):
        np.minimum(lo, v[np.maximum(z - j, 0), y, x], out=lo)
    for j in (3, 4, 5):
        np.maximum(hi, v[np.minimum(z + j, n - 1), y, x], out=hi)
    ok = (lo < LOW) & (hi >= HIGH)
    z, y, x = z[ok], y[ok], x[ok]
    m = len(z)
    res = dict(direction=sign, largest_pct=0.0, covered_pct=0.0, height_vox=None, pieces=0)
    if not m:
        return res
    r = b[z, y, x]
    height = z + 1 - (n - 1) / 2 + (CROSS - r) / (c[z, y, x] - r)
    index = np.full((n + 2, h, w), -1, np.int32)
    index[z + 2, y, x] = np.arange(m, dtype=np.int32)
    src, dst = [], []
    for dy, dx in ((1, 0), (0, 1)):
        i = np.flatnonzero((y + dy < h) & (x + dx < w))
        yy, xx, kk, hh = y[i] + dy, x[i] + dx, z[i] + 2, height[i]
        for d in range(-2, 3):
            nb = index[kk + d, yy, xx]
            good = (nb >= 0) & (np.abs(height[nb] - hh) < JOIN)
            src.append(i[good].astype(np.int32))
            dst.append(nb[good])
    p, q = np.concatenate(src), np.concatenate(dst)
    labels = connected_components(coo_matrix((np.ones(len(p), np.int8), (p, q)), shape=(m, m)), directed=False)[1]
    sizes = np.bincount(labels)
    k = int(sizes.argmax())
    mask = np.zeros((h, w), bool)
    mask[y[labels == k], x[labels == k]] = True
    res.update(largest_pct=100 * int(sizes[k]) / (h * w),          # crossings of the piece
               covered_pct=100 * int(mask.sum()) / (h * w),        # rays of the piece, each counted once
               height_vox=sign * float(np.median(height[labels == k])),
               pieces=int(np.count_nonzero(sizes >= 150)))
    if want_mask:
        hmap = np.full((h, w), np.nan, np.float32)
        hmap[y[labels == k], x[labels == k]] = sign * height[labels == k]
        res.update(mask=mask, height_map=hmap)
    return res


def clean_face(planes, want_mask=False):
    """planes: uint8 array (24, H, W). Returns both sides and the larger one."""
    planes = np.asarray(planes)
    if planes.ndim != 3 or planes.shape[0] != 24 or planes.dtype != np.uint8:
        raise ValueError("expected a uint8 array of shape (24, H, W)")
    u = _shrink(planes)
    sides = [_one_side(u, 1, want_mask), _one_side(u, -1, want_mask)]
    best = max(sides, key=lambda s: s["largest_pct"])
    return dict(largest_pct=best["largest_pct"], covered_pct=best["covered_pct"], direction=best["direction"],
                height_vox=best["height_vox"], plus_pct=sides[0]["largest_pct"], minus_pct=sides[1]["largest_pct"],
                sides=sides)


def _load(path):
    path = Path(path)
    if path.is_dir():
        import tifffile
        files = sorted(p for p in path.iterdir() if p.suffix.lower() in (".tif", ".tiff"))
        return np.stack([tifffile.imread(f) for f in files])
    data = np.load(path)
    return data[data.files[0]] if hasattr(data, "files") else data


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = clean_face(_load(sys.argv[1]))
    print(json.dumps({k: v for k, v in r.items() if k != "sides"}, indent=1))
