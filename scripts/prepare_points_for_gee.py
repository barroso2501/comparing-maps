"""
prepare_points_for_gee.py — comparing-maps v0.4.1

WHAT IT DOES
  Takes the MapBiomas validation points (CSV version, decision D06), keeps only the points of the
  four pilot supercartas (decision D05) and the columns needed for the 2020 analysis, adds the
  MapBiomas class code of the 2020 reference label, and writes a small CSV ready to be uploaded to
  Google Earth Engine as a table asset. It does not touch any map product and computes no accuracy.

USAGE
  python -I scripts/prepare_points_for_gee.py <path to mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv> <output folder>
  Example:
  python -I scripts/prepare_points_for_gee.py data/mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv data/derived

OUTPUTS (in the output folder)
  points_pilot_2020.csv          one row per point (2,896 expected), with LON/LAT in decimal degrees
  points_pilot_2020_meta.json    input file name and sha256, output sha256, counts, run time, versions

WHAT CAN BREAK, AND HOW YOU WOULD NOTICE
  - A different version of the points (other file) gives a different input sha256 in the meta file
    and, most likely, different counts: compare with docs/03 §4 (726 / 655 / 734 / 781 points).
  - A class name not in the table below stops the script with "Unknown class name(s)".
"""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

YEAR = 2020
SUPERCARTAS = ["SE-22-V", "SD-21-Z", "SD-23-V", "SC-20-Z"]   # names as in the CSV (D05, D06)

# Name (as written in the CSV, upper case) -> MapBiomas code, from the KB table (fact sheet 11 §4).
# Codes 19 and 20 follow the OLD legend (19 temporary crop, 20 sugar cane), as in the reference.
NAME_TO_CODE = {
    "FORMAÇÃO FLORESTAL": 3, "FLORESTA INUNDÁVEL": 6, "FORMAÇÃO SAVÂNICA": 4, "MANGUE": 5,
    "FORMAÇÃO CAMPESTRE": 12, "CAMPO ALAGADO E ÁREA PANTANOSA": 11, "RESTINGA HERBÁCEA": 50,
    "AFLORAMENTO ROCHOSO": 29, "OUTRA FORMAÇÃO NÃO FLORESTAL": 13, "PASTAGEM": 15,
    "LAVOURA TEMPORÁRIA": 19, "CANA": 20, "LAVOURA PERENE": 36, "FLORESTA PLANTADA": 9,
    "INFRAESTRUTURA URBANA": 24, "VEGETAÇÃO URBANA": 24, "MINERAÇÃO": 30, "PRAIA E DUNA": 23,
    "APICUM": 32, "OUTRA ÁREA NÃO VEGETADA": 25, "AQUICULTURA": 31, "RIO, LAGO E OCEANO": 33,
    "NÃO OBSERVADO": 27,
}

# Columns kept: identifier, coordinates, stratum and weights (for design-based estimates later),
# the 2020 label with its agreement and edge flags, and the flags discussed in docs/03.
KEEP = ["TARGETID", "LON", "LAT", "CARTA_2", "BIOMA_250K", "DECLIVIDAD", "PESO_AMOS", "PROB_AMOS_",
        f"CLASS_{YEAR}", f"COUNT_{YEAR}", f"BORDA_{YEAR}", "AMOSTRAS", "ID_REVISAO"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_float(series):
    """Numbers in the CSV may use a decimal comma (e.g. weights '108405,24')."""
    return series.str.replace(",", ".", regex=False).astype(float)


def main(src, out_dir):
    src, out_dir = Path(src), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Read everything as text, so that nothing is silently converted.
    d = pd.read_csv(src, dtype=str, encoding="utf-8")

    # 2. Keep the four supercartas and the needed columns.
    d = d[d["CARTA_2"].isin(SUPERCARTAS)][KEEP].copy()

    # 3. Numeric columns: coordinates and sampling weights / probabilities.
    for col in ["LON", "LAT", "PESO_AMOS", "PROB_AMOS_"]:
        d[col] = to_float(d[col])

    # 4. Reference class code for 2020 (stop if a name is not in the table).
    names = d[f"CLASS_{YEAR}"].str.strip().str.upper()
    unknown = sorted(set(names) - set(NAME_TO_CODE))
    if unknown:
        sys.exit(f"Unknown class name(s): {unknown}")
    d["REF_CODE"] = names.map(NAME_TO_CODE).astype(int)

    # 5. Flags used later: high confidence (3 agreeing votes, not on an edge) and "Treinamento".
    d["HIGH_CONF"] = ((d[f"COUNT_{YEAR}"] == "3") & (d[f"BORDA_{YEAR}"] == "0")).astype(int)
    d["TRAINING"] = d["AMOSTRAS"].eq("Treinamento").astype(int)

    # 6. Write the upload file (UTF-8, decimal points, no index column).
    out_csv = out_dir / f"points_pilot_{YEAR}.csv"
    d.to_csv(out_csv, index=False, encoding="utf-8")

    # 7. Provenance.
    meta = {
        "script": "scripts/prepare_points_for_gee.py v0.4.1",
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "input": {"file": src.name, "sha256": sha256(src)},
        "output": {"file": out_csv.name, "sha256": sha256(out_csv), "rows": int(len(d))},
        "points_per_supercarta": d["CARTA_2"].value_counts().sort_index().to_dict(),
        "points_per_ref_code": {int(k): int(v) for k, v in d["REF_CODE"].value_counts().sort_index().items()},
    }
    (out_dir / f"points_pilot_{YEAR}_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
