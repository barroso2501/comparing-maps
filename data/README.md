# Input data

Data files are **not versioned** in this repository (size, and to avoid copies drifting from the
source). Place them in `data/` (ignored by git) and check the hashes.

## MapBiomas validation points

Source: https://brasil.mapbiomas.org/downloads/pontos-de-validacao/ (also Zenodo
10.5281/zenodo.5136666, an older 1985–2018 release). Licence CC BY 4.0. Citation: Parente, L. L.
et al. (2021). *Multi-decade land use and land cover samples for Brazil based in a stratified
sampling design and visual interpretation of Landsat data (1985–2018)*. Zenodo.

| File | Use here | sha256 |
|---|---|---|
| `mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv` (CSV, internal date 2024-08-20) | **reference (D06)**; supercarta selection | `e0ad3451ff3724ba05843946cbe84823b22016c5a4380ab1ff9452b2748f3d35` |
| ↳ zip as received in this project | | `043c8bb9cff486c027e2022a55e32d61e10473df5dfde8df704351252fc63b82` |
| `mapbiomas_85k_points_validation.zip` (vector, internal date 2023-08-30) | not used (wrong supercarta names, F01 in `docs/04`) | `ee7ce4e244be3255ddfbb7b96a7dc78389bfc10d44fff1c2d69599b2faacaddd` |

The CSV inside the zip received here was named `…_v1.csv.csv` (double extension); rename it to
`…_v1.csv` or pass the actual name to the scripts.

Known issues (KB fact sheet and `docs/04`, F01): in the vector file the `LON`/`LAT` attributes are
swapped and the supercarta names are wrong; the two versions also differ in classes, weights and
the `BIOMA_250K` field. The CSV uses a comma as decimal separator.

## Land cover products

Read directly from Google Earth Engine; asset IDs in `docs/01_products.md`. Extraction scripts will
record the asset IDs and extraction date.
