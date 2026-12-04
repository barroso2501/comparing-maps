# Overview

**Version:** 0.4.8 · **Updated:** 2026-12-04 · **Owner:** Mario Barroso Ramos Neto ·
**Status:** design stage. Year, products, legend approach, supercartas and version of the
reference points decided; crosswalk restructured in two layers (D07): class relations drafted with
quoted definitions; scoring rule decided: B4 bounds + B2 secondary (D08); no-data rules decided (D09); crosswalk **FROZEN
2026-12-04** (`04`).

## Question

In a small set of supercartas in the Cerrado and the Amazon, how well do global and regional LULC
products represent **forest, savanna, pasture and cropland** in **2020**, when all of them are
checked against the same reference: the MapBiomas validation points?

## Scope

| Item | Status |
|---|---|
| Areas | Supercartas (strata of the MapBiomas point sample). Amazon: **SC-20-Z**. Cerrado: **SE-22-V, SD-21-Z, SD-23-V** (`03` §4) |
| Target classes | Forest, savanna, pasture, cropland, on two legend levels (`02`). "Savanna" = MapBiomas class 4 (cerrado sensu stricto) only (`02` §3) |
| Year | **2020** (decision D02) |
| Products | Only products already in Google Earth Engine (decision D03; list in `01`) |
| Reference | MapBiomas validation points, CSV version (D06), year 2020 labels (`03`) |
| Out of scope | Own field or photo-interpreted sample (deferred); re-assessment of the official MapBiomas accuracy; change analysis |

**Change from v0.1:** v0.1 targeted a ~500 km² area with an own reference sample. A 500 km² area
contains only ~5 MapBiomas points, so v0.2 moves to the supercarta scale, where the point sample
was designed to support estimates (D01).

## Epistemic tags

| Tag | Meaning |
|---|---|
| **[D]** | Documented in an official source (product page, paper, technical document) |
| **[O]** | Observed directly in a file or dataset inspected for this project |
| **[C]** | Inferred from code, structure or data, without documentation confirming it |
| **[H]** | Plausible hypothesis, not verified |
| **[L]** | Gap: we do not know |
| **[E]** | External, undocumented (institutional knowledge); used to criticise and work around, not as stand-alone evidence |
| **[check]** | Prior knowledge not verified in the source in this version; verify before use |

## Method rules

1. The legend crosswalk (`02`) is **frozen before any comparison result**. Later changes are logged
   in `04` with the reason.
2. Every durable method decision (area, year, crosswalk, sampling, interpretation protocol) passes a
   **critical test** before it is logged.
3. **Reproducibility:** scripts in `scripts/`; environment in `environment/`; inputs identified by
   file name and sha256; no number enters a result without the script that produced it. Each run
   writes a `run_metadata.json`.
4. **Non-neutral reference:** the points were interpreted with the MapBiomas legend and criteria
   (Landsat 30 m pixel). Results that include the MapBiomas map declare the bias in its favour. The
   same applies, to a lesser degree, to other 30 m Landsat-based products [H] (`05`).

## Link with the MapBiomas Knowledge Base

- The MapBiomas Knowledge Base (a separate project) is the source on MapBiomas and its validation
  points. `reference_snapshot/mapbiomas_kb_v0.12.2/` is a dated copy of its fact sheet (v0.12.2,
  2026-12-03), in Portuguese. Do not edit it here; replace it when the base changes and log it below.
- Findings about MapBiomas made here go back to the base through its update protocol. Pending:
  F01, F02 in `04`.

## Next steps

1. ~~Freeze the crosswalk~~: done 2026-12-04 (`04`).
2. ~~Write the extraction script~~: `scripts/gee_extract_points.js` (v0.4.1). M. Barroso uploads
   `data/derived/points_pilot_2020.csv` as an asset, runs it and returns the CSV (`results/point_extraction/`).
3. ~~Run the extraction~~: run 2026-12-04, all 9 products × 2,896 points (`results/point_extraction/`);
   18 Esri points need an Esri-only re-run with script v0.4.5.
4. ~~Write the accuracy script~~: `scripts/accuracy.py` (v0.4.5), tested on synthetic data only.
5. ~~Decide how overall accuracy is reported~~: D10 (overall only under B2).
6. ~~First accuracy run~~: 2026-12-04, `results/accuracy/REPORT.md`.
7. ~~Paired comparison and level-2 cross-tabulation~~: `scripts/paired_comparison.py`, REPORT §6–7.
8. Review of the savanna treatment by M. Barroso (Q2 in `04`), as a post-result change (REPORT §8).
9. Send F01, F02 to the MapBiomas Knowledge Base.

## Version history

| Date | Version | Change |
|---|---|---|
| 2026-12-03 | 0.1 | Created (Portuguese, project files only): scope for a ~500 km² area, candidate products, crosswalk proposal, assessment of the MapBiomas points for small areas, copy of fact sheet 11 (KB v0.12.2), scripts |
| 2026-12-04 | 0.4.8 | `scripts/paired_comparison.py`: paired differences between products (B2 overall with Holm adjustment, B4 producer's bounds) and level-2 cross-tabulation with class names; REPORT §6–8; Q2 (savanna review, post-result) logged in `04`. Crosswalk unchanged |
| 2026-12-04 | 0.4.7 | Esri-only re-run of M. Barroso added (18 points fixed, rest identical). **First accuracy results** (`results/accuracy/`, `REPORT.md`), with the reference-bias statement. Script and crosswalk unchanged |
| 2026-12-04 | 0.4.6 | D10 (M. Barroso): overall accuracy only under B2, B4 per class (answers Q1). Docs only; script and crosswalk unchanged |
| 2026-12-04 | 0.4.5 | Extraction CSV of M. Barroso checked and stored with provenance (`results/point_extraction/README.md`): 9 products × 2,896 points; 18 Esri points without data because of a tile choice bug, fixed in `gee_extract_points.js` v0.4.5 (Esri-only re-run pending). Accuracy script `scripts/accuracy.py` (B4 bounds, B2, thematic binary tables, level-2 cross-tabulation, 5 scenarios, D09 rules), tested on shuffled and on perfect synthetic data only; **not run on the real data**. Open question Q1 (overall accuracy under B4) logged in `04`. Crosswalk unchanged |
| 2026-12-04 | 0.4.4 | Test run of M. Barroso: sampling works (values for MapBiomas, WorldCover, GPW). Dynamic World composite rebuilt point by point (scenes of one Sentinel-2 tile containing the point) after out-of-memory; filter region widened by 0.01° because 2 points (TARGETID 57783, 43988) lie tens of metres outside the nominal boxes [O]; `n_scenes` column added |
| 2026-12-04 | 0.4.3 | Extraction script, second fix: all products returned 0 rows (likely points without a location after upload) → point location rebuilt from LON/LAT; check of points inside the boxes; 'test' mode (5 points printed per product) and 'export' mode (no Console counting; Dynamic World had exceeded the interactive memory limit); `tileScale` 4 in sampling |
| 2026-12-04 | 0.4.2 | Extraction script fixed after the first run failed ("Image.projection: Parameter 'image' is required", product not identified): per-product check before use, one Console line per product, tiles without points skipped, collections filtered by the four supercarta boxes |
| 2026-12-04 | 0.4.1 | Point preparation (`scripts/prepare_points_for_gee.py`, output `data/derived/points_pilot_2020.csv`, 2,896 points) and GEE extraction script (`scripts/gee_extract_points.js`): frozen point-to-pixel rule in each product's own grid, tiled products read tile by tile (Dynamic World composite per Sentinel-2 tile), raw values with −1 = no data; D09 and out-of-legend rules applied later in the accuracy script. Crosswalk unchanged |
| 2026-12-04 | 0.4.0 | **Crosswalk frozen** by M. Barroso (`02` v0.3.6 and `crosswalk/relation_matrix_v0.3.6.csv`, hashes in `04`). No other change |
| 2026-12-04 | 0.3.6 | MapBiomas col. 11 and 10 m col. 4 legend PDFs read (supplied by M. Barroso): wording confirmed, native-class texts identical [O]; pasture definition broader than planted pasture → pasture cells revised (D07 addendum); JRC (wood plantations = forest) and GLAD (forest ≥ 5 m) definitions read; GLC_FCS30D definitions not published [L]; no-data rules decided (D09); finding F02 (cerrado rupestre in two classes); matrix file renamed `relation_matrix_v0.3.6.csv` |
| 2026-12-04 | 0.3.5 | GEE inspection run by M. Barroso (2026-12-04T16:55Z); outputs and summary script added (`results/gee_inspection/`, `scripts/summarize_gee_inspection.py`); pixel values, 2020 layers and grids recorded (`01` §4); Esri Rangeland = 11; GLC_FCS30D 2020 = b21; rules for out-of-legend values; GPW/JRC no-data rules proposed; GLC_FCS30D class-11 observation recorded before freezing (`02` §9) |
| 2026-12-04 | 0.3.4 | Inspection script uses the MapBiomas collection 11 asset path given by M. Barroso and also inspects MapBiomas 10 m collection 4 (inspection only, not in D03) |
| 2026-12-04 | 0.3.3 | GEE inspection script `scripts/gee_inspect_assets.js` (asset existence, 2020 layer, distinct pixel values and grid per supercarta; no comparison); GPW and JRC definitions read [D] and their relations updated (`02` §5.5); MapBiomas GEE catalog collection shows collection 10 (col. 11 to be checked) |
| 2026-12-04 | 0.3.2 | Pasture × crops (Dynamic World, Esri) = overlaps and rule "definition against definition" confirmed by M. Barroso; his observation that MapBiomas Landsat and Sentinel maps share the native vegetation classes recorded [O]; remaining freeze blockers listed in `02` §9 |
| 2026-12-04 | 0.3.1 | Scoring rule decided: B4 bounds as main rule, B2 (level 1) as secondary table (D08) |
| 2026-12-04 | 0.3 | Crosswalk in two layers (D07): layer A, relation between class definitions (equivalent / contains / overlaps / disjoint) with quoted definitions of WorldCover v100, Dynamic World, Esri, GLC_FCS30D (names only) and the MapBiomas col. 11 legend; machine-readable matrix in `crosswalk/`; layer B, scoring rule, four options with critique (D08, open). "Savanna" defined as MapBiomas class 4. Correction: Dynamic World *grass* does list pastures. Point-to-pixel rule now refers to the CSV coordinates (D06) |
| 2026-12-03 | 0.2.1 | Reference points: CSV version adopted (D06). Supercarta names corrected to the CSV names (the vector file's names do not match the points' location, F01); same four areas: SC-20-Z, SE-22-V, SD-21-Z, SD-23-V. "Treinamento" points counted (223 in SC-20-Z) |
| 2026-12-03 | 0.2 | First repository release, in English. Scope moved to supercartas (D01); year 2020 (D02); GEE-only products (D03); legend option C (D04); supercarta selection rule and counts (D05); literature notes (Venter et al. 2022; Li et al. 2025) |
