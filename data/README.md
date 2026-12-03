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
| `mapbiomas_85k_points_validation.zip` (vector, internal date 2023-08-30) | supercarta selection (v0.2) | `ee7ce4e244be3255ddfbb7b96a7dc78389bfc10d44fff1c2d69599b2faacaddd` |
| ↳ `mapbiomas_85k_points_validation.shp` | | `dcbe423ae5d80547a8b9a1483a620311f56271ae45b3d033255a0c6f8a42e73f` |
| ↳ `mapbiomas_85k_points_validation.dbf` | | `86e44680b19afdb32414d22012ca60dd42dd181232f36335ef4881bd8f75955d` |
| `mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv` (in a zip; 2024-08-20) | not yet used (D06) | CSV starts with `e0ad3451ff3724ba` (full hash to be recorded) |

Known issues (KB fact sheet): in the vector file the `LON`/`LAT` attributes are swapped (use the
geometry); the two versions differ in classes, weights and the `BIOMA_250K` field.

## Land cover products

Read directly from Google Earth Engine; asset IDs in `docs/01_products.md`. Extraction scripts will
record the asset IDs and extraction date.
