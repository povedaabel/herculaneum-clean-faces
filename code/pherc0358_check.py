#!/usr/bin/env python3
"""pherc0358_check: how close does a sheet pass to the published PHerc0358 text, and does its ink map show it?

PHerc0358 has a published text surface (mesh X5c, The Greek Library Team) and the ink maps read on it.
That makes it a test bench for anyone's sheets: grow a sheet without looking, then ask
  1. coverage:  what share of the awarded area lies within d voxels of the sheet;
  2. agreement: how well the sheet's own ink map matches the published one, as a function of the
                distance between the two surfaces.

Get the reference first (code MIT, meshes and maps CC BY-NC 4.0):
  git clone https://github.com/l-pommeret/PHerc0358-first-letters

usage:
  # everything in the README, from the sheets in this repository
  python pherc0358_check.py --truth PHerc0358-first-letters --sheets meshes/PHerc0358 --maps maps --out data
  # one sheet of your own (tifxyz folder), with or without its ink map
  python pherc0358_check.py --truth PHerc0358-first-letters --sheet my_sheet.tifxyz [--map my_sheet.png]

A map is a uint8 image (255 x probability) with one pixel per voxel of the sheet: node (i, j) of a mesh with
step s is pixel (s*i, s*j). The step is 1 / scale of the sheet's meta.json (20 for our sheets). The program
stops if a map does not have the size that the mesh and its step need, instead of comparing the wrong places.
Distances are in voxels of 9.362 um, along the normal of the published surface.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from matplotlib.path import Path as Polygon
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

Image.MAX_IMAGE_PIXELS = None
UM = 9.362                                   # voxel size of volume 20250821151737
LATERAL = 3.0                                # largest sideways offset accepted when pairing points, voxels
LIMITS = (3, 6, 8, 16)
BINS = (0, 1.5, 3, 4.5, 6, 8, 10, 13, 16, 20, 25, 32, 45)
BLOCK_MM, DRAWS = 2.0, 2000                  # block bootstrap: 2 x 2 mm blocks of the published chart
MESH = "submissions/04_2026-11-13_X5c/PHerc0358_siteB_X5c.tifxyz"
MAPS = "submissions/04_2026-11-13_X5c/extra/regen/inputs/PHerc0358_X5c_reader_maps_whole_chart_uint8.npz"
ZONE = "reproduce/inputs/X5/PHerc0358_siteB_X5_signs_zone.json"


def read_mesh(folder):
    return np.stack([tifffile.imread(Path(folder) / f"{c}.tif").astype(np.float64) for c in "xyz"], -1)


def read_map(path):
    im = np.asarray(Image.open(path))
    if im.ndim != 2 or im.dtype != np.uint8:
        sys.exit(f"{path}: a map must be a one-channel uint8 image (255 x probability); this one is {im.dtype} {im.shape}")
    return im


def mesh_step(folder, m, image=None):
    """voxels (and pixels of the sheet's own image) between neighbouring nodes: 1 / scale of meta.json.
    Without meta.json it is taken from the image size, or from the spacing of the nodes."""
    meta = Path(folder) / "meta.json"
    scale = json.load(open(meta)).get("scale") if meta.exists() else None
    if scale:
        if abs(scale[0] - scale[1]) > 1e-9:
            sys.exit(f"{folder}: scale {scale} differs between the two directions of the mesh; not supported")
        step = int(round(1 / scale[0]))
    elif image is not None:
        step = int(round(image.shape[0] / m.shape[0]))
    else:
        v = m[..., 2] > 0
        step = int(round(np.median(np.linalg.norm(m[:, 1:] - m[:, :-1], axis=-1)[v[:, 1:] & v[:, :-1]])))
    if step < 1:
        sys.exit(f"{folder}: could not work out the step of the mesh")
    if image is not None:
        for name, size, nodes in (("high", image.shape[0], m.shape[0]), ("wide", image.shape[1], m.shape[1])):
            if not (nodes - 1) * step < size <= (nodes + 1) * step:
                sys.exit(f"{folder}: the map is {size} pixels {name}, but {nodes} nodes with a step of {step} need about "
                         f"{nodes * step}. A map has one pixel per voxel, with node (i, j) at pixel ({step}*i, {step}*j).")
    return step


def densify(m, k):
    """bilinear refinement, k points per node step; a point is valid when its four nodes are"""
    v = (m[..., 2] > 0).astype(float)
    h, w = v.shape
    y, x = np.meshgrid(np.arange((h - 1) * k + 1) / k, np.arange((w - 1) * k + 1) / k, indexing="ij")
    p = np.stack([nd.map_coordinates(m[..., c], [y, x], order=1) for c in range(3)], -1)
    i, j = np.minimum(y.astype(int), h - 2), np.minimum(x.astype(int), w - 2)
    return p, (v[i, j] * v[i + 1, j] * v[i, j + 1] * v[i + 1, j + 1]) > 0


def normals(m):
    v, n = m[..., 2] > 0, np.full(m.shape, np.nan)
    du, dv = m[1:-1, 2:] - m[1:-1, :-2], m[2:, 1:-1] - m[:-2, 1:-1]
    ok = v[1:-1, 1:-1] & v[1:-1, 2:] & v[1:-1, :-2] & v[2:, 1:-1] & v[:-2, 1:-1]
    c = np.cross(du, dv)
    c /= np.maximum(np.linalg.norm(c, axis=-1, keepdims=True), 1e-9)
    c[~ok] = np.nan
    n[1:-1, 1:-1] = c
    return n


class Truth:
    """published surface (one node every 4 voxels), its smoothed normals, awarded zone and Reader V3 maps"""

    def __init__(self, root):
        root = Path(root)
        m = read_mesh(root / MESH)
        n = normals(m)
        good = np.isfinite(n[..., 0])
        weight = nd.uniform_filter(good.astype(float), 9)
        s = np.stack([nd.uniform_filter(np.where(good, n[..., c], 0), 9) for c in range(3)], -1)
        s /= np.maximum(np.linalg.norm(s, axis=-1, keepdims=True), 1e-9)
        keep = good & (weight > 0)
        self.i, self.j = np.nonzero(keep)
        self.p, self.n = m[keep], s[keep]
        zone = json.load(open(root / ZONE))["zone"]["vertices_yx"]
        self.zone = Polygon(np.array(zone, float)[:, ::-1]).contains_points(np.c_[self.j * 4, self.i * 4])
        q = np.load(root / MAPS)
        self.raw, self.valid = q["rv3_op00_reverse"], q["valid"]
        self.read = nd.uniform_filter(self.raw.astype(float), 5)
        self.tree = cKDTree(self.p)


def coverage(sheet, t, step=20):
    """distance along the normal from every node of the published surface to the sheet (inf if not covered)"""
    p, ok = densify(sheet, max(1, round(step / 4)))        # one point every 4 voxels or so
    q = p[ok]
    d, k = cKDTree(q).query(t.p, distance_upper_bound=60)
    out, hit = np.full(len(t.p), np.inf), np.isfinite(d)
    e = q[k[hit]] - t.p[hit]
    along = (e * t.n[hit]).sum(1)
    side = np.sqrt(np.maximum((e ** 2).sum(1) - along ** 2, 0))
    out[hit] = np.where(side <= LATERAL, np.abs(along), np.inf)
    return out


def corr(s):
    n, a, b, aa, bb, ab = s
    return (ab / n - a * b / n ** 2) / np.sqrt((aa / n - (a / n) ** 2) * (bb / n - (b / n) ** 2))


def agreement(sheet, reading, t, step=20, seed=0):
    """Pearson r between the sheet's ink map and the published one, by distance between the surfaces.
    step: pixels of the map between neighbouring nodes, from mesh_step(), which has checked the size of the map"""
    fine = max(1, round(step / 4))                         # one point every 4 voxels or so
    p, ok = densify(sheet, fine)
    ys = np.rint(np.arange(p.shape[0]) * step / fine).astype(int)
    xs = np.rint(np.arange(p.shape[1]) * step / fine).astype(int)
    cell_mm2 = (step / fine * UM / 1000) ** 2              # area that one point stands for

    def sample(im):
        im = nd.uniform_filter(im.astype(float), 5)
        return im[ys][:, xs][ok]

    a = sample(reading)
    q = p[ok]
    d, k = t.tree.query(q, distance_upper_bound=60)
    hit = np.isfinite(d)
    e = q[hit] - t.p[k[hit]]
    along = (e * t.n[k[hit]]).sum(1)
    side = np.sqrt(np.maximum((e ** 2).sum(1) - along ** 2, 0))
    y, x = t.i[k[hit]] * 4, t.j[k[hit]] * 4
    use = (side <= LATERAL) & (y < t.read.shape[0]) & (x < t.read.shape[1])
    y, x, dist = y[use], x[use], np.abs(along[use])
    a, b = a[hit][use], t.read[y, x]
    size = BLOCK_MM * 1000 / UM
    block = (y // size).astype(int) * 10000 + (x // size).astype(int)
    rng, rows = np.random.default_rng(seed), []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        s = (dist >= lo) & (dist < hi)
        if s.sum() < 100:
            continue
        aa, bb = a[s], b[s]
        ids, inv = np.unique(block[s], return_inverse=True)
        sums = np.stack([np.bincount(inv, w) for w in (np.ones(len(aa)), aa, bb, aa * aa, bb * bb, aa * bb)])
        pick = rng.integers(0, len(ids), (DRAWS, len(ids)))
        with np.errstate(all="ignore"):
            draws = corr(sums[:, pick].sum(-1))
        rows.append(dict(distance_from_vox=lo, distance_to_vox=hi, distance_from_um=round(lo * UM), distance_to_um=round(hi * UM),
                         area_mm2=round(s.sum() * cell_mm2, 1), blocks_2mm=len(ids), r=corr(sums.sum(1)),
                         r_low95=np.nanpercentile(draws, 2.5), r_high95=np.nanpercentile(draws, 97.5),
                         marked_pct=100 * np.mean(aa > 127.5)))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--sheet")
    ap.add_argument("--map")
    ap.add_argument("--sheets", default="meshes/PHerc0358")
    ap.add_argument("--maps", default="maps")
    ap.add_argument("--out", default="data")
    o = ap.parse_args()
    t = Truth(o.truth)
    print(f"awarded zone: {t.zone.sum()} nodes, {t.zone.sum() * 16 * (UM / 1e4) ** 2:.2f} cm2")
    if o.sheet:
        m = read_mesh(o.sheet)
        im = read_map(o.map) if o.map else None
        step = mesh_step(o.sheet, m, im)
        print(f"sheet: {m.shape[0]} x {m.shape[1]} nodes, one every {step} voxels" + (f"; map {im.shape[0]} x {im.shape[1]} pixels" if o.map else ""))
        d = coverage(m, t, step)[t.zone]
        print("awarded area covered:", {f"within {k} voxels": f"{100 * np.mean(d <= k):.1f} %" for k in LIMITS})
        if o.map:
            print(agreement(m, im, t, step).round(3).to_string(index=False))
        return
    rows, best = [], {}
    for f in sorted(Path(o.sheets).glob("*/*.tifxyz")):
        m = read_mesh(f)
        d = coverage(m, t, mesh_step(f, m))[t.zone]
        g = f.parent.name                                   # blind / seeded
        if json.load(open(f / "meta.json"))["generations"] > 45 and g == "seeded":
            g = "seeded_long"
        best[g] = np.minimum(best.get(g, np.inf), d)
        rows.append(dict(sheet=f.name[:-7], group=g, **{f"within_{k}_vox_pct": round(100 * np.mean(d <= k), 3) for k in LIMITS}))
    for g, d in best.items():
        rows.append(dict(sheet="ALL TOGETHER", group=g, **{f"within_{k}_vox_pct": round(100 * np.mean(d <= k), 3) for k in LIMITS}))
    c = pd.DataFrame(rows)
    c.to_csv(Path(o.out) / "PHerc0358_coverage.csv", index=False)
    print(c[c.sheet == "ALL TOGETHER"].to_string(index=False))
    out = []
    for f in sorted(Path(o.sheets).glob("*/*.tifxyz")):
        m = Path(o.maps) / f"{f.name[:-7]}_reader_v3.png"
        if m.exists():
            mesh, im = read_mesh(f), read_map(m)
            r = agreement(mesh, im, t, mesh_step(f, mesh, im))
            r.insert(0, "generations", json.load(open(f / "meta.json"))["generations"])
            r.insert(0, "sheet", f.name[:-7])
            out.append(r)
    r = pd.concat(out)
    r.round(4).to_csv(Path(o.out) / "PHerc0358_agreement_by_distance.csv", index=False)
    g = r.groupby(["distance_from_vox", "distance_to_vox"])
    print(f"{len(out)} sheets read; median, lowest and highest sheet in each distance band")
    print(g.agg(r=("r", "median"), r_min=("r", "min"), r_max=("r", "max"), marked_pct=("marked_pct", "median"),
                marked_min=("marked_pct", "min"), marked_max=("marked_pct", "max")).round(2).to_string())
    a = np.asarray(Image.open(Path(o.maps) / "PHerc0358_X5c_reader_v3.png"))[:t.raw.shape[0], :t.raw.shape[1]]
    print(f"our reading of the published surface against the published map: r = {np.corrcoef(a[t.valid], t.raw[t.valid])[0, 1]:.3f}")


if __name__ == "__main__":
    main()
