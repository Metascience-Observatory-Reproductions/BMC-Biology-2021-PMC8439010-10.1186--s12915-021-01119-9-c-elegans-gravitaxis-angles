"""Consistency checks on the angles in Additional file 2 that need no generator beyond the
one stream replay.py uses (the exact-search and rank-correlation checks below search the same
seed-5489 stream, and further positions of it, to show what does NOT match).

Run:  python checks.py
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.stats import rankdata

import replay

HERE = Path(__file__).resolve().parent
ROWS = list(csv.DictReader(open(HERE / "additional_file_2_theta.csv", newline="")))


def num(x):
    try:
        return float(x)
    except ValueError:
        return None


# every numeric angle cell, grouped as the workbook groups them (depth or time label)
GROUPS = defaultdict(list)
for r in ROWS:
    v = num(r["Theta"])
    if v is not None:
        col = "".join(ch for ch in r["cell"] if ch.isalpha())
        GROUPS[(r["sheet"], col, r["condition"], r["Depth Beneath the Surface"])].append((r["cell"], v))

CLAIMED = set()
for _, sheet, col, r0, r1, _, _ in replay.BLOCKS:
    CLAIMED.update((sheet, f"{col}{row}") for row in range(r0, r1 + 1))
for _, sheet, col, row, _, _ in replay.UNROUNDED:
    CLAIMED.add((sheet, f"{col}{row}"))


def grp(sheet, cond_start, depth, col=None):
    for (s, c, cond, d), v in GROUPS.items():
        if s == sheet and cond.startswith(cond_start) and d == depth and (col is None or c == col):
            return np.array([x for _, x in v])
    raise KeyError((sheet, cond_start, depth))


print("1. Group sizes against the Fig. 3 caption (caption N | sheet rows)")
for label, sheet, cond, items in [
    ("wild-type, Fig. 3A", "Fig.3a1", "wild-type", [("4 mm", 145), ("12 mm", 141), ("80 mm", 132)]),
    ("wild-type, Fig. 3A", "Fig. 3a2", "wild-type", [("140 mm", 122), ("200 mm", 124)]),
    ("heat-shocked, Fig. 3B", "Fig. 3b1", "Paralyzed", [("4 mm", 121), ("12 mm", 131), ("80 mm", 129)]),
    ("heat-shocked, Fig. 3B", "Fig.3b2", "Paralyzed", [("140 mm", 128), ("200 mm", 132)]),
]:
    for depth, n_cap in items:
        n_sheet = len(grp(sheet, cond, depth))
        print(f"   {label:22s} {sheet:9s} {depth:7s} caption N = {n_cap:3d} | sheet = {n_sheet:3d}"
              + ("" if n_cap == n_sheet else "   (differs)"))

print("\n2. Stream positions used by more than one sheet (replay.BLOCKS; positions 0-1274 of one stream)")
use = defaultdict(list)
for block, sheet, col, r0, r1, off, mp in replay.BLOCKS:
    for i in range(r1 - r0 + 1):
        use[off + i].append((sheet, col, mp))
multi = [k for k, v in use.items() if len({(s, c) for s, c, _ in v}) > 1]
print(f"   positions used: {len(use)} of 1275; used by 2 or more sheet columns: {len(multi)}")
by_pair = defaultdict(int)
for k in multi:
    by_pair[tuple(sorted({f'{s} col {c}' for s, c, _ in use[k]}))] += 1
for pair, n in sorted(by_pair.items(), key=lambda kv: -kv[1]):
    print(f"   {n:4d} positions shared by: {', '.join(pair)}")
# the same stream positions, labelled with what each sheet says the generated rows are
print("   what each sheet says the generated rows are (condition | depth or time labels | Date, Location cells):")
info = defaultdict(lambda: defaultdict(list))
for r in ROWS:
    info[(r["sheet"], "".join(ch for ch in r["cell"] if ch.isalpha()))][int("".join(ch for ch in r["cell"] if ch.isdigit()))] = r
for block, sheet, col, r0, r1, off, mp in replay.BLOCKS:
    rr = [info[(sheet, col)][row] for row in range(r0, r1 + 1)]
    depths = list(dict.fromkeys(r["Depth Beneath the Surface"] for r in rr))
    dates = list(dict.fromkeys(f"{r['Date']} {r['Location']}" for r in rr if r["Date"] and not r["Date"].isdigit()))
    print(f"   {block:11s} stream {off:4d}-{off + r1 - r0:4d}: {rr[0]['condition'][:36]} | {', '.join(depths)} | {'; '.join(dates) or '-'}")

print("\n3. Exact search of the unmatched angle cells against the stream (positions 0-19999)")
N = 20000
u = np.random.RandomState(5489).random_sample(N)
idx = {}
for name, a in (("180u", 180 * u), ("180-180u", 180 - 180 * u)):
    d = defaultdict(list)
    for p, v in enumerate(a):
        d[int(round(round(float(v), 1) * 10))].append(p)
    idx[name] = d


def run_cells(vals, name):
    """cells of vals lying in a run of >= 4 consecutive stream positions"""
    d = idx[name]
    cand = [set(d.get(int(round(v * 10)), ())) for v in vals]
    hit = set()
    for i in range(len(vals)):
        for p in cand[i]:
            if i > 0 and (p - 1) in cand[i - 1]:
                continue
            L = 0
            while i + L < len(vals) and (p + L) in cand[i + L]:
                L += 1
            if L >= 4:
                hit.update(range(i, i + L))
    return hit


n_groups = n_cells = n_hit = 0
unmatched_groups = []
for key, cells in GROUPS.items():
    rest = [(c, v) for c, v in cells if (key[0], c) not in CLAIMED]
    if not rest:
        continue
    vals = [v for _, v in rest]
    n_groups += 1
    n_cells += len(vals)
    n_hit += len(run_cells(vals, "180u") | run_cells(vals, "180-180u"))
    unmatched_groups.append((key, vals))
print(f"   {n_cells} angle cells in {n_groups} groups are outside the reproduced blocks; "
      f"cells in a run of 4+ consecutive stream values (either map): {n_hit}")

print("\n4. Rank-correlation search for a monotone transform of the stream (positions 0-29999)")
U = np.random.RandomState(5489).random_sample(30000)
from numpy.lib.stride_tricks import sliding_window_view


def best_rho(vals):
    v = np.array(vals, float)
    n = len(v)
    rv = rankdata(v)
    rv = (rv - rv.mean()) / rv.std()
    W = sliding_window_view(U, n)
    R = np.argsort(np.argsort(W, axis=1), axis=1).astype(float)
    R = (R - R.mean(1, keepdims=True)) / R.std(1, keepdims=True)
    c = R @ rv / n
    i = int(np.argmax(np.abs(c)))
    return i, float(c[i])


rhos = []
for key, vals in unmatched_groups:
    if len(vals) >= 30:
        i, c = best_rho(vals)
        rhos.append((abs(c) * np.sqrt(len(vals) - 1), abs(c), key, len(vals), i))
rhos.sort(reverse=True, key=lambda t: t[0])
z, rho, key, n, i = rhos[0]
print(f"   groups tested (30+ unmatched angles): {len(rhos)}. Best offset per group: largest |rho| = {max(r[1] for r in rhos):.2f}; "
      f"largest z = |rho|*sqrt(n-1) = {z:.1f} ({key[0]} {key[2][:24]} {key[3]}, n={n}). "
      f"Chance level for the best of {len(rhos)} x 30000 offsets is z of about {np.sqrt(2 * np.log(2 * 30000 * len(rhos))):.1f}; a monotone transform of the stream would give |rho| near 1")
for sheet, depth in [("Fig.3b2", "200 mm"), ("Fig. S13", "200 mm")]:
    for z, rho, k, n, i in rhos:
        if k[0] == sheet and k[3] == depth:
            print(f"   {sheet} {depth} (n={n}, {k[2][:30]}): best |rho| = {rho:.2f} at stream offset {i} (z = {z:.1f})")

print("\n5. The extra cell in Fig.3b2 (160 mm)")
r256 = [r for r in ROWS if r["sheet"] == "Fig.3b2" and r["cell"] in ("B256", "B257")]
for r in r256:
    print(f"   {r['cell']}: {r['Theta']}   (Date column: {r['Date'] or '-'})")
g = replay.stream()["u"]
print(f"   180*u[1015] = {float(g[1015])!r}; B256 is {float(r256[0]['Theta']) - g[1015]:.2e} from it, B257 is the same draw rounded to one decimal")
print(f"   160 mm group has {len(grp('Fig.3b2', 'Paralyzed', '160 mm'))} angle cells, "
      f"the Date column's cell for it reads {r256[1]['Date']}; distinct draws behind them: 133")

print("\n6. Shape of the reproduced angles (uniform in theta vs the isotropic law 0.5*sin(theta))")
iso = lambda t: (1 - np.cos(np.radians(t))) / 2
pool = np.array([float(f"{x:.1f}") for x in g])   # draws 0-1274 as printed
print(f"   pooled draws 0-1274 as printed (n = {len(pool)}): share in 60-120 deg = {np.mean((pool >= 60) & (pool <= 120)):.3f} "
      "(uniform in theta: 0.333; isotropic: 0.500)")
print(f"   KS vs uniform(0,180): p = {stats.kstest(pool, lambda t: t / 180).pvalue:.2f}; "
      f"vs isotropic cdf (1-cos)/2: p = {stats.kstest(pool, iso).pvalue:.1e}")
print("   per group (n, mean, share in 60-120, KS p vs uniform | vs isotropic):")
for (sheet, col, cond, depth), cells in GROUPS.items():
    v = np.array([x for _, x in cells])
    if sheet in ("Fig. 3b1", "Fig.3b2", "Fig. S13", "Fig. S14", "Fig. S29") or (sheet == "Fig.3a1" and depth in ("4 mm", "12 mm")) \
            or (sheet == "Fig. S25 (A)") or sheet in ("Fig. S28", "Fig. S30"):
        mark = "claimed" if all((sheet, c) in CLAIMED for c, _ in cells) else ("partly" if any((sheet, c) in CLAIMED for c, _ in cells) else "not matched")
        print(f"   {sheet:12s} {cond[:24]:24s} {depth:7s} n={len(v):3d} mean={v.mean():5.1f} in60-120={np.mean((v >= 60) & (v <= 120)):.2f} "
              f"p={stats.kstest(v, lambda t: t / 180).pvalue:.3f} | {stats.kstest(v, iso).pvalue:.1e}  [{mark}]")

print("\n7. Summaries in the text recomputed from the sheet (unmatched columns of Fig. S21 (A), Fig. S14)")
for label, sheet, col, n_t, mean_t, sd_t in [("ADD", "Fig. S21 (A)", "L", 70, 113, 53), ("M9DD", "Fig. S21 (A)", "Q", 84, 88, 56),
                                              ("AM9DD", "Fig. S21 (A)", "V", 77, 133, 47), ("unc-54", "Fig. S14", "G", 52, None, None)]:
    for (s, c, cond, d), cells in GROUPS.items():
        if s == sheet and c == col:
            v = np.array([x for _, x in cells])
            t = f"text: N = {n_t}" + (f", {mean_t} +- {sd_t}" if mean_t else "")
            print(f"   {label:7s} sheet: N = {len(v)}, mean {v.mean():.1f}, SD {v.std(ddof=1):.1f}   ({t})")
