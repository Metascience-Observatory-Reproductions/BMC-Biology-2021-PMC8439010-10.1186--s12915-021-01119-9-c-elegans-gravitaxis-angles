"""Regenerate the 'Theta' angles of Additional file 2 ("Raw Data") of the paper from one
seeded random stream, and compare them with the published values.

Paper: Chen, Ko, Chuang, Raizen & Bau, "Caenorhabditis elegans exhibits positive gravitaxis",
BMC Biology 19 (2021). https://doi.org/10.1186/s12915-021-01119-9

MATLAB's `rand` at startup (equivalently `rng('default')`) is the Mersenne Twister seeded with
5489; each double is built from two 32-bit outputs exactly as NumPy's legacy
`RandomState.random_sample` builds it. So `np.random.RandomState(5489).random_sample()` gives
the same doubles as MATLAB's `rand` in a fresh session. `replay.m` is the MATLAB/Octave version.

The recipe: one stream u(0), u(1), ... of 1275 draws; a published angle is 180*u(k) rounded to
one decimal (or 180 - 180*u(k) on two sheets). BLOCKS lists which sheet rows take which stream
positions. Published values are read from additional_file_2_theta.csv (a transcription of the
workbook, built by extract_csv.py).

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails to reproduce)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sci = lambda d: "0" if d == 0 else f"{d:.2e}"   # published minus generated

# (block, sheet, column, first row, last row, stream position of the first row, map)
# map "u": angle = 180*u ; map "inv": angle = 180 - 180*u
BLOCKS = [
    ("3b1",        "Fig. 3b1",     "B",   3, 764,    0, "u"),    # 4, 12, 40, 60, 80, 100 mm
    ("S11",        "Fig. S11",     "B",   3, 764,    0, "u"),    # same values as Fig. 3b1
    ("3b2-a",      "Fig.3b2",      "B",   3, 255,  762, "u"),    # 120 mm, 140 mm
    ("3b2-b",      "Fig.3b2",      "B", 257, 516, 1015, "u"),    # 160 mm (from row 257), 180 mm
    ("S13",        "Fig. S13",     "B",   3, 128,    0, "u"),    # 100 mm, sodium azide
    ("S14",        "Fig. S14",     "B",   3, 128,  252, "u"),    # 40 mm, heat-shocked
    ("S20-dop-2",  "Fig. S20 (A)", "G",   3, 127,    0, "inv"),  # 200 mm
    ("S20-n4547",  "Fig. S20 (A)", "V",   3, 129,  250, "inv"),  # 200 mm
    ("S25A-4mm-a", "Fig. S25 (A)", "B",   3, 122,    0, "u"),    # 4 mm, rows 3-122
    ("S25A-4mm-b", "Fig. S25 (A)", "B", 123, 127,  376, "u"),    # 4 mm, rows 123-127
    ("S25A-12mm",  "Fig. S25 (A)", "B", 128, 261,  242, "u"),    # 12 mm
    ("S29-420",    "Fig. S29",     "B",   3,  33,  677, "u"),    # 420 min
    ("S29-440",    "Fig. S29",     "B",  34,  57,  652, "u"),    # 440 min
    ("S29-460",    "Fig. S29",     "B",  58,  87,  709, "u"),    # 460 min
]
# One cell holds the unrounded draw 180*u(1015) = 102.784657108388 (Fig.3b2 B256), the row above
# the 160 mm block's first rounded value; it is compared to 12 significant digits.
UNROUNDED = [("3b2-unrounded", "Fig.3b2", "B", 256, 1015, "u")]

# --- the generating recipe ---------------------------------------------------------------
def stream():
    """The 1275 draws that every block below takes its positions from."""
    u = np.random.RandomState(5489).random_sample(1275)   # MATLAB: rng('default'); u = rand(1275,1)
    return {"u": 180 * u, "inv": 180 - 180 * u}           # MATLAB: 180*rand  /  180 - 180*rand


def published():
    """Transcribed workbook cells, keyed by (sheet, cell)."""
    return {(r["sheet"], r["cell"]): r
            for r in csv.DictReader(open(HERE / "additional_file_2_theta.csv", newline=""))}


# --- compare with the published workbook -------------------------------------------------
def main():
    angle, pub = stream(), published()
    out, per_block = [], {}

    def check(block, sheet, cell, k, mapname, rounded):
        r = pub[(sheet, cell)]
        p = float(r["Theta"])
        g = float(angle[mapname][k])
        ok = abs(float(f"{g:.1f}") - p) < 1e-9 if rounded else abs(g - p) < 1e-9
        b = per_block.setdefault(block, [0, 0])
        b[0] += ok
        b[1] += 1
        out.append({"block": block, "sheet": sheet, "cell": cell,
                    "Depth Beneath the Surface": r["Depth Beneath the Surface"], "stream_position": k,
                    "published": repr(p), "generated": repr(g), "diff": sci(p - g)})

    for block, sheet, col, r0, r1, off, mp in BLOCKS:
        for i, row in enumerate(range(r0, r1 + 1)):
            check(block, sheet, f"{col}{row}", off + i, mp, True)
    for block, sheet, col, row, k, mp in UNROUNDED:
        check(block, sheet, f"{col}{row}", k, mp, False)

    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)

    for block, (a, b) in per_block.items():
        print(f"{block:14s} {a} of {b} cells reproduced")
    ok_n = sum(a for a, _ in per_block.values())
    n_n = sum(b for _, b in per_block.values())
    print(f"\n{ok_n} of {n_n} published cells reproduced (angles at the printed one decimal; "
          "one cell unrounded to 12 digits).")
    return 0 if ok_n == n_n else 1


if __name__ == "__main__":
    sys.exit(main())
