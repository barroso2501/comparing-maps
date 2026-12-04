"""
summarize_gee_inspection.py — comparing-maps v0.3.5

Reads the two CSV files exported by scripts/gee_inspect_assets.js and writes a short summary used in
docs/01 and docs/02:
  - distinct pixel values per product (all supercartas together) and per supercarta;
  - share of the 300 m samples with NO DATA per product and supercarta (expected samples per
    supercarta = the largest total found for any product in that supercarta);
  - grid (CRS, pixel size, origin) per product, and the offset of each 30 m grid relative to the
    MapBiomas collection 11 grid, in pixels.
It computes nothing about the reference points and no accuracy (method rule 1).

Usage:
    python -I scripts/summarize_gee_inspection.py results/gee_inspection
Outputs (in the same folder): summary_values.csv, summary_nodata.csv, summary_grids.csv,
run_metadata.json (input names and sha256, Python version, run time).
"""
import csv
import hashlib
import json
import platform
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def sha256(path):
    """sha256 of a file, to record which inputs produced the summary."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(folder):
    folder = Path(folder)
    values_csv = folder / "inspect_values_2020.csv"
    meta_csv = folder / "inspect_metadata_2020.csv"

    # 1. Read the pixel-value inventory: product -> value -> supercarta -> count.
    counts = defaultdict(lambda: defaultdict(dict))
    with open(values_csv, newline="") as f:
        for row in csv.DictReader(f):
            counts[row["product"]][int(float(row["value"]))][row["supercarta"]] = int(float(row["count_pixels"]))
    supercartas = sorted({sc for p in counts.values() for v in p.values() for sc in v})

    # 2. Distinct values, one line per product and value, with counts per supercarta.
    with open(folder / "summary_values.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product", "value"] + supercartas)
        for product in sorted(counts):
            for value in sorted(counts[product]):
                w.writerow([product, value] + [counts[product][value].get(sc, 0) for sc in supercartas])

    # 3. No-data share: samples a product did not return, relative to the fullest product.
    totals = {p: {sc: sum(v.get(sc, 0) for v in counts[p].values()) for sc in supercartas} for p in counts}
    expected = {sc: max(totals[p][sc] for p in totals) for sc in supercartas}
    with open(folder / "summary_nodata.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product", "supercarta", "samples_with_data", "samples_expected", "share_no_data"])
        for p in sorted(totals):
            for sc in supercartas:
                n, e = totals[p][sc], expected[sc]
                w.writerow([p, sc, n, e, round(1 - n / e, 4)])

    # 4. Grids: read pixel size and origin from the WKT transform; offset of 30 m grids vs MapBiomas.
    def parse(t):
        g = dict(re.findall(r'"elt_(\d_\d)",\s*([-0-9.eE]+)', t))
        return float(g["0_0"]), float(g["0_2"]), float(g["1_2"])

    grids = {}
    with open(meta_csv, newline="") as f:
        for row in csv.DictReader(f):
            if row["crs_transform"] and row["crs_transform"] != "NO IMAGES":
                px, x0, y0 = parse(row["crs_transform"])
                grids[(row["product"], row["supercarta"])] = (row["crs"], px, x0, y0)
    ref = next(v for k, v in grids.items() if k[0] == "MapBiomas_col11")
    with open(folder / "summary_grids.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product", "supercarta", "crs", "pixel_size", "origin_x", "origin_y",
                    "pixel_ratio_vs_col11", "offset_x_px_vs_col11", "offset_y_px_vs_col11"])
        for (p, sc), (crs, px, x0, y0) in sorted(grids.items()):
            if crs == ref[0]:   # same CRS (EPSG:4326): compare sizes and origins
                ratio = ref[1] / px
                ox, oy = (x0 - ref[2]) / px, (y0 - ref[3]) / px
                w.writerow([p, sc, crs, px, x0, y0, round(ratio, 6), round(ox, 4), round(oy, 4)])
            else:               # projected (UTM) grids cannot be nested in the geographic grid
                w.writerow([p, sc, crs, px, x0, y0, "", "", ""])

    # 5. Provenance.
    meta = {
        "script": "scripts/summarize_gee_inspection.py v0.3.5",
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "inputs": {p.name: sha256(p) for p in (values_csv, meta_csv)},
        "outputs": ["summary_values.csv", "summary_nodata.csv", "summary_grids.csv"],
    }
    (folder / "run_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/gee_inspection")
