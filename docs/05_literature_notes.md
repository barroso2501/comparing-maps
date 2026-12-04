# Literature notes

Notes on comparison studies, limited to what affects the design of this pilot.

## Venter et al. (2022). Global 10 m Land Use Land Cover Datasets: A Comparison of Dynamic World, World Cover and Esri Land Cover. *Remote Sensing* 14(16):4101. https://doi.org/10.3390/rs14164101

**What they did [D]:** compared Dynamic World, WorldCover and Esri for 2020; accuracy against
(a) the Dynamic World global validation tiles (2019, minimum mapping unit 250 m²) and (b) LUCAS in
situ points (Europe, 2018, <100 m²); harmonised to a 9-class typology.

**Findings [D]:**
- The ranking **inverts with the reference**: global tiles: Esri 75 %, DW 72 %, WC 65 %; LUCAS:
  WC 71 %, DW 66 %, Esri 63 %. The authors attribute this mainly to the minimum mapping unit of the
  data each product was trained on.
- Best classes: water 92 %, built 83 %, trees 81 %, crops 78 % (balanced accuracy). Worst:
  grass 34 %, shrub and scrub 47 %, bare 57 %, flooded vegetation 53 %.
- Expert vs. non-expert annotators of the DW/Esri training data: recall as low as 22 % for grass.
- DW annual composite: mode of `label` gave the same overall accuracy as mean/median probabilities.
- Independence of the Esri validation could not be verified (same annotated dataset as training).
- Recommend design-based inference over pixel counting; suggest merging low-accuracy classes.

**Consequences for this pilot:**
- The MapBiomas reference (30 m Landsat pixel, MapBiomas legend) will shape the ranking; 30 m
  Landsat-based products (MapBiomas, GLC_FCS30D, GPW) may be favoured [H]. Declared in every result.
- Supports level 1 aggregation of grass/shrub (D04).
- DW composite rule fixed as the 2020 mode of `label` (`01`).
- The reference-year mismatch they accepted (2019/2018 reference vs. 2020 maps) does not arise
  here: the points carry 2020 labels.

## Li et al. (2025). A Comparison of Recent Global Time-Series Land Cover Products. *Remote Sensing* 17(8):1417. https://doi.org/10.3390/rs17081417

**What they did [D]:** compared GLC_FCS30D, Esri, MCD12Q1, ESA CCI and Dynamic World against
**CGLS-LC100 used as the reference map**, 2015–2019, in three regions; all products resampled to
100 m; Overall Accuracy and Kappa; a common classification (their Table 3).

**Consequences for this pilot (mostly what not to do):**
- A map used as reference measures **agreement between maps, not accuracy** [C]; our reference is a
  probability sample of interpreted points.
- Resampling 10 m and 30 m products to 100 m discards the detail that distinguishes them; we
  compare at the reference unit (30 m) with a fixed point-to-pixel rule (`02` §6).
- Kappa is not used here (`03` §5).
- Their Table 3 crosswalk (e.g. MODIS woody savannas → shrub) illustrates how savanna placement is
  arbitrary across schemes; useful as a starting point for GLC_FCS30D codes only.
- Their dataset table lists GLC_FCS30D as 2015–2021 for their purposes; the product covers
  1985–2022 [D, ESSD 2024].

## Brown et al. (2022). Dynamic World, Near real-time global 10 m land use land cover mapping. *Scientific Data* 9:251. https://doi.org/10.1038/s41597-022-01307-4

**Used for [D]:** the official class descriptions and examples of Dynamic World (`02` §5.2). The
*grass* class lists "Pastures" and "Open savanna with little to no tree cover"; *trees* lists
"Cluster of dense, tall vegetation within savannas"; *crops* lists "Hay". These examples, not cover
thresholds, define the classes: Dynamic World has no numeric thresholds.

**Consequence:** v0.2.1 had relied on Venter et al. (2022) for these definitions and wrongly stated
that *grass* does not mention pastures (corrected in v0.3, D07). Definitions are taken from each
product's primary documentation from v0.3 on.
