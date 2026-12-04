"""
paired_comparison.py — comparing-maps v0.4.8

WHAT IT DOES
  1. Paired comparison between products. All products were read at the SAME reference points, so
     the difference between two products is estimated point by point (hit of A minus hit of B) on
     the points scored for both. This is much more precise than comparing two separate estimates,
     whose errors are correlated. For each supercarta and each pair of multi-class products:
       - B2 (level 1) overall accuracy: difference, SE, 95 % confidence interval, two-sided p-value,
         and Holm-adjusted p-value (within supercarta, over the 10 pairs);
       - B4 producer's accuracy per class of interest: difference of the lower bounds and of the
         upper bounds, each with SE and 95 % CI;
       - counts of discordant points (A right and B wrong, and the reverse), level 1.
  2. Level-2 cross-tabulation with class names: for each product, supercarta and reference class
     (Forest, Savanna = 4, Grassland = 12, Pasture, Cropland, Other), the weighted share of the
     reference points falling in each native product class.

  Same rules as scripts/accuracy.py (it imports its functions): frozen crosswalk (docs/02 v0.3.6),
  D08 (B4 bounds), D09 (no data), D10 (overall accuracy only under B2), main scenario only.
  MapBiomas collection 11 excludes "Treinamento" points; in pairs with MapBiomas the other product
  is therefore assessed on the same reduced set, so its figures differ slightly from accuracy.py.

ESTIMATOR
  Difference = ratio estimator of sum(w * (hitA - hitB) * dom) / sum(w * dom), stratified by slope
  class within the supercarta; variance from the linearised residuals (as in accuracy.py).
  95 % CI = d ± 1.96 SE (normal approximation; poor when n < 30 or when discordant points are few).

USAGE
  python -I scripts/paired_comparison.py --points data/derived/points_pilot_2020.csv \
      --extraction results/point_extraction --matrix crosswalk/relation_matrix_v0.3.6.csv \
      --crosswalk-doc docs/02_legend_crosswalk.md --out results/accuracy

OUTPUTS (in --out)
  paired_b2_overall.csv, paired_b4_producer.csv, crosstab_review.csv,
  paired_run_metadata.json (inputs with sha256, versions, run time).

WHAT CAN BREAK, AND HOW YOU WOULD NOTICE
  - scripts/accuracy.py must be in the same folder; otherwise an ImportError at the start.
  - A native product value without a name in CLASS_NAMES appears as "value N" in
    crosstab_review.csv (no error).
  - p-values and CIs assume a normal sampling distribution; with very few discordant points they are
    unreliable: check the columns n_a_only and n_b_only.
"""
import argparse
import itertools
import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

# accuracy.py holds the frozen rules; import it from the folder of this script.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import accuracy as A  # noqa: E402

SCRIPT_ID = "scripts/paired_comparison.py v0.4.8"
Z95 = 1.959964

# Reference classes for the cross-tabulation: savanna (4) and grassland (12) kept apart.
REF_REVIEW = {"Forest": {3, 6}, "Savanna (4)": {4}, "Grassland (12)": {12}, "Pasture (15)": {15},
              "Cropland": {19, 20, 36}}

# Names of native product classes (from each product's legend, docs/01).
CLASS_NAMES = {
    "MapBiomas_col11": {3: "Forest formation", 4: "Savanna formation", 5: "Mangrove",
                        6: "Floodable forest", 9: "Forest plantation", 11: "Wetland",
                        12: "Grassland", 15: "Pasture", 20: "Sugar cane", 21: "Mosaic of uses",
                        23: "Beach/dune", 24: "Urban", 25: "Other non-vegetated",
                        29: "Rocky outcrop", 30: "Mining", 33: "River, lake, ocean",
                        35: "Palm oil", 39: "Soybean", 40: "Rice", 41: "Other temporary crops",
                        46: "Coffee", 47: "Citrus", 48: "Other perennial crops", 62: "Cotton"},
    "Esri_IO": {1: "Water", 2: "Trees", 4: "Flooded vegetation", 5: "Crops", 7: "Built area",
                8: "Bare ground", 9: "Snow/ice", 10: "Clouds", 11: "Rangeland"},
    "DynamicWorld": {0: "water", 1: "trees", 2: "grass", 3: "flooded vegetation", 4: "crops",
                     5: "shrub and scrub", 6: "built", 7: "bare", 8: "snow and ice"},
    "WorldCover_v100": {10: "Tree cover", 20: "Shrubland", 30: "Grassland", 40: "Cropland",
                        50: "Built-up", 60: "Bare/sparse", 70: "Snow and ice", 80: "Water",
                        90: "Herbaceous wetland", 95: "Mangroves", 100: "Moss and lichen"},
    "GLC_FCS30D": {10: "Rainfed cropland", 11: "Herbaceous cover cropland",
                   12: "Tree or shrub cover cropland", 20: "Irrigated cropland",
                   51: "Open evergreen broadleaved forest", 52: "Closed evergreen broadleaved forest",
                   61: "Open deciduous broadleaved forest", 62: "Closed deciduous broadleaved forest",
                   71: "Open evergreen needle-leaved forest", 72: "Closed evergreen needle-leaved forest",
                   91: "Open mixed-leaf forest", 92: "Closed mixed-leaf forest", 120: "Shrubland",
                   121: "Evergreen shrubland", 122: "Deciduous shrubland", 130: "Grassland",
                   150: "Sparse vegetation", 181: "Swamp", 182: "Marsh", 183: "Flooded flat",
                   190: "Impervious surface", 200: "Bare areas", 210: "Water body"},
}


def scored(ex, pts, rel, product, sc):
    """Per-point frame of one product (main scenario): hits at level 1 and B4 bounds."""
    d = A.product_points(ex, pts, product, sc)
    d = d[d["scored"] == 1].copy()
    r = [A.relation(rel, product, a, b) for a, b in zip(d["REF_CODE"], d["v"])]
    d["hit_lo"] = pd.Series(r, index=d.index).isin(A.HIT_LOWER).astype(int)
    d["hit_up"] = pd.Series(r, index=d.index).isin(A.HIT_UPPER).astype(int)
    l1 = {v: k for k, vals in A.PRODUCT_L1[product].items() for v in vals}
    ref_l1 = {v: k for k, vals in A.REF_L1.items() for v in vals}
    d["hit_l1"] = (d["v"].map(l1).fillna("O") == d["REF_CODE"].map(ref_l1).fillna("O")).astype(int)
    return d[["TARGETID", "CARTA_2", "DECLIVIDAD", "w", "REF_CODE", "v",
              "hit_l1", "hit_lo", "hit_up"]]


def diff_stats(g, ya, yb, dom):
    """Difference of two hit columns over a domain, on the points of g (one supercarta)."""
    g = g.assign(dd=(g[ya] - g[yb]) * g[dom])
    est, se, n = A.ratio_estimate(g, "dd", dom)
    if n == 0 or se is None or np.isnan(est):
        return dict(n=n, diff=np.nan, se=np.nan, ci_low=np.nan, ci_high=np.nan, p=np.nan)
    p = math.erfc(abs(est / se) / math.sqrt(2)) if se > 0 else (1.0 if est == 0 else 0.0)
    return dict(n=n, diff=est, se=se, ci_low=est - Z95 * se, ci_high=est + Z95 * se, p=p)


def holm(pvals):
    """Holm step-down adjustment; NaN kept as NaN."""
    p = pd.Series(pvals, dtype=float)
    ok = p.dropna().sort_values()
    m, adj, running = len(ok), {}, 0.0
    for i, (idx, val) in enumerate(ok.items()):
        running = max(running, min(1.0, (m - i) * val))
        adj[idx] = running
    return [adj.get(i, np.nan) for i in p.index]


def main(a):
    rel = A.load_relations(a.matrix)
    pts = pd.read_csv(a.points)
    pts = pts[pts["REF_CODE"] != 27].copy()
    pts["w"] = pts["PESO_AMOS"].astype(float)
    ex, files = A.load_extraction(a.extraction)
    sc = A.build_scenarios()["main"]
    frames = {p: scored(ex, pts, rel, p, sc) for p in A.MULTICLASS}

    rows_b2, rows_b4 = [], []
    for pa, pb in itertools.combinations(A.MULTICLASS, 2):
        # Inner join: only the points scored for both products.
        m = frames[pa].merge(frames[pb][["TARGETID", "hit_l1", "hit_lo", "hit_up"]],
                             on="TARGETID", suffixes=("_a", "_b"))
        m["one"] = 1
        for carta, g in m.groupby("CARTA_2"):
            s = diff_stats(g, "hit_l1_a", "hit_l1_b", "one")
            rows_b2.append(dict(supercarta=carta, product_a=pa, product_b=pb, **s,
                                acc_a=A.ratio_estimate(g, "hit_l1_a", "one")[0],
                                acc_b=A.ratio_estimate(g, "hit_l1_b", "one")[0],
                                n_a_only=int(((g.hit_l1_a == 1) & (g.hit_l1_b == 0)).sum()),
                                n_b_only=int(((g.hit_l1_a == 0) & (g.hit_l1_b == 1)).sum())))
            for cls, codes in A.REF_L2.items():
                g2 = g.assign(dom=g["REF_CODE"].isin(codes).astype(int))
                lo = diff_stats(g2, "hit_lo_a", "hit_lo_b", "dom")
                up = diff_stats(g2, "hit_up_a", "hit_up_b", "dom")
                rows_b4.append(dict(supercarta=carta, ref_class=cls, product_a=pa, product_b=pb,
                                    n=lo["n"], low_n=int(lo["n"] < A.LOW_N),
                                    diff_lower=lo["diff"], se_lower=lo["se"],
                                    ci_lower_low=lo["ci_low"], ci_lower_high=lo["ci_high"],
                                    diff_upper=up["diff"], se_upper=up["se"],
                                    ci_upper_low=up["ci_low"], ci_upper_high=up["ci_high"]))
    b2 = pd.DataFrame(rows_b2)
    b2["p_holm"] = np.nan
    for carta, idx in b2.groupby("supercarta").groups.items():
        b2.loc[idx, "p_holm"] = holm(b2.loc[idx, "p"].tolist())
    b4 = pd.DataFrame(rows_b4)

    # ---- Level-2 cross-tabulation with names ----
    rows_ct = []
    for product, d in frames.items():
        names = CLASS_NAMES.get(product, {})
        ref = d["REF_CODE"].map({v: k for k, vals in REF_REVIEW.items() for v in vals}).fillna("Other")
        d = d.assign(ref_class=ref)
        for (carta, rc), g in d.groupby(["CARTA_2", "ref_class"]):
            tot = g["w"].sum()
            for v, gg in g.groupby("v"):
                rows_ct.append(dict(product=product, supercarta=carta, ref_class=rc,
                                    map_value=int(v), map_class=names.get(int(v), f"value {int(v)}"),
                                    n=len(gg), n_ref=len(g), weighted_share=gg["w"].sum() / tot))
    ct = pd.DataFrame(rows_ct)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for df, name in [(b2, "paired_b2_overall.csv"), (b4, "paired_b4_producer.csv"),
                     (ct, "crosstab_review.csv")]:
        df.round(4).to_csv(out / name, index=False)
    meta = {
        "script": SCRIPT_ID, "uses": A.SCRIPT_ID,
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
        "inputs_sha256": {Path(p).name: A.sha256(p) for p in [a.points, a.matrix, a.crosswalk_doc] + files},
        "scenario": "main",
        "notes": ["Reference bias: points interpreted with the MapBiomas legend and criteria; "
                  "differences involving MapBiomas favour it (README rule 4).",
                  "Holm adjustment within supercarta over the 10 pairs, B2 overall only."],
    }
    (out / "paired_run_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"pairs: {len(b2)} B2 rows, {len(b4)} B4 rows; crosstab rows: {len(ct)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ["--points", "--extraction", "--matrix", "--crosswalk-doc", "--out"]:
        p.add_argument(arg, required=True)
    main(p.parse_args())
