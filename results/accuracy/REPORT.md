# Accuracy of LULC products against the MapBiomas points (2020, 4 supercartas)

**Report version:** v0.4.8 (2026-12-04): §1–5 first run (v0.4.7); §6–8 added in v0.4.8.

**Run:** `scripts/accuracy.py` v0.4.5, 2026-12-04 19:25 UTC (`run_metadata.json`, with the sha256 of
every input). **Inputs:** `data/derived/points_pilot_2020.csv` (2,896 points), extraction
`extract_points_2020.csv` + `extract_points_2020_Esri_fix.csv` (`results/point_extraction/`),
frozen crosswalk (`docs/02` v0.3.6, `crosswalk/relation_matrix_v0.3.6.csv`). Rules: D08 (B4 bounds,
B2 secondary), D09 (no data), D10 (overall accuracy only under B2).

> **Reference bias (README rule 4).** The points were interpreted with the MapBiomas legend and
> criteria on Landsat 30 m imagery. Figures for the MapBiomas map are biased in its favour; products
> whose legends differ from MapBiomas are penalised wherever the definitions differ, and B4 bounds
> only partly absorb this. Results describe these four supercartas in 2020, not the biomes.

All figures are design-based estimates per supercarta (strata = slope class, weights = PESO_AMOS).
Standard errors are in the CSV files; for overall B2 they are 0.008–0.019. Differences between
products are tested point by point (paired) in §6 (`scripts/paired_comparison.py`, v0.4.8).

## 1. Overall accuracy, level 1 (B2: F / N / C / O), main scenario [O]

| Supercarta | MapBiomas col. 11 | Esri | WorldCover | Dynamic World | GLC_FCS30D |
|---|---|---|---|---|---|
| SC-20-Z (Amazon) | 0.946 | 0.940 | 0.927 | 0.909 | 0.596 |
| SD-21-Z (Cerrado) | 0.872 | 0.827 | 0.806 | 0.726 | 0.650 |
| SD-23-V (Cerrado) | 0.871 | 0.748 | 0.822 | 0.642 | 0.650 |
| SE-22-V (Cerrado) | 0.836 | 0.814 | 0.785 | 0.729 | 0.552 |

MapBiomas excludes the 229 "Treinamento" points (223 in SC-20-Z); keeping them changes its overall
accuracy by ≤ 0.012 (`s_mapbiomas_all_points`). In the high-confidence subset (`s_high_conf`)
all products except GLC_FCS30D gain 0.04–0.15.

## 2. Producer's accuracy per class, B4 bounds [lower–upper], main scenario [O]

| Supercarta | Class | MapBiomas | Esri | WorldCover | Dynamic World | GLC_FCS30D |
|---|---|---|---|---|---|---|
| SC-20-Z | Forest (n 416; MB 306) | 0.93 | 1.00 | 0.99 | 1.00 | 0.96–1.00 |
| SC-20-Z | Pasture (349; MB 241) | 0.95–0.96 | 0.89–0.90 | 0.88–0.89 | 0.72–0.83 | 0.00–0.79 |
| SD-21-Z | Forest (152) | 0.76 | 0.89 | 0.98 | 0.98 | 0.85–0.89 |
| SD-21-Z | Savanna (100) | 0.88–0.89 | 0.00–0.98 | 0.00–0.99 | 0.00–1.00 | 0.00–0.96 |
| SD-21-Z | Pasture (231) | 0.72–0.73 | 0.83–0.91 | 0.73–0.87 | 0.24–0.77 | 0.00–0.91 |
| SD-21-Z | Cropland (118) | 0.88–0.92 | 0.88 | 0.87–0.95 | 0.79 | 0.93 |
| SD-23-V | Forest (82) | 0.67 | 0.76 | 0.74 | 0.99 | 0.87–0.94 |
| SD-23-V | Savanna (341) | 0.83–0.85 | 0.00–0.99 | 0.00–1.00 | 0.00–1.00 | 0.00–0.97 |
| SD-23-V | Pasture (118) | 0.64–0.71 | 0.83–0.95 | 0.64–0.97 | 0.15–0.88 | 0.00–0.90 |
| SD-23-V | Cropland (127) | 0.94–0.98 | 0.90–0.92 | 0.94–0.98 | 0.68–0.71 | 0.95 |
| SE-22-V | Forest (131) | 0.66 | 0.89 | 0.92 | 0.98 | 0.76–0.84 |
| SE-22-V | Savanna (102) | 0.76–0.78 | 0.00–1.00 | 0.00–1.00 | 0.00–1.00 | 0.00–0.97 |
| SE-22-V | Pasture (286) | 0.79–0.80 | 0.81–0.91 | 0.70–0.91 | 0.35–0.80 | 0.00–0.91 |
| SE-22-V | Cropland (172) | 0.87–0.90 | 0.95 | 0.92–0.96 | 0.84 | 0.98 |

SC-20-Z has 1 savanna and 3 cropland points: not reported. User's accuracy per native class is in
`b4_user.csv`; shares of each relation in `b4_producer.csv`.

## 3. Thematic products, binary maps, main scenario [O]

| Comparison | Metric | SC-20-Z | SD-21-Z | SD-23-V | SE-22-V |
|---|---|---|---|---|---|
| JRC forest vs F | producer / user | 0.96 / 0.97 | 0.95 / 0.56 | 0.91 / 0.30 | 0.89 / 0.54 |
| GLAD ≥ 5 m vs F | producer / user | 0.97 / 0.95 | 0.93 / 0.71 | 0.77 / 0.51 | 0.85 / 0.62 |
| GPW cultivated vs pasture (15) | producer / user | 0.93 / 0.98 | 0.85 / 0.67 | 0.49 / 0.61 | 0.78 / 0.70 |
| GPW grassland (1, 2) vs N | producer / user | 0.92 / 0.98 | 0.67 / 0.85 | 0.22 / 0.88 | 0.61 / 0.78 |

Excluding GPW no-data points (`s_gpw_excluded`) changes these by ≤ 0.01.

## 4. Reading of the results

1. **Savanna cannot be assessed in the global products under B4 [O].** Their tree, shrub and
   grassland classes all *overlap* savanna (class 4) in the frozen crosswalk, so the interval is
   0–1. This is a property of the definitions, not of the maps. Only MapBiomas (and the level-2
   cross-tabulation) say where savanna points fall.
2. **High forest producer's accuracy of global products in the Cerrado comes with commission [O].**
   Dynamic World "trees" has user's accuracy of 0.29–0.92 (B4) in SD-23-V; JRC forest user's
   accuracy is 0.30–0.56 in the three Cerrado supercartas. Wooded savanna mapped as tree cover is
   the likely cause [H]; the level-2 cross-tabulation (`crosstab_level2.csv`) allows checking it.
3. **MapBiomas forest producer's accuracy is 0.66–0.76 in the Cerrado [O]:** most forest points
   it misses are mapped as savanna (class 4; 78 of 107 missed in the three Cerrado supercartas).
   The forest–savanna boundary is where the reference itself is least certain (`03` §6) [H].
4. **GLC_FCS30D maps most pasture points as herbaceous cropland (class 11: 585 of 984 pasture
   points) [O].** This drives its low B2 overall accuracy (C vs N). Whether GLC_FCS30D's cropland
   includes managed pasture is not stated in its documentation [L] (`02` §9).
5. **Dynamic World labels many pasture points as shrub and scrub [O]** (SD-21-Z 112 of 231),
   which is "overlaps" with pasture, hence wide intervals.

## 5. Limits of this run

- Reference bias as stated above; MapBiomas figures are not comparable on equal terms.
- No area estimates; no overall B4 (D10). Paired tests in §6 cover B2 overall and B4 producer's
  accuracy only.
- 35 points of reference classes absent from the matrix (24, 25, 29, 33) count as *disjoint*
  with every map class (rule 5); this lowers user's accuracy of the classes they fall in, slightly.
- Cerrado rupestre may be in reference classes 4 or 29 (F02) [L].
- Bound rules for user's accuracy (same relation rule per native map class) were fixed in the
  script and tested on synthetic data before this run; they are not written in the frozen `02` [O].

## 6. Paired comparison between products (B2 overall, main scenario) [O]

`paired_b2_overall.csv`: difference of accuracy on the points scored for both products, with SE,
95 % CI and Holm-adjusted p-value (10 pairs per supercarta). Pairs with MapBiomas use only the
non-Treinamento points. Differences with a 95 % CI that excludes 0 **and** Holm p < 0.05:

| Supercarta | Ordering supported by the paired test | Not distinguishable |
|---|---|---|
| SC-20-Z | Esri > DW (+0.03); MapBiomas > DW (+0.04); all > GLC (+0.31 to +0.34) | MapBiomas, Esri, WorldCover; DW vs WorldCover (Holm p 0.06) |
| SD-21-Z | MapBiomas > Esri (+0.04), > WorldCover (+0.07), > DW (+0.15); Esri, WorldCover > DW; all > GLC (DW vs GLC only +0.08) | Esri vs WorldCover |
| SD-23-V | MapBiomas > WorldCover (+0.05) > Esri (+0.07) > DW (+0.11); GLC < MapBiomas, WorldCover, Esri | DW vs GLC |
| SE-22-V | MapBiomas > WorldCover (+0.05), > DW (+0.11); Esri > DW (+0.085), WorldCover > DW (+0.06); all > GLC | MapBiomas vs Esri; Esri vs WorldCover |

How to read it:
- **MapBiomas leads, but the lead is not a fair measure of map quality** (reference bias). It is
  not distinguishable from Esri in SC-20-Z and SE-22-V.
- **Among the global products, the order depends on the supercarta:** Esri and WorldCover are not
  distinguishable in three of four supercartas and swap places in SD-23-V. Dynamic World and
  GLC_FCS30D are lower almost everywhere.
- **B2 depends on the fixed level-1 grouping** (`02` §4): e.g. GLC "herbaceous cover cropland"
  counts as C, so pasture mapped there is a miss (§4 item 4). The differences measure agreement
  with the MapBiomas legend at level 1, not "correctness" of each product's own legend [H].

Per-class differences of the B4 bounds are in `paired_b4_producer.csv`. Where both products have
a 0–1 interval (savanna in global products), the difference is uninformative.

## 7. Where reference points fall: level-2 cross-tabulation [O]

`crosstab_review.csv`: for each product, supercarta and reference class (savanna 4 and grassland 12
separate), the weighted share of reference points in each native product class. Point counts
pooled over the three Cerrado supercartas (SD-21-Z, SD-23-V, SE-22-V), descriptive only:

| Reference class (n) | MapBiomas | Esri | WorldCover | Dynamic World | GLC_FCS30D |
|---|---|---|---|---|---|
| Savanna 4 (543) | savanna 83 %, forest 7 % | rangeland 65 %, trees 34 % | shrubland 63 %, tree cover 28 %, grassland 9 % | trees 59 %, shrub 40 % | shrubland 60 %, closed deciduous forest 29 % |
| Grassland 12 (104) | **savanna 57 %**, grassland 21 %, pasture 8 %, rocky outcrop 8 % | rangeland 95 % | grassland 48 %, shrubland 45 % | shrub 83 %, trees 14 % | shrubland 77 % |
| Forest 3, 6 (365) | forest 70 %, **savanna 22 %** | trees 86 %, rangeland 14 % | tree cover 90 %, shrubland 8 % | trees 98 % | closed forests 82 %, shrubland 8 % |
| Pasture 15 (635) | pasture 74 %, savanna 15 % | rangeland 82 %, crops 10 % | grassland 70 %, cropland 12 % | shrub 47 %, grass 27 %, trees 19 % | herbaceous cropland 60 %, shrubland 26 % |

Observations:
- **Savanna points split between "tree" and "shrub/rangeland" classes in every global product
  [O].** No global class corresponds to savanna (4); about a third to a half fall in tree classes.
- **MapBiomas itself maps 57 % of the grassland (12) points as savanna (4) [O]** (n = 104; the
  reference uses the same legend). The savanna–grassland boundary is uncertain in the map, the
  reference, or both [H].
- **Dynamic World puts 47 % of pasture points in "shrub and scrub" [O]**: a hit at level 1 (both N)
  but "overlaps" under B4, hence its wide pasture intervals. Its level-1 misses come mostly from
  savanna mapped as trees (59 %) and pasture mapped as trees (19 %).

## 8. Revision of the savanna treatment: rule for this project

M. Barroso announced (2026-12-04) that the treatment of "savanna" will be reviewed after these
initial analyses. The crosswalk was frozen before any result (v0.4.0), and results have now been
seen. Therefore any revision:

1. is a **post-result change**, logged in `04` as a new decision that names what it replaces, with
   the reason and a critical test (what a sceptical reviewer would attack, including the risk of
   choosing the rule that improves a product's score);
2. produces a **new crosswalk version** (new file names and hashes); the frozen v0.3.6 files stay
   unchanged;
3. is **reported alongside** the results under the frozen v0.3.6 crosswalk, never in their place,
   with the label "post-result revision".

The facts in §4 item 1 and §7 are the evidence base for that review; they do not by themselves
recommend a rule.
