"""Transcribe the angle columns of Additional file 2 ("Raw Data") of the paper into a CSV.

Reads sources/12915_2021_1119_MOESM2_ESM.xlsx with the standard library only (an .xlsx is a zip
of XML files) and writes additional_file_2_theta.csv: one row per non-empty row of every
"Theta" / "azimuthal angle" column block, keeping the sheet's own column names and blanks.
Cell text is copied exactly as stored in the workbook (no rounding), so a cell such as
102.784657108388 stays as it is.

Run:  python extract_csv.py     (only needed to rebuild the CSV; the CSV is committed)
"""

import csv
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "12915_2021_1119_MOESM2_ESM.xlsx"
OUT = HERE / "additional_file_2_theta.csv"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
ANGLE_HEADERS = {"theta", "azimuthal angle"}


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group()
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def col_letters(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def read_workbook(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    sheets = {}
    for s in wb.find("m:sheets", NS):
        rid = s.get("{%s}id" % NS["r"])
        name = s.get("name")
        t = target[rid].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        cells = {}
        for c in ET.fromstring(z.read(t)).iter("{%s}c" % NS["m"]):
            v = c.find("m:v", NS)
            if v is None or v.text is None:
                continue
            val = shared[int(v.text)] if c.get("t") == "s" else v.text
            ref = c.get("r")
            cells[(int(re.search(r"\d+", ref).group()), col_index(ref))] = (val, c.get("t") == "s")
        sheets[name] = cells
    return sheets


def main():
    sheets = read_workbook(XLSX)
    rows_out = []
    for name, cells in sheets.items():
        if not cells:
            continue
        max_row = max(r for r, _ in cells)
        for (r, c), (val, is_str) in sorted(cells.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            if r != 2 or not is_str or val.strip().lower() not in ANGLE_HEADERS:
                continue
            title = cells.get((1, c - 1), ("", True))[0]
            depth_header = cells[(2, c - 1)][0]
            for row in range(3, max_row + 1):
                depth = cells.get((row, c - 1), ("", True))[0]
                theta = cells.get((row, c), ("", True))[0]
                date = cells.get((row, c + 1), ("", True))[0]
                loc = cells.get((row, c + 2), ("", True))[0]
                if not (depth or theta):
                    continue
                rows_out.append({"sheet": name, "cell": f"{col_letters(c)}{row}", "condition": title,
                                 "depth_header": depth_header, "Depth Beneath the Surface": depth,
                                 "column": cells[(2, c)][0], "Theta": theta,
                                 "Date": date, "Location": loc})
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    print(f"{len(rows_out)} rows from {len({r['sheet'] for r in rows_out})} sheets -> {OUT.name}")


if __name__ == "__main__":
    sys.exit(main())
