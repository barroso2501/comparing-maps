# results/point_extraction/

Output of `scripts/gee_extract_points.js` (Earth Engine Code Editor): one row per reference point ×
product, raw values (−1 = no data). The no-data and out-of-legend rules (D09, `02` §4) are applied
later, by `scripts/accuracy.py`, not here.

`scripts/accuracy.py` reads every `extract_points_2020*.csv` in this folder; when a product × point
appears in more than one file, the row with the most recent `run_utc` is kept. A partial re-run
(e.g. one product) is therefore added as a new file, never edited into an old one.

## Files

| File | Run (`run_utc` in file) | Script | Products × points | sha256 |
|---|---|---|---|---|
| `extract_points_2020.csv` | 2026-12-04T17:47:29.943Z | `gee_extract_points.js` v0.4.4 | 9 × 2,896 (26,064 rows) | `6aa74ec7aff22688e9162d525ed95dfb0e22176cf3cabbcf8f2babe4cff6c0fd` |
| `extract_points_2020_Esri_fix.csv` | 2026-12-04T19:21:38.630Z | `gee_extract_points.js` v0.4.5 | Esri only, 1 × 2,896 | `0144e297978144c0497c364bf23d6e90df2229c2ba6e62ffe1099e3c3001d7fe` |

Run by M. Barroso in the Code Editor, export mode, and returned as a CSV on 2026-12-04. The ID of
the points asset is set in the script by the user and is not written in the CSV [L]; the asset
must be the upload of `data/derived/points_pilot_2020.csv` (sha256 in
`points_pilot_2020_meta.json`). The 2,896 `TARGETID` values in the file are those of that CSV [O].

## Checks of `extract_points_2020.csv` (2026-12-04) [O]

- All 9 products present (MapBiomas col. 11, MapBiomas 10 m col. 4, Esri, Dynamic World,
  WorldCover, GLC_FCS30D, GPW, JRC, GLAD), each with the 2,896 points once.
- Dynamic World: composite of 30–102 scenes per point (`n_scenes`); no point without scenes.
- No data (−1): GPW 495 (SC-20-Z 378, SD-21-Z 70, SE-22-V 37, SD-23-V 10); JRC 1,758 (the JRC values
  found are only 1 = forest and −1, so −1 holds all non-forest as well as any gap; D09 counts them
  as not forest); Esri 18
  (see below). No other product has no data.
- Values outside the legend: none (no Esri 3 or 6, no GLC_FCS30D 0).
- 3×3 majority ties (centre pixel used): Dynamic World 5, WorldCover 7, MapBiomas 10 m 8.

## Known problem: 18 Esri points (fixed in script v0.4.5; re-run added 2026-12-04)

18 Esri points (SD-23-V 10, SD-21-Z 4, SE-22-V 4) returned −1. Cause: points near a UTM zone edge
fall inside the footprint of two Esri tiles; v0.4.4 kept the first row, from the tile with no data
there. v0.4.5 keeps the row with data when one exists. Re-run with v0.4.5 by M. Barroso
(`extract_points_2020_Esri_fix.csv`), checked 2026-12-04 [O]: the 18 points now have values (12 ×
Rangeland, 3 × Crops, 3 × Trees) read from the neighbouring tile (21L, 22K, 23L); the other 2,878
points have the same value as in the first run; no −1 left. The accuracy script keeps the newer
Esri rows.
