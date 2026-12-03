# Legend crosswalk: two levels (option C)

**Version:** 0.2 · **Status: DRAFT, NOT FROZEN.** By rule 1, this crosswalk is frozen (status
changed to FROZEN, with date, in `04`) **before** any comparison result is computed. Classes marked
[check] are frozen only after the pixel values have been read from the GEE assets (`01` §3).

## 1. Why two levels (decision D04)

Global products have **no savanna class** and **no pasture class**: savanna is split between
trees, shrub and grass according to canopy density and each product's thresholds; pasture falls in
Rangeland (Esri), Grassland (WorldCover), Grass (Dynamic World) or Grassland 130 (GLC_FCS30D),
together with native grassland and open savanna. Any rule that forces savanna into "trees" or
"shrub/grass" decides much of the global products' accuracy in the Cerrado in advance.

- **Level 1, fair comparison for every product:** classes that all products intend to map.
- **Level 2, the question of interest:** forest, savanna, pasture, cropland. True accuracy only for
  products whose legend makes the distinction (MapBiomas); for the others, a **diagnostic
  cross-tabulation** (reference level-2 class × the product's *native* class), not an accuracy figure.

## 2. Level 1 classes

| Level 1 | Definition |
|---|---|
| **F** Forest | Natural woody vegetation with closed canopy, incl. riparian and gallery forest |
| **N** Non-forest herbaceous-shrub vegetation | Savanna + native grassland + pasture (natural or planted) |
| **C** Cropland | Temporary, semi-perennial and perennial crops |
| **O** Other | Water, built-up, bare, wetlands, forest plantation, everything else |

Reference points labelled **Not observed (27)** are excluded.

## 3. Level 2 classes

| Level 2 | Definition | Reference codes (validation points) |
|---|---|---|
| Forest | as F | 3 Forest Formation; 6 Floodable Forest **[open, §5]** |
| Savanna | Natural vegetation with an open tree-shrub layer over a herbaceous layer (cerrado sensu stricto and similar) | 4 Savanna Formation |
| Pasture | Livestock use dominated by grasses, planted or managed native | 15 Pasture |
| Cropland | as C | 19 Temporary crop, 20 Sugar cane (old legend codes), 36 Perennial crop |
| Other | everything else | 5, 9, 11, 12, 13, 23, 24, 25, 29, 30, 31, 32, 33, 50 |

Native grassland (12) is **Other** at level 2 and **N** at level 1.

## 4. Product classes → level 1

| Level 1 | MapBiomas col. 11 [check codes] | Esri [check values] | Dynamic World | WorldCover v100 | GLC_FCS30D [check] |
|---|---|---|---|---|---|
| F | 3, 6 [§5], 5 → O | Trees **[§5]** | trees **[§5]** | Tree cover **[§5]** | closed forests (52, 62, 72, 82, 92) **[§5 for open forests 51, 61, 71, 81, 91]** |
| N | 4, 12, 15 | Rangeland | grass, shrub_and_scrub | Shrubland, Grassland | 120–122, 130, 152, 153 |
| C | all agriculture classes (temporary, perennial, soy, sugar cane, rice, cotton, coffee, citrus, palm oil…) | Crops | crops | Cropland | 10, 11, 12, 20 |
| O | everything else, incl. 9 Forest plantation; **21 Mosaic of Uses [§5]** | Water, Flooded veg., Built, Bare, Snow, Clouds | water, flooded_vegetation, built, bare, snow_and_ice | Built-up, Bare, Snow, Water, Herbaceous wetland, Mangroves, Moss | 150, 181–187, 190, 200–202, 210, 220 |

Thematic products (binary, level 1 or 2 as stated):

| Product | Map class = 1 | Compared with reference |
|---|---|---|
| GPW | Cultivated grassland (1) | Pasture (15), level 2 |
| GPW | Cultivated (1) or natural/semi-natural (2) grassland | N, level 1 |
| JRC GFC2020 | Forest | F, level 1 |
| GLAD forest height 2020 | height ≥ threshold [check] | F, level 1 |

## 5. Open choices to close before freezing

1. **Where savanna-like tree cover counts.** Savanna is N at level 1, but global products may
   label dense cerrado as Trees / Tree cover / open forest, which then counts as a level-1 error.
   Options: (a) accept that as error and report it (simplest, harsh on global products);
   (b) a pre-registered **sensitivity analysis** in which a reference savanna point mapped as F is
   not counted as an error (fuzzy acceptance). Proposal: (a) as the main result, (b) as sensitivity.
2. **Floodable Forest (6)**: Forest, or excluded? It is an edited class with unreliable agreement
   counts (KB fact sheet §8.2). Proposal: Forest in the main analysis; sensitivity without it.
3. **MapBiomas Mosaic of Uses (21)**: there is no 21 in the reference. Mapping it to O makes it an
   error wherever the reference is pasture or cropland. Proposal: O, and report the share of points
   that fall in 21.
4. **GLC_FCS30D open forests (51, 61, …)**: F (same rule as Trees in the 10 m products) or N?
   Proposal: F, so that all products follow their own "tree" definition; covered by choice 1(b).
5. **Esri Rangeland and Dynamic World shrub_and_scrub** have no cover thresholds [D, Venter et al.
   2022]; no action, but state it when reading level-2 diagnostics.

## 6. Point-to-pixel rule

- **Reference unit:** one Landsat pixel (30 m) per point, located by the **geometry** of the vector
  file (the LON/LAT attributes are swapped).
- **30 m products** (MapBiomas, GLC_FCS30D, GPW, GLAD): the pixel containing the point.
- **10 m products** (Esri, Dynamic World, WorldCover, JRC): the **majority class of the 3×3 window**
  centred on the pixel containing the point; ties → class of the centre pixel. Sensitivity: centre
  pixel only.
- Whether the 10 m grids align with the 30 m Landsat grid is [check]; misalignment is one reason
  for the majority rule.
