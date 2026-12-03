# Overview

**Version:** 0.2.1 · **Updated:** 2026-12-03 · **Owner:** Mario Barroso Ramos Neto ·
**Status:** design stage. Year, products, legend approach, supercartas and version of the
reference points decided; crosswalk (acceptance rules) under discussion, not frozen.

## Question

In a small set of supercartas in the Cerrado and the Amazon, how well do global and regional LULC
products represent **forest, savanna, pasture and cropland** in **2020**, when all of them are
checked against the same reference: the MapBiomas validation points?

## Scope

| Item | Status |
|---|---|
| Areas | Supercartas (strata of the MapBiomas point sample). Amazon: **SC-20-Z**. Cerrado: **SE-22-V, SD-21-Z, SD-23-V** (`03` §4) |
| Target classes | Forest, savanna, pasture, cropland, on two legend levels (`02`) |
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
  F01 in `04`.

## Next steps

1. Agree the acceptance rules of the legend (`02`), including the reviewer's objections.
2. Resolve the `[check]` items in `01` (assets, versions, class values) by inspecting each asset in GEE.
3. Freeze the crosswalk (`02`), including the open choices in `02` §5.
4. Write the extraction script (GEE): product classes at each reference point, by the point-to-pixel
   rule in `02` §4.
5. Write the accuracy script: design-based estimates per supercarta (`03` §5).

## Version history

| Date | Version | Change |
|---|---|---|
| 2026-12-03 | 0.1 | Created (Portuguese, project files only): scope for a ~500 km² area, candidate products, crosswalk proposal, assessment of the MapBiomas points for small areas, copy of fact sheet 11 (KB v0.12.2), scripts |
| 2026-12-03 | 0.2.1 | Reference points: CSV version adopted (D06). Supercarta names corrected to the CSV names (the vector file's names do not match the points' location, F01); same four areas: SC-20-Z, SE-22-V, SD-21-Z, SD-23-V. "Treinamento" points counted (223 in SC-20-Z) |
| 2026-12-03 | 0.2 | First repository release, in English. Scope moved to supercartas (D01); year 2020 (D02); GEE-only products (D03); legend option C (D04); supercarta selection rule and counts (D05); literature notes (Venter et al. 2022; Li et al. 2025) |
