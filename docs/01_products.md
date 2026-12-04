# Products for the 2020 pilot

**Version:** 0.2 · **Checked:** 2026-12-03 · Tags as in `00_overview.md`.

Inclusion rule (D03): the product must cover Brazil in **2020**, be **already available in Google
Earth Engine** (official or community catalog), and have a pixel no larger than 30 m, because the
reference unit is a 30 m Landsat pixel.

## 1. Included

### 1.1 Multi-class products (level 1 and level-2 diagnostics, see `02`)

| Product | Res. | 2020 layer | GEE asset | Legend (relevant classes) | Notes |
|---|---|---|---|---|---|
| **MapBiomas Brazil**, collection 11 | 30 m | yes, 1985–2025 [D, KB] | `projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3` [O, path given by M. Barroso 2026-12-04; content to be confirmed by `scripts/gee_inspect_assets.js`]. The catalog collection `…/lulc/v1` shows collection 10 [D] and is not used | Own legend: Forest Formation 3, Savanna Formation 4, Grassland 12, Pasture 15, agriculture classes, Mosaic of Uses 21 … [check codes against the col. 11 legend] | Reference bias in its favour (rule 4). The reference codes 19/20 follow the OLD legend (`03` §2) |
| **Esri / Impact Observatory** 10 m Annual LULC | 10 m | yes, 2017–2025 [D] | `projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS` (community) [D] | Water, Trees, Flooded vegetation, Crops, Built area, Bare ground, Snow/ice, Clouds, **Rangeland** (grass + scrub merged) [D] | The catalog page gives Rangeland as 9 in one place and 11 in another [O]; read the actual pixel values before mapping [check]. Model version in the asset [check] |
| **Google Dynamic World** V1 | 10 m | scene-level, 2015– [D] | `GOOGLE/DYNAMICWORLD/V1` | water 0, trees 1, grass 2, flooded_vegetation 3, crops 4, shrub_and_scrub 5, built 6, bare 7, snow_and_ice 8 [check values] | Annual composite = **mode of `label`** over 2020 scenes (Venter et al. 2022 found no accuracy difference vs. probability-based composites [D]; `05`) |
| **ESA WorldCover** v100 | 10 m | **2020 only** in v100 [D] | `ESA/WorldCover/v100` [D] | Tree cover 10, Shrubland 20, Grassland 30, Cropland 40, Built-up 50, Bare 60, Snow 70, Water 80, Herbaceous wetland 90, Mangroves 95, Moss 100 [check] | 2020 (v100) and 2021 (v200) come from different algorithms [D]; we use v100 only |
| **GLC_FCS30D** | 30 m | annual 2000–2022 [D] | `projects/sat-io/open-datasets/GLC-FCS30D/annual` (community) [D] | 35 classes: rainfed/irrigated cropland (10, 11, 12, 20), open/closed forests (51–92), shrubland 120–122, grassland 130, sparse vegetation 150–153, wetlands 181–187 … [D, from summary; check] | Band naming on the catalog page looks inconsistent [O]; check the band for 2020. Open forest classes (15–40 % cover) are where cerrado sensu stricto may fall [H] |

### 1.2 Single-class (thematic) products, assessed as binary maps

| Product | Res. | 2020 layer | GEE asset | Class used | Notes |
|---|---|---|---|---|---|
| **Global Pasture Watch** (GPW) grassland class v1 | 30 m | yes, 2000–2022 [D] | `projects/global-pasture-watch/assets/ggc-30m/v1/grassland_c` [D] | 1 Cultivated grassland → pasture; 2 Natural/semi-natural grassland [D] | Only global product with a pasture-like class. Grassland extent admits up to 70 % woody cover and up to 50 % active cropland [D]: savanna and pasture overlap by construction |
| **JRC Global Forest Cover 2020** | 10 m | 2020 [D] | `JRC/GFC2020/V4` (also V2, V3) [D] | forest presence | EUDR forest definition (≥10 % tree cover, >5 m, >0.5 ha) [check]: much cerrado sensu stricto qualifies as forest under it [H] |
| **GLAD GLCLUC** forest height 2020 | 30 m | 2020 [D] | `projects/glad/GLCLU2020/Forest_height_2020` [D] | forest = height ≥ 5 m [check threshold] | The GLAD cropland layer is an **epoch 2016–2019**, not 2020 [D]: excluded from the main analysis, optional sensitivity only |

## 2. Excluded, and why

| Product | Reason |
|---|---|
| Copernicus LCFM 10 m (2020) | Not found in GEE on 2026-12-03 [L]; D03 limits the pilot to GEE products. Revisit if it appears |
| TerraClass (Amazon, Cerrado; 10 m; even years incl. 2020) | Not in GEE (INPE GeoPortal) [D]; excluded by D03 although it is the regional product with the most pasture detail. Candidate for a later phase |
| ESA WorldCover v200 | 2021 only |
| ESA CCI / C3S Land Cover | 300 m: one pixel covers ~100 reference pixels |
| MODIS MCD12Q1 | 500 m |
| Copernicus CGLS-LC100 | 100 m; 2015–2019 only |
| GLAD cropland 2016–2019 epoch | Wrong period (sensitivity only, above) |

## 3. To check in GEE before freezing the crosswalk

**Script:** `scripts/gee_inspect_assets.js` (v0.3.4) does all of the checks below except licence and
published accuracy; outputs go to `results/gee_inspection/`. Found on catalog pages on 2026-12-04,
before running it: the official MapBiomas collection `projects/mapbiomas-public/assets/brazil/lulc/v1`
is an ImageCollection (band `classification`, properties `year`, `version`, `collection_id`) whose
example uses **collection 10** [D]. The collection-11 asset path was given by M. Barroso (above); the
script also inspects MapBiomas 10 m collection 4
(`projects/mapbiomas-public/assets/brazil/lulc_10m/collection4/mapbiomas_10m_collection4_coverage_v1`),
**for inspection only**: it is not in D03, and adding it to the comparison would be a new decision.
JRC GFC2020 V4 is an Image, band `Map` = 1 forest [D]. GPW is an ImageCollection, band
`dominant_class` (0 other, 1 cultivated, 2 natural/semi-natural grassland) [D].

For each included asset: exact asset path and version; band name for 2020; the **distinct pixel
values present** in the four supercartas (a script, not the catalog page); projection and grid
(10 m Sentinel-2 grid vs. 30 m Landsat grid); licence; published accuracy for South America or
Brazil, if any.

## Sources (accessed 2026-12-03)

- Esri 10 m annual LULC (GEE community catalog): https://gee-community-catalog.org/projects/S2TSLULC/
- GLC_FCS30D (GEE community catalog): https://gee-community-catalog.org/projects/glc_fcs/ ; Zhang et al. 2024, ESSD 16:1353, https://essd.copernicus.org/articles/16/1353/2024/
- Global Pasture Watch: https://developers.google.com/earth-engine/datasets/catalog/projects_global-pasture-watch_assets_ggc-30m_v1_grassland_c
- ESA WorldCover v200 (GEE): https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200 ; v100: https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v100
- JRC GFC2020: https://developers.google.com/earth-engine/datasets/catalog/JRC_GFC2020_V4
- GLAD GLCLUC2020: https://glad.geog.umd.edu/dataset/GLCLUC2020
- MapBiomas in the GEE catalog: https://developers.google.com/earth-engine/datasets/catalog/projects_mapbiomas-public_assets_brazil_lulc_v1
- Copernicus LCFM: https://land.copernicus.eu/en/news/lcfm-a-new-chapter-in-global-land-cover-monitoring
- TerraClass: https://data.inpe.br/big/web/wp-content/uploads/2024/08/Nota-Tecnica-TerraClass_Lancamento.pdf
- C3S Land Cover: https://cds.climate.copernicus.eu/datasets/satellite-land-cover
