#!/usr/bin/env python3
"""score_vs_text: do high clean-face scores gather around the awarded text of PHerc0358? (section 4 of the README)

The rule was written on 28 December 2026, before the sheets were scored:
  - distance: from the seed of a sheet to the awarded area (seed_to_awarded_area_mm); "near" is 10 mm or less;
  - "high" is a score of 15% or more;
  - the score "points to the text" if near sheets are high at least 3 times as often as the rest AND shuffling the
    distances within bands of height gives a count of near high sheets at least as large as the real one less than
    once in 100;
  - it "does not" if they are high less than 1.5 times as often; in between, undecided.
The size of the height bands was not fixed, so several are printed. With the totals fixed, the shuffle has an exact
answer: the count of near high sheets is a sum of hypergeometric draws, one per band.

Everything after the verdict was looked at once the scores were in. It is description, not a test.

usage:  python code/score_vs_text.py [folder with the tables, default data/]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

UM, NEAR_MM, CUT = 9.362, 10.0, 15.0


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def compare(high, near):
    """share of high sheets near and in the rest, their ratio with a 95% interval, one-sided exact p"""
    a, n1, c, n2 = int((high & near).sum()), int(near.sum()), int((high & ~near).sum()), int((~near).sum())
    ratio = (a / n1) / (c / n2) if a and c else np.nan
    se = np.sqrt(1 / a - 1 / n1 + 1 / c - 1 / n2) if a and c else np.nan
    p = hypergeom.sf(a - 1, n1 + n2, a + c, n1)
    return a, n1, c, n2, ratio, ratio * np.exp(-1.959964 * se), ratio * np.exp(1.959964 * se), p


def line(label, high, near):
    a, n1, c, n2, r, lo, hi, p = compare(np.asarray(high, bool), np.asarray(near, bool))
    return f"  {label:<46}{a:>3} of {n1:<4}{c:>4} of {n2:<5}{r:6.2f}  ({lo:.2f} to {hi:.2f})   p = {p:.3f}"


def shuffle_p(high, near, z_mm, band_mm, origin=0.0):
    """P(near high sheets >= observed) when distances are shuffled within bands of height"""
    band = np.zeros(len(z_mm), int) if band_mm is None else np.floor((z_mm - origin) / band_mm).astype(int)
    dist = np.array([1.0])
    for b in np.unique(band):
        s = band == b
        n, k, m = int(s.sum()), int(high[s].sum()), int(near[s].sum())
        dist = np.convolve(dist, hypergeom(n, k, m).pmf(np.arange(min(k, m) + 1)))
    return float(dist[int((high & near).sum()):].sum())


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data"
    t = pd.read_csv(folder / "PHerc0358_blind_sheets.csv")
    n = t.clean_face_status.value_counts()
    print(f"blind sheets of PHerc0358: {len(t)} | scored {n['measured']} | incomplete render {n['incomplete render']} | "
          f"other size {n['other size']} | not scored (140 generations) {n['not scored']}")
    m = t[t.clean_face_status == "measured"].reset_index(drop=True)
    high, near = (m.largest_pct >= CUT).values, (m.seed_to_awarded_area_mm <= NEAR_MM).values
    z_mm = m.seed_z.values * UM / 1000

    print(f"\nTHE RULE: seed within {NEAR_MM:.0f} mm of the awarded area against the rest, sheets at {CUT:.0f}% or more")
    a, n1, c, n2, r, lo, hi, p = compare(high, near)
    print(f"  near: {a} of {n1} = {100 * a / n1:.1f}% (95% interval {wilson(a, n1)[0]:.1f} to {wilson(a, n1)[1]:.1f})")
    print(f"  rest: {c} of {n2} = {100 * c / n2:.1f}% ({wilson(c, n2)[0]:.1f} to {wilson(c, n2)[1]:.1f})")
    print(f"  ratio {r:.2f} (95% interval {lo:.2f} to {hi:.2f})")
    ps = {b: shuffle_p(high, near, z_mm, b) for b in (None, 5, 10, 15, 20, 30, 40)}
    print("  shuffling within bands of height: " + " | ".join(f"{'no bands' if b is None else f'{b} mm'} p = {v:.3f}" for b, v in ps.items()))
    for b in (5, 10, 20, 30):
        v = [shuffle_p(high, near, z_mm, b, o) for o in np.arange(10) * b / 10]
        print(f"    {b} mm bands, moving where they start: p from {min(v):.3f} to {max(v):.3f}")
    banded = [v for b, v in ps.items() if b is not None]
    if r < 1.5:
        verdict = "does not point to the text"
    elif r >= 3 and max(banded) < 0.01:
        verdict = "points to the text"
    elif r >= 3 and min(banded) < 0.01:
        verdict = "undecided: it depends on the size of the bands"
    else:
        verdict = "undecided"
    print(f"  VERDICT BY THE RULE: {verdict} (ratio {r:.2f}; smallest p with bands {min(banded):.3f})")

    print("\nOTHER WAYS TO COUNT (not in the rule)       near high   rest high    ratio  (95% interval)  one-sided exact p")
    print(line("as in the rule", high, near))
    s = ~m.scored_before.values
    print(line("without the 8 scored before the rule", high[s], near[s]))
    s = (m.seeding == "random").values
    print(line("random seeds only", high[s], near[s]))
    seed = m.seed_x.astype(int).astype(str) + "_" + m.seed_y.astype(int).astype(str) + "_" + m.seed_z.astype(int).astype(str)
    twice = seed[seed.duplicated(keep=False)]
    for keep in ("first", "last"):
        s = ~seed.loc[m.sheet.sort_values().index].duplicated(keep=keep).sort_index().values
        print(line(f"one sheet per seed, the {keep} one grown", high[s], near[s]))
    g = m[seed.isin(twice)].groupby(seed).largest_pct
    print(f"    {twice.nunique()} seeds were grown twice: their two scores differ by {(g.max() - g.min()).median():.2f} points at the median, "
          f"{(g.max() - g.min()).max():.2f} at most")
    u = t[t.clean_face_status.isin(["measured", "incomplete render"])]
    nu = (u.seed_to_awarded_area_mm <= NEAR_MM).values
    for label, fill in (("incomplete renders counted as low", False), ("incomplete renders counted as high", True)):
        print(line(label, np.where(u.largest_pct.isna(), fill, u.largest_pct >= CUT), nu))
    for cut in (10, 20, 25):
        print(line(f"high is {cut}% or more", m.largest_pct.values >= cut, near))
    for mm in (5, 15, 20):
        print(line(f"near is {mm} mm or less", high, m.seed_to_awarded_area_mm.values <= mm))
    zone = (z_mm >= 83.5) & (z_mm <= 101.8)              # the awarded area spans these heights along the scroll
    print(line("only seeds at the height of the awarded area", high[zone], near[zone]))
    print(line("that height (as near) against other heights", high, zone))

    c = pd.read_csv(folder / "PHerc0358_clean_face_sheets.csv")
    c["side"] = np.where(c.recto_pct >= CUT, "axis side", np.where(c.recto_pct.isna(), "side not defined", "only the back"))
    c["where"] = np.where(c.seed_to_awarded_area_mm <= NEAR_MM, "near", "rest")
    print("\nWHICH SIDE IS CLEAN, in the sheets at 15% or more")
    print(pd.crosstab(c["where"], c["side"]).reindex(columns=["axis side", "only the back", "side not defined"]).to_string())
    print(f"  places: {c.place.nunique()} in all, {c[c['where'] == 'near'].place.nunique()} hold the near sheets")
    print(f"  largest share of the awarded area within 16 voxels of one of them: {t[t.largest_pct >= CUT].within_16_vox_pct.max():.3f}%")
    under = c[c.awarded_area_under_sheet_pct >= 1]
    print("  sheets that pass over or under at least 1% of the awarded area (offset in voxels, + is away from the scroll axis):")
    print(under[["sheet", "largest_pct", "side", "awarded_area_under_sheet_pct", "offset_from_text_vox"]].to_string(index=False))

    print("\nBY DISTANCE FROM THE SEED TO THE AWARDED AREA")
    edges = [0, 5, 10, 20, 30, 45, 60, 100]
    band = pd.cut(m.seed_to_awarded_area_mm, edges, include_lowest=True, labels=[f"{a} to {b} mm" for a, b in zip(edges[:-1], edges[1:])])
    side = m.sheet.map(c.set_index("sheet").side)
    print(pd.DataFrame({"sheets": band.value_counts(sort=False), "15% or more": pd.Series(high).groupby(band, observed=False).sum(),
                        "axis side": (side == "axis side").groupby(band, observed=False).sum(),
                        "only the back": (side == "only the back").groupby(band, observed=False).sum()}).to_string())


if __name__ == "__main__":
    main()
