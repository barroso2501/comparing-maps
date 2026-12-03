"""
Select pilot supercartas (sampling strata of the MapBiomas validation points) by a
pre-defined rule: minimum number of reference points per target class in the pilot year.

Input   : MapBiomas validation points, CSV version (decision D06)
          mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv (internal date 2024-08-20)
          sha256 e0ad3451ff3724ba05843946cbe84823b22016c5a4380ab1ff9452b2748f3d35
Usage   : python -I scripts/select_supercartas.py <path/to/points.csv> [out_dir]
          out_dir defaults to results/supercarta_selection
Env     : Python 3.13, pandas 3.0.5 (see environment/requirements.txt). No network.
Outputs : supercarta_counts_<year>.csv  - points per supercarta and target class: all points,
                                          high-confidence subset (COUNT=3 & BORDA=0), and points
                                          flagged "Treinamento"
          selection_<year>.csv          - the supercartas chosen, with their counts
          run_metadata.json             - input hash, versions, parameters, date

Why the CSV and not the vector (.shp) version: in the vector version the supercarta names
(CARTA_2) do not match the location of the points (0 % agreement with the CSV names for the same
TARGETID; 0.3 % agreement with the IBGE/IMW sheet of the location), while the CSV names agree
with the location sheet for 93 % of the points. The CSV also carries the "Treinamento" flag.
See docs/04_decision_log.md (D06, F01).

What can break, and how you would notice:
  - A different version of the file (class names, column names, comma decimal separator)
    -> KeyError, or all class counts = 0.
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

# ---------------------------------------------------------------------------
# Pre-registered parameters (docs/03_sampling_design.md, section 4)
# ---------------------------------------------------------------------------
YEAR = 2020

# Reference class NAMES (CSV) grouped into the level-2 target classes. Floodable forest is NOT
# counted as forest for the selection (edited class with unreliable agreement; open in docs/02).
TARGET = {
    "forest": ["FORMAÇÃO FLORESTAL"],
    "savanna": ["FORMAÇÃO SAVÂNICA"],
    "pasture": ["PASTAGEM"],
    "cropland": ["LAVOURA TEMPORÁRIA", "CANA", "LAVOURA PERENE"],
}
NOT_OBSERVED = "NÃO OBSERVADO"  # excluded from all counts

# How many supercartas to pick in each biome, and which classes define the minimum
RULES = {
    "CERRADO": {"n": 2, "classes": ["forest", "savanna", "pasture", "cropland"]},
    "AMAZÔNIA": {"n": 1, "classes": ["forest", "pasture"]},
}

# Supercartas added by an explicit decision, outside the rule (D05). Names as in the CSV.
ADDED_BY_DECISION = {
    "SD-23-V": "D05 (2026-12-03): added by M. Barroso for savanna coverage (western Bahia / MATOPIBA)",
}


def sha256(path: Path) -> str:
    """Hash a file in chunks so large files do not need to fit in memory."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pivot(df: pd.DataFrame, prefix: str = "") -> pd.DataFrame:
    """Count points per supercarta (rows) and target class (columns)."""
    t = df.pivot_table(index="CARTA_2", columns="target", values="TARGETID",
                       aggfunc="count", fill_value=0)
    return t.add_prefix(prefix)


def main() -> None:
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results/supercarta_selection")
    out.mkdir(parents=True, exist_ok=True)

    # --- 1. Read the points; coordinates use a comma as decimal separator -----------------
    d = pd.read_csv(src, dtype=str)
    n_total = len(d)
    d["x"] = d.LON.str.replace(",", ".").astype(float)
    d["y"] = d.LAT.str.replace(",", ".").astype(float)

    # --- 2. Translate reference class names into target classes ----------------------------
    d = d[d[f"CLASS_{YEAR}"] != NOT_OBSERVED].copy()
    name_to_class = {n: k for k, names in TARGET.items() for n in names}
    d["target"] = d[f"CLASS_{YEAR}"].map(name_to_class).fillna("other")
    # High-confidence subset: all three interpreters agree and the point is not on an edge
    d["high_conf"] = (d[f"COUNT_{YEAR}"] == "3") & (d[f"BORDA_{YEAR}"] == "0")
    # Points flagged "Treinamento" (meaning undocumented; possibly map training samples)
    d["training"] = d.AMOSTRAS.eq("Treinamento")

    # --- 3. Supercarta biome = biome holding most of its points (BIOMA_250K of the CSV) ----
    biome = (d.groupby("CARTA_2")["BIOMA_250K"]
               .agg(lambda s: s.value_counts().idxmax()).rename("biome"))
    share = (d.groupby("CARTA_2")["BIOMA_250K"]
               .agg(lambda s: s.value_counts(normalize=True).max()).rename("biome_share"))

    # --- 4. Counts: all points, high-confidence, "Treinamento" -----------------------------
    bbox = d.groupby("CARTA_2").agg(xmin=("x", "min"), xmax=("x", "max"),
                                     ymin=("y", "min"), ymax=("y", "max"),
                                     n_points=("TARGETID", "size"),
                                     n_training=("training", "sum"))
    t = pd.concat([biome, share, bbox, pivot(d), pivot(d[d.high_conf], "hc_"),
                   pivot(d[d.training], "tr_")], axis=1).fillna(0)
    for c in list(TARGET) + ["other"]:
        for col in (c, "hc_" + c, "tr_" + c):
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
                                        + list(TARGET) + ["n_training"]].to_string(index=False))
    sel = pd.concat(picks)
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
        "pandas": pd.__version__,
        "input": {src.name: sha256(src)},
        "n_points_file": n_total,
        "n_points_used": int(len(d)),
        "year": YEAR,
        "target_classes": TARGET,
        "excluded_class": NOT_OBSERVED,
        "rules": RULES,
        "added_by_decision": ADDED_BY_DECISION,
    }
    (out / "run_metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print("\nSelected:\n", sel[sel.selected][["CARTA_2", "biome", "selected_by"]]
          .to_string(index=False))
    print(f"\nWrote {out}/")


if __name__ == "__main__":
    main()
