"""
accuracy.py — comparing-maps v0.4.5

WHAT IT DOES
  Computes the accuracy of each product against the MapBiomas reference points of the four pilot
  supercartas, with the FROZEN crosswalk (docs/02, frozen 2026-12-04) and the decisions in docs/04:
    - B4 (main rule, D08): for each reference class of interest (Forest, Savanna, Pasture, Cropland),
      producer's accuracy as an interval [lower, upper]: relations "equivalent" and "contains" are
      hits in both bounds; "overlaps" is a miss in the lower bound and a hit in the upper bound;
      "disjoint" (or a cell not listed) is a miss. Also the share of each relation, and user's
      accuracy per native product class with the same bounds. Multi-class products only.
    - B2 (secondary table): the fixed level-1 grouping (F / N / C / O) of docs/02 §4; overall,
      producer's and user's accuracy.
    - Thematic products (GPW, JRC, GLAD): binary maps as in docs/02 §4 (thematic table).
    - Level-2 cross-tabulation: reference level-2 class × native product class (weighted).
  Estimates are design-based, per supercarta (docs/03 §5): strata = slope classes (DECLIVIDAD),
  weights = PESO_AMOS (constant within each supercarta × slope stratum). Proportions use the
  weighted ratio estimator; standard errors use the stratified ratio-estimator variance
  (Stehman 2014). For the variance only, a stratum left with fewer than 2 scored points is merged
  into the next lower slope class (the next higher one, for the lowest class). No finite-population correction (strata hold ~10^4–10^7 pixels).

  It does NOT compute an overall B4 accuracy: the frozen relation matrix lists only the cells of the
  four classes of interest, so "Other" × "Other" cells (e.g. water × water) are undefined (open
  decision D10 in docs/04: overall accuracy only under B2).

RULES APPLIED HERE (frozen in docs/02 §4, §7 and decision D09)
  - Value -1 = no data. JRC: no data = not forest. GPW: no data = "other" (0) in the main analysis;
    excluded in scenario s_gpw_excluded. Any other product: point not scored for that product.
  - Values outside the legend (Esri 3 and 6, GLC_FCS30D 0) are not scored.
  - 10 m products: 3×3 majority (column `value`); scenario s_centre uses the centre pixel.
  - MapBiomas collection 11: points flagged "Treinamento" are excluded in the main analysis
    (docs/03 §4); scenario s_mapbiomas_all_points keeps them.
  - MapBiomas 10 m collection 4 is not assessed (inspection only, not in D03).

SCENARIOS (pre-registered in docs/03 §5 and docs/02)
  main, s_high_conf (COUNT = 3 and BORDA = 0), s_centre, s_gpw_excluded, s_mapbiomas_all_points.
  Each sensitivity scenario is written only for the products it can change (s_centre: 10 m
  products; s_gpw_excluded: GPW; s_mapbiomas_all_points: MapBiomas collection 11).

USAGE
  python -I scripts/accuracy.py --points data/derived/points_pilot_2020.csv \
      --extraction results/point_extraction --matrix crosswalk/relation_matrix_v0.3.6.csv \
      --crosswalk-doc docs/02_legend_crosswalk.md --out results/accuracy
  All files `extract_points_2020*.csv` in the extraction folder are read; when the same product and
  point appear in more than one file, the row of the most recent run (run_utc) is kept.

OUTPUTS (in --out)
  b4_producer.csv, b4_user.csv, b2_level1.csv, thematic_binary.csv, crosstab_level2.csv,
  excluded_points.csv, run_metadata.json (inputs with sha256, versions, run time).

WHAT CAN BREAK, AND HOW YOU WOULD NOTICE
  - A relation value other than equivalent/contains/overlaps/disjoint in the matrix, or two
    different relations for the same cell, stops the script with a message naming the cell.
  - A product missing from the extraction files, or with fewer than 2,896 points, is reported in
    run_metadata.json ("extraction_rows"); its estimates are then based on fewer points.
  - Estimates with n < 10 points are reported but flagged (column `low_n`); read them as anecdotal.
"""
import argparse
import glob
import hashlib
import json
import platform
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPT_ID = "scripts/accuracy.py v0.4.5"

# ------------------------------------------------------------------------------------------------
# 1. Frozen definitions (docs/02 v0.3.6, frozen 2026-12-04)
# ------------------------------------------------------------------------------------------------

# Reference classes of interest (level 2) and level 1 groups, by MapBiomas code of the point label.
REF_L2 = {"Forest": {3, 6}, "Savanna": {4}, "Pasture": {15}, "Cropland": {19, 20, 36}}
REF_L1 = {"F": {3, 6}, "N": {4, 12, 15}, "C": {19, 20, 36}}          # everything else: O

# Product classes -> level 1 (docs/02 §4). Values not listed: O. Values in NOT_SCORED: excluded.
PRODUCT_L1 = {
    "MapBiomas_col11": {"F": {3, 6}, "N": {4, 12, 15},
                        "C": {20, 35, 39, 40, 41, 46, 47, 48, 62}},
    "Esri_IO": {"F": {2}, "N": {11}, "C": {5}},
    "DynamicWorld": {"F": {1}, "N": {2, 5}, "C": {4}},
    "WorldCover_v100": {"F": {10}, "N": {20, 30}, "C": {40}},
    # GLC_FCS30D open forests: F, as proposed in v0.2.1 §5.4 for the fixed grouping (B2).
    "GLC_FCS30D": {"F": {51, 52, 61, 62, 71, 72, 81, 82, 91, 92},
                   "N": {120, 121, 122, 130, 150, 152, 153}, "C": {10, 11, 12, 20}},
}
NOT_SCORED = {"Esri_IO": {3, 6}, "GLC_FCS30D": {0}}
MULTICLASS = list(PRODUCT_L1)
TEN_M = {"Esri_IO", "DynamicWorld", "WorldCover_v100", "JRC_GFC2020_V4"}

# Names of the products in the relation matrix CSV.
MATRIX_NAME = {"WorldCover_v100": "WorldCover_v100", "DynamicWorld": "DynamicWorld_V1",
               "Esri_IO": "Esri_IO_9class", "GLC_FCS30D": "GLC_FCS30D"}

HIT_LOWER = {"equivalent", "contains"}
HIT_UPPER = {"equivalent", "contains", "overlaps"}
RELATIONS = ["equivalent", "contains", "overlaps", "disjoint"]
NODATA = -1
LOW_N = 10


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------
# 2. Relation lookup: (product, reference code, product value) -> relation
# ------------------------------------------------------------------------------------------------

def parse_values(text):
    """'120;121;122' -> {120,121,122}; '51-92' -> 51..92; '>=5' and 'check' -> empty (not used)."""
    out = set()
    for part in str(text).split(";"):
        part = part.strip()
        if re.fullmatch(r"-?\d+", part):
            out.add(int(part))
        elif re.fullmatch(r"\d+-\d+", part):
            a, b = map(int, part.split("-"))
            out.update(range(a, b + 1))
    return out


def load_relations(matrix_csv):
    """Relations of the multi-class global products from the frozen matrix; MapBiomas from §5.4."""
    m = pd.read_csv(matrix_csv, dtype=str)
    rel = {}
    for _, r in m.iterrows():
        prod = next((k for k, v in MATRIX_NAME.items() if v == r["product"]), None)
        if prod is None:
            continue                                    # thematic / MapBiomas rows: handled below
        if r["relation"] not in RELATIONS:
            sys.exit(f"Relation '{r['relation']}' not allowed: {prod} ref {r['ref_code']} × {r['product_class']}")
        ref = int(re.match(r"\d+", r["ref_code"]).group())
        for v in parse_values(r["product_values"]):
            key = (prod, ref, v)
            if key in rel and rel[key] != r["relation"]:
                sys.exit(f"Two relations for {key}: {rel[key]} and {r['relation']}")
            rel[key] = r["relation"]
    return rel


def mapbiomas_relation(ref, v):
    """docs/02 §5.4: same legend -> equivalent on the diagonal; old-legend crop codes -> unions;
    21 Mosaic of Uses and 25 Other non-vegetated (fallow) -> overlaps; anything else disjoint."""
    if ref == 19 and v in {39, 40, 41, 62}:
        return "equivalent"
    if ref == 36 and v in {35, 46, 47, 48}:
        return "equivalent"
    if ref == v and ref not in {19, 36}:
        return "equivalent"
    if v == 21 and ref in {15, 19, 20, 36, 4, 12}:
        return "overlaps"
    if v == 25 and ref in {19, 20}:
        return "overlaps"
    return "disjoint"


def relation(rel, product, ref, v):
    if product == "MapBiomas_col11":
        return mapbiomas_relation(ref, v)
    return rel.get((product, ref, v), "disjoint")     # docs/02 §5.1 rule 5: not listed = disjoint


# ------------------------------------------------------------------------------------------------
# 3. Design-based ratio estimator (stratified by slope class within a supercarta)
# ------------------------------------------------------------------------------------------------

def ratio_estimate(df, y, x):
    """Estimate R = sum(w*y)/sum(w*x) and its standard error.
    df: points of ONE supercarta with columns w (weight), DECLIVIDAD (slope stratum), and the 0/1 columns y and x.
    Returns (estimate, se, n) where n = number of points with x = 1."""
    n = int(df[x].sum())
    if n == 0:
        return np.nan, np.nan, 0
    X = (df["w"] * df[x]).sum()
    R = (df["w"] * df[y]).sum() / X
    # Variance: strata with < 2 points merged into the next lower slope class (variance only).
    # Done here, on the points actually scored, because exclusions (no data, Treinamento,
    # high-confidence subset) can leave a stratum with a single point.
    strata = local_strata(df)
    var = 0.0
    for _, g in df.groupby(strata):
        nh = len(g)
        if nh < 2:
            continue                                  # only possible if the whole supercarta has 1 point
        Nh = g["w"].sum()                             # estimated stratum size
        d = g[y] - R * g[x]                           # linearised residual of the ratio
        var += Nh ** 2 * d.var(ddof=1) / nh           # finite population correction ignored (n << N)
    se = float(np.sqrt(var) / X)
    return float(R), se, n


def local_strata(df):
    """Slope strata of the points in df, with strata of < 2 points merged into the next lower
    class (into the next higher class for the lowest one). Used for the variance only."""
    st = df["DECLIVIDAD"].copy()
    order = sorted(st.unique())
    while len(order) > 1:
        sizes = st.value_counts()
        small = [s for s in order if sizes.get(s, 0) < 2]
        if not small:
            break
        s = small[-1]
        i = order.index(s)
        target = order[i - 1] if i > 0 else order[i + 1]
        st[st == s] = target
        order.remove(s)
    return st


# ------------------------------------------------------------------------------------------------
# 4. Main
# ------------------------------------------------------------------------------------------------

def load_extraction(folder):
    files = sorted(glob.glob(str(Path(folder) / "extract_points_2020*.csv")))
    if not files:
        sys.exit(f"No extract_points_2020*.csv in {folder}")
    ex = pd.concat([pd.read_csv(f).assign(source_file=Path(f).name) for f in files], ignore_index=True)
    # Same product and point in several files: keep the most recent run.
    ex = ex.sort_values("run_utc").drop_duplicates(["product", "TARGETID"], keep="last")
    return ex, files


def build_scenarios():
    return {
        "main": dict(high_conf=False, centre=False, gpw_exclude=False, mb_all=False),
        "s_high_conf": dict(high_conf=True, centre=False, gpw_exclude=False, mb_all=False),
        "s_centre": dict(high_conf=False, centre=True, gpw_exclude=False, mb_all=False),
        "s_gpw_excluded": dict(high_conf=False, centre=False, gpw_exclude=True, mb_all=False),
        "s_mapbiomas_all_points": dict(high_conf=False, centre=False, gpw_exclude=False, mb_all=True),
    }


def relevant(sc_name, product):
    """Each sensitivity scenario is reported only for the products it can change."""
    return {"s_centre": product in TEN_M,
            "s_gpw_excluded": product == "GPW_grassland",
            "s_mapbiomas_all_points": product == "MapBiomas_col11"}.get(sc_name, True)


def product_points(ex, pts, product, sc):
    """Points of one product with the value chosen by the scenario, and the scoring flag."""
    e = ex[ex["product"] == product][["TARGETID", "value", "value_centre"]]
    d = pts.merge(e, on="TARGETID", how="left")
    use_centre = sc["centre"] and product in TEN_M
    d["v"] = d["value_centre"] if use_centre else d["value"]
    d["missing_row"] = d["v"].isna()
    d["v"] = d["v"].fillna(NODATA).astype(int)
    d["scored"] = 1
    d["reason"] = ""
    # Rules for no data and out-of-legend values.
    if product == "JRC_GFC2020_V4":
        d.loc[d["v"] == NODATA, "v"] = 0                      # D09: no data = not forest
    elif product == "GPW_grassland":
        if sc["gpw_exclude"]:
            d.loc[d["v"] == NODATA, ["scored", "reason"]] = [0, "no data (GPW, sensitivity)"]
        else:
            d.loc[d["v"] == NODATA, "v"] = 0                  # D09: no data = other
    else:
        d.loc[d["v"] == NODATA, ["scored", "reason"]] = [0, "no data"]
    for bad in NOT_SCORED.get(product, set()):
        d.loc[d["v"] == bad, ["scored", "reason"]] = [0, f"value {bad} outside legend"]
    d.loc[d["missing_row"], ["scored", "reason"]] = [0, "no row in extraction"]
    if product == "MapBiomas_col11" and not sc["mb_all"]:
        d.loc[d["TRAINING"] == 1, ["scored", "reason"]] = [0, "Treinamento point (MapBiomas main)"]
    return d


def main(a):
    rel = load_relations(a.matrix)
    pts = pd.read_csv(a.points)
    pts = pts[pts["REF_CODE"] != 27].copy()                   # Not observed: excluded (docs/02 §2)
    pts["w"] = pts["PESO_AMOS"].astype(float)
    ex, files = load_extraction(a.extraction)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows_b4p, rows_b4u, rows_b2, rows_th, rows_ct, rows_ex = [], [], [], [], [], []

    for sc_name, sc in build_scenarios().items():
        base = pts[pts["HIGH_CONF"] == 1] if sc["high_conf"] else pts

        # ---- Multi-class products: B4 and B2 ----
        for product in MULTICLASS:
            if not relevant(sc_name, product):
                continue
            d = product_points(ex, base, product, sc)
            if sc_name == "main":
                for (carta, reason), g in d[d["scored"] == 0].groupby(["CARTA_2", "reason"]):
                    rows_ex.append(dict(product=product, supercarta=carta, reason=reason, n=len(g)))
            d = d[d["scored"] == 1].copy()
            d["rel"] = [relation(rel, product, r, v) for r, v in zip(d["REF_CODE"], d["v"])]
            d["hit_lo"] = d["rel"].isin(HIT_LOWER).astype(int)
            d["hit_up"] = d["rel"].isin(HIT_UPPER).astype(int)
            for r_ in RELATIONS:
                d["is_" + r_] = (d["rel"] == r_).astype(int)
            l1map = {v: k for k, vals in PRODUCT_L1[product].items() for v in vals}
            d["map_l1"] = d["v"].map(l1map).fillna("O")
            d["ref_l1"] = d["REF_CODE"].map({v: k for k, vals in REF_L1.items() for v in vals}).fillna("O")
            d["hit_l1"] = (d["map_l1"] == d["ref_l1"]).astype(int)
            d["one"] = 1

            for carta, g in d.groupby("CARTA_2"):
                # B4 producer's accuracy per reference class of interest
                for cls, codes in REF_L2.items():
                    g2 = g.assign(dom=g["REF_CODE"].isin(codes).astype(int))
                    for col in ["hit_lo", "hit_up"] + ["is_" + r_ for r_ in RELATIONS]:
                        g2[col + "_d"] = g2[col] * g2["dom"]
                    lo, lo_se, n = ratio_estimate(g2, "hit_lo_d", "dom")
                    up, up_se, _ = ratio_estimate(g2, "hit_up_d", "dom")
                    shares = {f"share_{r_}": ratio_estimate(g2, f"is_{r_}_d", "dom")[0] for r_ in RELATIONS}
                    rows_b4p.append(dict(scenario=sc_name, product=product, supercarta=carta,
                                         ref_class=cls, n=n, low_n=int(n < LOW_N),
                                         lower=lo, lower_se=lo_se, upper=up, upper_se=up_se, **shares))
                # B4 user's accuracy per native product class
                for v, _ in g.groupby("v"):
                    g2 = g.assign(dom=(g["v"] == v).astype(int))
                    g2["lo_d"], g2["up_d"] = g2["hit_lo"] * g2["dom"], g2["hit_up"] * g2["dom"]
                    lo, lo_se, n = ratio_estimate(g2, "lo_d", "dom")
                    up, up_se, _ = ratio_estimate(g2, "up_d", "dom")
                    rows_b4u.append(dict(scenario=sc_name, product=product, supercarta=carta,
                                         map_value=int(v), n=n, low_n=int(n < LOW_N),
                                         lower=lo, lower_se=lo_se, upper=up, upper_se=up_se))
                # B2 level 1: overall, producer's and user's accuracy
                oa, oa_se, n = ratio_estimate(g, "hit_l1", "one")
                rows_b2.append(dict(scenario=sc_name, product=product, supercarta=carta, metric="overall",
                                    level1_class="all", n=n, low_n=int(n < LOW_N), estimate=oa, se=oa_se))
                for cls in ["F", "N", "C", "O"]:
                    for metric, dom_col in [("producer", "ref_l1"), ("user", "map_l1")]:
                        g2 = g.assign(dom=(g[dom_col] == cls).astype(int))
                        g2["hd"] = g2["hit_l1"] * g2["dom"]
                        est, se, n = ratio_estimate(g2, "hd", "dom")
                        rows_b2.append(dict(scenario=sc_name, product=product, supercarta=carta,
                                            metric=metric, level1_class=cls, n=n, low_n=int(n < LOW_N),
                                            estimate=est, se=se))
                # Level-2 cross-tabulation (main scenario only): weighted share of the supercarta
                if sc_name == "main":
                    ref2 = g["REF_CODE"].map({v: k for k, vals in REF_L2.items() for v in vals}).fillna("Other")
                    tot = g["w"].sum()
                    for (r2, v), gg in g.assign(ref2=ref2).groupby(["ref2", "v"]):
                        rows_ct.append(dict(product=product, supercarta=carta, ref_level2=r2,
                                            map_value=int(v), n=len(gg), weighted_share=gg["w"].sum() / tot))

        # ---- Thematic products: binary maps (docs/02 §4) ----
        thematic = [
            ("GPW_grassland", "GPW cultivated grassland vs Pasture (15)", lambda v: v == 1, {15}),
            ("GPW_grassland", "GPW grassland (1 or 2) vs level-1 N", lambda v: v.isin([1, 2]), REF_L1["N"]),
            ("JRC_GFC2020_V4", "JRC forest vs level-1 F", lambda v: v == 1, REF_L1["F"]),
            ("GLAD_forest_height_2020", "GLAD height >= 5 m vs level-1 F", lambda v: v >= 5, REF_L1["F"]),
        ]
        for product, label, is_map, ref_codes in thematic:
            if not relevant(sc_name, product):
                continue
            d = product_points(ex, base, product, sc)
            if sc_name == "main" and label.startswith(("GPW cultivated", "JRC", "GLAD")):
                for (carta, reason), g in d[d["scored"] == 0].groupby(["CARTA_2", "reason"]):
                    rows_ex.append(dict(product=product, supercarta=carta, reason=reason, n=len(g)))
            d = d[d["scored"] == 1].copy()
            d["m"] = is_map(d["v"]).astype(int)
            d["r"] = d["REF_CODE"].isin(ref_codes).astype(int)
            d["hit"] = (d["m"] == d["r"]).astype(int)
            d["one"] = 1
            d["hit_r"], d["hit_m"] = d["hit"] * d["r"], d["hit"] * d["m"]
            for carta, g in d.groupby("CARTA_2"):
                for metric, y, x in [("overall", "hit", "one"), ("producer", "hit_r", "r"), ("user", "hit_m", "m")]:
                    est, se, n = ratio_estimate(g, y, x)
                    rows_th.append(dict(scenario=sc_name, product=product, comparison=label,
                                        supercarta=carta, metric=metric, n=n, low_n=int(n < LOW_N),
                                        estimate=est, se=se))

    # ---- Write outputs ----
    def write(rows, name):
        df = pd.DataFrame(rows)
        for c in df.columns:
            if df[c].dtype == float:
                df[c] = df[c].round(4)
        df.to_csv(out / name, index=False)

    write(rows_b4p, "b4_producer.csv")
    write(rows_b4u, "b4_user.csv")
    write(rows_b2, "b2_level1.csv")
    write(rows_th, "thematic_binary.csv")
    write(rows_ct, "crosstab_level2.csv")
    write(rows_ex, "excluded_points.csv")

    inputs = {Path(p).name: sha256(p) for p in [a.points, a.matrix, a.crosswalk_doc] + files}
    meta = {
        "script": SCRIPT_ID,
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
        "inputs_sha256": inputs,
        "extraction_rows": ex.groupby("product")["TARGETID"].nunique().to_dict(),
        "extraction_runs": sorted(ex["run_utc"].unique().tolist()),
        "points": int(len(pts)),
        "notes": ["Reference bias: the points were interpreted with the MapBiomas legend and criteria "
                  "(Landsat 30 m); MapBiomas figures are biased in its favour, and 30 m Landsat-based "
                  "products possibly too (docs/00 rule 4).",
                  "No overall B4 accuracy: Other x Other relations are not defined in the frozen matrix.",
                  "Per supercarta only: results describe the supercarta, not the biome (docs/03 §2)."],
    }
    (out / "run_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({k: meta[k] for k in ["run_utc", "extraction_rows", "points"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--points", required=True)
    p.add_argument("--extraction", required=True)
    p.add_argument("--matrix", required=True)
    p.add_argument("--crosswalk-doc", required=True)
    p.add_argument("--out", required=True)
    main(p.parse_args())
