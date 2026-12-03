"""
Select pilot supercartas (sampling strata of the MapBiomas validation points) by a
pre-defined rule: minimum number of reference points per target class in the pilot year.

Input   : MapBiomas validation points, vector version
          mapbiomas_85k_points_validation.shp (+ .dbf/.shx/.prj), dated 2023-08-30,
          distributed as mapbiomas_85k_points_validation.zip
          (zip sha256 ee7ce4e244be3255ddfbb7b96a7dc78389bfc10d44fff1c2d69599b2faacaddd).
Usage   : python -I scripts/select_supercartas.py <path/to/mapbiomas_85k_points_validation.shp> [out_dir]
          out_dir defaults to results/supercarta_selection
Env     : Python 3.13, pyshp 3.1.11, pandas 3.0.5 (see environment/requirements.txt). No network.
Outputs : supercarta_counts_<year>.csv  - points per supercarta and target class (all points,
                                          and the high-confidence subset COUNT=3 & BORDA=0)
          selection_<year>.csv          - the supercartas chosen by the rule, with their counts
          run_metadata.json             - input file hashes, versions, parameters, date

What can break, and how you would notice:
  - A different version of the points (e.g. the CSV, which has class NAMES instead of codes and
    different field names) -> KeyError on CLASS_<year>, or every class count = 0.
  - The rule parameters below are part of the pre-registered method (docs/03_sampling_design.md).
    Changing them after seeing comparison results must be logged in docs/04_decision_log.md.
"""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import shapefile  # pyshp

# ---------------------------------------------------------------------------
# Pre-registered parameters (docs/03_sampling_design.md, section 4)
# ---------------------------------------------------------------------------
YEAR = 2020

# Reference (MapBiomas validation point) codes grouped into the level-2 target classes.
# Codes 19 and 20 follow the OLD MapBiomas legend (19 = temporary crop, 20 = sugar cane).
# Floodable forest (6) is NOT counted as Forest here: it is an edited class whose agreement
# count is unreliable, and whether it belongs to Forest is still open in docs/02.
TARGET = {
    "forest": [3],
    "savanna": [4],
    "pasture": [15],
    "cropland": [19, 20, 36],
}
NOT_OBSERVED = 27  # excluded from all counts

# How many supercartas to pick in each biome, and which classes define the minimum.
RULES = {
    "CERRADO": {"n": 2, "classes": ["forest", "savanna", "pasture", "cropland"]},
    "AMAZÔNIA": {"n": 1, "classes": ["forest", "pasture"]},
}

# Supercartas added by an explicit decision, outside the rule (docs/04_decision_log.md, D05).
# They are flagged in the output as selected_by = "decision", never as "rule".
ADDED_BY_DECISION = {
    "SE-22-Y": "D05 (2026-12-03): added by M. Barroso for savanna coverage in western Bahia / MATOPIBA",
}


def sha256(path: Path) -> str:
    """Hash a file in chunks so large .dbf files do not need to fit in memory."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    shp = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results/supercarta_selection")
    out.mkdir(parents=True, exist_ok=True)

    # --- 1. Read only the fields needed, plus the point geometry --------------------------
    # LON/LAT attributes are swapped in this version, so coordinates come from the geometry.
    fields = ["TARGETID", "BIOMA_250K", "CARTA_2", "DECLIVIDAD",
              f"CLASS_{YEAR}", f"COUNT_{YEAR}", f"BORDA_{YEAR}"]
    reader = shapefile.Reader(str(shp), encoding="utf-8")
    rows = []
    for sr in reader.iterShapeRecords(fields=fields):
        rec = sr.record.as_dict()  # as_dict: pyshp returns fields in FILE order, not request order
        x, y = sr.shape.points[0]
        rec["x"], rec["y"] = x, y
        rows.append(rec)
    d = pd.DataFrame(rows)
    n_total = len(d)

    # --- 2. Translate reference codes into target classes ----------------------------------
    d = d[d[f"CLASS_{YEAR}"] != NOT_OBSERVED].copy()
    code_to_class = {c: k for k, codes in TARGET.items() for c in codes}
    d["target"] = d[f"CLASS_{YEAR}"].map(code_to_class).fillna("other")
    # High-confidence subset: all three interpreters agree and the point is not on an edge
    d["high_conf"] = (d[f"COUNT_{YEAR}"] == 3) & (d[f"BORDA_{YEAR}"] == 0)

    # --- 3. Supercarta biome = biome holding most of its points ----------------------------
    biome = (d.groupby("CARTA_2")["BIOMA_250K"]
               .agg(lambda s: s.value_counts().idxmax()).rename("biome"))
    share = (d.groupby("CARTA_2")["BIOMA_250K"]
               .agg(lambda s: s.value_counts(normalize=True).max()).rename("biome_share"))

    # --- 4. Count points per supercarta and class (all, and high-confidence) ---------------
    allc = d.pivot_table(index="CARTA_2", columns="target", values="TARGETID",
                         aggfunc="count", fill_value=0)
    hic = d[d.high_conf].pivot_table(index="CARTA_2", columns="target", values="TARGETID",
                                     aggfunc="count", fill_value=0).add_prefix("hc_")
    bbox = d.groupby("CARTA_2").agg(xmin=("x", "min"), xmax=("x", "max"),
                                     ymin=("y", "min"), ymax=("y", "max"),
                                     n_points=("TARGETID", "size"))
    t = pd.concat([biome, share, bbox, allc, hic], axis=1).fillna(0)
    for c in list(TARGET) + ["other"]:
        for col in (c, "hc_" + c):
            if col not in t:
                t[col] = 0
    t = t.reset_index().rename(columns={"index": "CARTA_2"})
    t.to_csv(out / f"supercarta_counts_{YEAR}.csv", index=False, float_format="%.4f")

    # --- 5. Apply the rule: rank by the smallest class count; tie-break by the total -------
    picks = []
    for b, rule in RULES.items():
        cand = t[t.biome == b].copy()
        cand["min_count"] = cand[rule["classes"]].min(axis=1)
        cand["sum_count"] = cand[rule["classes"]].sum(axis=1)
        cand = cand.sort_values(["min_count", "sum_count"], ascending=False)
        cand["rank"] = range(1, len(cand) + 1)
        cand["rule_classes"] = "+".join(rule["classes"])
        picks.append(cand.head(rule["n"] + 3))  # keep 3 runners-up for transparency
        print(f"\n{b}: {len(cand)} supercartas; top by min({', '.join(rule['classes'])})")
        print(cand.head(rule["n"] + 3)[["rank", "CARTA_2", "n_points", "biome_share", "min_count"]
                                        + list(TARGET) + ["hc_" + c for c in TARGET]]
              .to_string(index=False))
    sel = pd.concat(picks)
    # Rule picks; then any supercarta added by decision (taken from the full table if it is
    # not among the runners-up already listed)
    sel["selected_by"] = sel.apply(
        lambda r: "rule" if r["rank"] <= RULES[r["biome"]]["n"] else "", axis=1)
    for carta, why in ADDED_BY_DECISION.items():
        if carta not in set(sel.CARTA_2):
            sel = pd.concat([sel, t[t.CARTA_2 == carta]])
        sel.loc[sel.CARTA_2 == carta, "selected_by"] = "decision"
        sel.loc[sel.CARTA_2 == carta, "note"] = why
    sel["selected"] = sel.selected_by != ""
    sel.to_csv(out / f"selection_{YEAR}.csv", index=False, float_format="%.4f")

    # --- 6. Provenance --------------------------------------------------------------------
    meta = {
        "script": "scripts/select_supercartas.py",
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "pyshp": shapefile.__version__,
        "pandas": pd.__version__,
        "inputs": {p.name: sha256(p) for p in sorted(shp.parent.glob(shp.stem + ".*"))},
        "n_points_file": n_total,
        "n_points_used": int(len(d)),
        "year": YEAR,
        "target_codes": TARGET,
        "excluded_code": NOT_OBSERVED,
        "rules": RULES,
        "added_by_decision": ADDED_BY_DECISION,
    }
    (out / "run_metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print("\nSelected:", sel[sel.selected][["CARTA_2", "biome", "selected_by"]]
          .to_string(index=False))
    print(f"\nWrote {out}/")


if __name__ == "__main__":
    main()
