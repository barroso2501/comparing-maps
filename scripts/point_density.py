"""
Density of the MapBiomas validation points: how many points fall in an area of interest, and how
many there are per supercarta (sampling stratum) and per class. Produced the v0.1 figures quoted in
docs/03_sampling_design.md section 2 (e.g. ~94 km² per point).

Input   : CSV version of the points
          (mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv, sha256 starts e0ad3451ff3724ba)
Usage   : python -I scripts/point_density.py <csv> [area_km2] [year]
          area_km2 defaults to 500; year defaults to 2020
Env     : Python 3.13, pandas 3.0.5. No network.
Output  : text on the terminal.

What can break, and how you would notice: a different version of the file (column names, comma
decimal separator in PESO_AMOS) -> KeyError, or ValueError when converting the weight.
Note: this script reads the CSV, whose class labels are Portuguese NAMES; the vector version uses
codes and is read by select_supercartas.py.
"""
import sys

import pandas as pd

csv = sys.argv[1]
area = float(sys.argv[2]) if len(sys.argv) > 2 else 500.0
year = sys.argv[3] if len(sys.argv) > 3 else "2020"

d = pd.read_csv(csv, dtype=str)

# Area represented by each point: weight (in 30 m Landsat pixels) x 900 m², converted to km²
d["km2"] = d.PESO_AMOS.str.replace(",", ".").astype(float) * 900 / 1e6

print("km² per point (quantiles 5-95%):", d.km2.quantile([.05, .25, .5, .75, .95]).round(0).to_dict())
expected = area / d.km2
print(f"expected points in {area:.0f} km²: median {expected.median():.1f};",
      "p5-p95", expected.quantile([.05, .95]).round(1).to_dict())
print("km² per point (median) by biome:", d.groupby("BIOMA_250K").km2.median().round(0).to_dict())

# Supercartas are the geographic strata of the design: the scale at which estimates are supported
s = d.groupby("CARTA_2").agg(n=("km2", "size"), area_km2=("km2", "sum"))
print("supercartas: points", s.n.describe()[["min", "50%", "max"]].to_dict(),
      "| area km²", s.area_km2.describe()[["min", "50%", "max"]].round(0).to_dict())

# Points per class of interest, per supercarta, in the chosen year
# (median across supercartas, counting only the points of each biome)
classes = ["FORMAÇÃO FLORESTAL", "FORMAÇÃO SAVÂNICA", "PASTAGEM",
           "LAVOURA TEMPORÁRIA", "CANA", "LAVOURA PERENE"]
for biome, g in d.groupby("BIOMA_250K"):
    t = g.groupby("CARTA_2")["CLASS_" + year].value_counts().unstack(fill_value=0)
    med = {c: float(t[c].median()) if c in t else 0.0 for c in classes}
    print(f"{biome} ({year}), median points per supercarta:", med)
