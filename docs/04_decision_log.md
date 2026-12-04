# Decision log

Durable method decisions. Each entry records what was decided, by whom, why, and the critical test
(what a sceptical reviewer would attack). A decision is changed only by a new entry that names the
one it replaces.

| ID | Date | Decision | Status |
|---|---|---|---|
| D01 | 2026-12-03 | Work at the supercarta scale, with the MapBiomas points as the only reference | decided |
| D02 | 2026-12-03 | Year 2020 | decided |
| D03 | 2026-12-03 | Only products already in Google Earth Engine | decided |
| D04 | 2026-12-03 | Legend option C (two levels) | decided; crosswalk not frozen |
| D05 | 2026-12-03 | Supercartas: SC-20-Z (Amazon); SE-22-V, SD-21-Z, SD-23-V (Cerrado) (names as in the CSV; see D06) | decided |
| D06 | 2026-12-03 | Reference points: CSV version | adopted |
| D07 | 2026-12-04 | Crosswalk in two layers: class relation (layer A) separate from scoring rule (layer B); replaces the correct/acceptable/error proposal | adopted (method); cells draft |
| D08 | 2026-12-04 | Scoring rule (layer B): **B4 bounds** as main rule, B2 (level 1) as secondary table | decided |
| D09 | 2026-12-04 | No-data rules: JRC outside footprint = not forest; GPW no data = other (main), excluded (sensitivity) | decided |
| D10 | 2026-12-04 | Overall accuracy reported only under B2 (level 1); B4 reported per class of interest (answers Q1) | decided |

---

### D01. Supercarta scale; MapBiomas points as reference

- **Decided by:** M. Barroso, 2026-12-03. Replaces the v0.1 scope (~500 km² area + own sample).
- **Why:** a 500 km² area contains ~5 points; the supercarta is the stratum the sample was designed
  for (`03` §2). An own sample is deferred, not dropped.
- **Critical test:** (1) circularity with the MapBiomas map; (2) reference error in open formations;
  (3) results do not generalise beyond the supercartas. Responses in `03` §6.

### D02. Year 2020

- **Decided by:** M. Barroso, 2026-12-03 (initial proposal was 2022).
- **Why:** 2020 is the only year in which all candidate products exist: WorldCover exists only for
  2020/2021, Copernicus LCFM only for 2020, GLAD GLCLUC only every 5 years [D, `01`]. Reference
  labels for 2020 are complete in both versions of the points [O].
- **Critical test:** (1) WorldCover 2020 is v100, an older algorithm than v200 (2021), so the
  WorldCover result may understate the current product; (2) LCFM, one reason for 2020, ended up
  excluded by D03.
  Accepted: 2020 still keeps the largest set of GEE products.

### D03. Products already in GEE only

- **Decided by:** M. Barroso, 2026-12-03.
- **Why:** one reproducible extraction pipeline; no manual downloads.
- **Consequence:** TerraClass (regional, with pasture classes, 2020 available) and Copernicus LCFM
  (not found in GEE) are excluded. JRC GFC2020 (forest, 10 m) was added by Claude as a thematic
  product meeting the rule; **to be confirmed** by M. Barroso.
- **Critical test:** the exclusion of TerraClass removes the only independent Brazilian product with
  pasture; the pasture comparison rests on MapBiomas (biased reference) and GPW (global).

### D04. Legend option C (two levels)

- **Decided by:** M. Barroso, 2026-12-03.
- **Why:** global products do not map savanna or pasture; level 1 gives a fair comparison, level 2
  keeps the question of interest without pretending global products answer it (`02` §1).
  Venter et al. (2022) found grass (34 %) and shrub (47 %) to be the least accurate classes in global
  10 m products [D], which supports aggregating them at level 1.
- **Critical test:** (1) level 1 still penalises global products where dense cerrado is mapped as
  trees (open choice `02` §5.1, with a sensitivity analysis); (2) level-2 diagnostics are not accuracy
  figures and must not be read as such.
- **Pending:** freeze `02` (layer B, D08; items `02` §9; class values `[check]`) before any result.
- **Under discussion (2026-12-03):** M. Barroso proposed scoring each (reference, product) class
  pair as correct / acceptable / error from the product's own definitions (`02` §7 of v0.2.1).
  **Superseded by D07** (2026-12-04): relation and scoring split into two layers.

### D05. Supercartas

- **Rule** fixed before any product extraction (`03` §4). Rule picks: SC-20-Z (Amazon), SE-22-V and
  SD-21-Z (Cerrado).
- **Added by decision:** SD-23-V (Cerrado, western Bahia / MATOPIBA), chosen by M. Barroso on
  2026-12-03 among options presented by Claude, for savanna coverage; 4th by the rule.
- **Critical test:** (1) the two rule picks are neighbours with similar landscapes; (2) SD-23-V was
  chosen after seeing reference counts (not product results), so it does not breach rule 1, but the
  selection is no longer purely rule-based; (3) SD-23-V is not the most savanna-rich Cerrado
  supercarta (`03` §4); (4) four supercartas are case studies.

### D06. Version of the reference points: CSV

- **Adopted** 2026-12-03, as proposed by Claude, after M. Barroso supplied the CSV
  (`mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv`, sha256 `e0ad3451…3d35`).
- **Why:** revised labels; weights in 30 m pixels; "Treinamento" flag; coordinates identical to the
  vector geometry; supercarta names consistent with the location (93 %), unlike the vector file
  (F01). The vector file is no longer needed.
- **Critical test:** (1) the CSV carries class names, not codes; the name → code table is derived
  (KB fact sheet §4) and codes 19/20 follow the old legend; (2) which version MapBiomas used for its
  own accuracy assessment is unknown [L]; (3) the meaning of "Treinamento" and of `CONCORD = 4` is
  undocumented [L].

### D07. Two-layer crosswalk: class relation and scoring rule

- **Decided by:** M. Barroso, 2026-12-04 (project chat), on a proposal by Claude. Replaces the
  correct / acceptable / error matrix under discussion in v0.2.1 (`02` §7 of that version). No
  comparison result exists, so rule 1 is not breached.
- **What:** layer A records, for each (reference class, product class) pair, the relation between
  the two **definitions**: equivalent / contains / overlaps / disjoint, each cell with the quoted
  definitions that support it (`02` §5; `crosswalk/relation_matrix_v0.3.6.csv`). Layer B (D08) says
  how each relation is scored.
- **Reading rules:** (1) relations are judged on the **cover** dimension; the absence of a use class
  (e.g. planted pasture) is a product limitation, not an error (pasture × grass = contains);
  (2) definition against definition, not instance against instance [proposed by Claude,
  confirmed by M. Barroso 2026-12-04]; (3) reference definitions = MapBiomas collection 11 legend.
- **Savanna concept (M. Barroso):** savanna is a physiognomic gradient between forest and grassland;
  in this project "savanna" is **MapBiomas class 4** only (cerrado sensu stricto); campo sujo / limpo
  are class 12, parque de cerrado is class 11 [D, legend col. 11]. The term "savanna grassland" is
  not used. The relation savanna × tree class depends on each product's tree-cover threshold.
- **Why:** separating "what the legends say" from "how we count" lets the scoring rule be criticised
  and varied in sensitivity without re-opening the class relations, and makes every cell auditable
  against a quoted source.
- **Critical test:**
  1. *The relations are still judgements.* MapBiomas definitions carry no numbers ("dossel
     contínuo", "cobertura arbórea mínima"), so cells such as Forest × GLC_FCS30D open forest are [C].
     Mitigation: each cell tagged; the [C] cells listed for sensitivity.
  2. *Definitions are not what the models learned.* A product's class is what its training data and
     classifier produced, not its text. Layer A describes the legends; the cross-tabulation shows
     the maps.
  3. *Reference definitions may not be those used by the interpreters* (older collection legend) [L].
  4. *Cover-only reading* gives pasture × grass "contains", so a product gets credit for pasture cover
     without mapping use. Mitigation: share of "contains" hits always reported (D08).
  5. *Source quality:* WorldCover definitions read in the official PDF; Dynamic World in the
     peer-reviewed paper; Esri and MapBiomas through web text extraction; GLC_FCS30D, GPW, JRC and
     GLAD not read ([check], cells cannot be frozen).
- **Correction recorded:** v0.2.1 stated that the Dynamic World *grass* definition does not mention
  pastures. It does ("Pastures", Brown et al. 2022) [D]; the error came from relying on a secondary
  source (Venter et al. 2022).
- **Departure from the example given on 2026-12-04:** "pasture × crop = error" holds for WorldCover
  and GLC_FCS30D [check], but the Dynamic World and Esri *crops* definitions include planted grasses
  (and "Hay"), so the cell is **overlaps** (`02` §9.2). Confirmed by M. Barroso, 2026-12-04.
- **Observation (M. Barroso, 2026-12-04) [O]:** on the MapBiomas platform, the Landsat (30 m) and
  Sentinel (10 m) maps use the same native vegetation classes. Supports one set of native-class
  definitions across MapBiomas products; does not tell whether the definitions differ from those of
  the older collection used to interpret the points ([L], rule 3).

### D08. Scoring rule (layer B): B4 bounds, B2 secondary

- **Options** (`02` §6): B1 strict (only equivalent = hit); B2 level 1 only (v0.2 design);
  B3 inclusive (equivalent + contains = hit); B4 bounds (overlaps = miss in the lower bound, hit in
  the upper bound).
- **Recommendation (Claude):** B4 as the main rule, B2 as a secondary table.
- **Critical test of B4:** (1) the upper bound credits points that are wrong for that point but
  undecidable with this reference (no tree cover or cerrado subtype recorded) [L]; (2) for savanna
  the interval will be wide and no ranking of global products will be possible; (3) bounds on user's
  accuracy and area need per-class rules fixed in the script before results; (4) four relation
  shares per product and class add reporting load.
- **Decision:** **B4 as the main rule, B2 as a secondary table.** Decided by M. Barroso,
  2026-12-04 (decision card), choosing Claude's recommendation. No comparison result existed.
- **Still open before freezing:** the `[check]` items of `02` §9; per-class bound rules for user's accuracy and area, to be
  written in the analysis script before results.

### D09. No-data rules for JRC GFC2020 and GPW

- **Decided by:** M. Barroso, 2026-12-04, on a proposal by Claude, after the GEE inspection (`01` §4).
  No comparison result existed.
- **Rule:** JRC is extracted with `unmask(0, false)`: pixels outside the image footprint count as
  not forest. GPW pixels with no data count as "other" (0) in the main analysis; in a sensitivity
  analysis the points falling on them are excluded for GPW.
- **Why:** JRC had no data in 15–34 % of the 300 m samples per supercarta and GPW in 42 % of SC-20-Z
  [O, `summary_nodata.csv`]. Excluding them would change the denominator of these two products only.
- **Implementation (v0.4.1):** the extraction exports raw values (−1 = no data) and the accuracy
  script applies this rule; the result is the same as extracting with `unmask(0, false)`, and the
  number of no-data points stays visible.
- **Critical test:** (1) if the JRC gaps hide forest (e.g. missing tiles), the rule converts it into
  omission errors of JRC; the paper describes the footprint only as GAUL land, without a no-data
  code [D, Bourgoin et al. 2026], so the meaning of the gaps is [H]; (2) GPW's mask in SC-20-Z
  probably covers forest [H]; if it covers unmapped grassland, "other" biases GPW pasture accuracy
  downward; the sensitivity analysis shows by how much.

### D10. Overall accuracy only under B2 (answers Q1)

- **Decided by:** M. Barroso, 2026-12-04 (decision card), choosing Claude's recommendation (option A
  of Q1). No comparison result existed; `accuracy.py` had run only on synthetic data.
- **Rule:** overall accuracy is reported only from the level-1 grouping (B2). Under B4, producer's
  and user's accuracy are reported per class of interest; no overall B4 figure. The frozen
  crosswalk files are unchanged.
- **Why:** the frozen matrix defines relations only for the four classes of interest; "Other" ×
  "Other" cells would fall to disjoint (rule 5) and bias an overall B4 figure downward.
- **Critical test:** (1) B2 overall is a coarser measure (four groups), so it hides level-2
  confusion (e.g. savanna × grassland within N); the level-2 cross-tabulation and B4 per class
  show it; (2) a reviewer expecting one overall figure under the main rule gets it only under the
  secondary rule, which must be said wherever overall accuracy is quoted.

### D07 addendum (2026-12-04, v0.3.6): pasture cells after reading the official legend PDF

- The col. 11 pasture definition (PDF supplied by M. Barroso) includes recently cleared land, early
  regeneration and small crop patches [D]. By rule 2 (definition against definition, already
  decided), pasture × shrub, × cropland and × bare become **overlaps** in every product; pasture ×
  GLC_FCS30D 10/11 (herbaceous cropland) is decided by this text, not by the GLC_FCS30D inventory
  seen earlier (`02` §9).
- **Critical test:** the change was made after the inventory of map values (no reference comparison)
  had been seen; it follows from a quoted definition and moves cells from disjoint to overlaps,
  which under B4 widens intervals without adding hits. A reviewer could argue that the clauses
  describe marginal cases; rule 2 takes definitions as written. Seen by M. Barroso before the freeze (2026-12-04).

## Open questions before results

| ID | Date | Question | Status |
|---|---|---|---|
| Q2 | 2026-12-04 | Treatment of savanna (class 4) after the first results: under the frozen crosswalk, savanna has a 0–1 B4 interval in every global product (`results/accuracy/REPORT.md` §4, §7). M. Barroso will review it after the initial analyses. Any change is **post-result**: new decision entry with reason and critical test, new crosswalk version and hashes, results reported alongside those under v0.3.6 (REPORT §8) | open (M. Barroso), post-result |
| Q1 | 2026-12-04 | `03` §5 asks for overall, user's and producer's accuracy. Under B4 the overall accuracy needs a relation for every reference × map cell, but the frozen matrix lists only the cells of the four classes of interest (Forest, Savanna, Pasture, Cropland); cells such as water × water or urban × built-up are not listed and would count as disjoint (rule 5), which would bias an overall B4 figure downward. Options: (A) overall accuracy only under B2 (level 1, fully defined), B4 per class only; no change to the frozen files; (B) add relations for the "Other" classes to the matrix, as a logged change made before any result. Found while writing `scripts/accuracy.py`; no comparison result existed. `accuracy.py` v0.4.5 implements (A) | decided: (A), see D10 |

---

## Crosswalk status

| Date | Status | Note |
|---|---|---|
| 2026-12-03 | DRAFT | `02` v0.2 |
| 2026-12-04 | **FROZEN** | Authorised by M. Barroso (decision card, 2026-12-04 17:13 UTC), after seeing the D07 addendum. No comparison result existed. Frozen files (as in the repository release v0.4.0): `docs/02_legend_crosswalk.md` version 0.3.6, sha256 `e5290e12cafee4911192aee8f31f8605068bc6190123465ecfc88d16e117d30f`; `crosswalk/relation_matrix_v0.3.6.csv`, sha256 `938d229f5a73f00a087c43a6266835fb1c050fc14ec68cb09e8675ddb4adac76` (the status line of `02` was changed to FROZEN before hashing) |
| 2026-12-04 | READY TO FREEZE | `02` v0.3.6: legend wording checked in the official PDF; JRC, GLAD definitions read; GLC_FCS30D definitions declared [L]; no-data rules decided (D09); pasture cells revised (D07 addendum). Freeze awaits M. Barroso |
| 2026-12-04 | DRAFT | `02` v0.3.5: pixel values, layers and grids read from GEE (`01` §4); value rules fixed; blockers left: GLC_FCS30D, GLAD and JRC definitions, MapBiomas legend wording, GPW/JRC no-data rules (`02` §9). GLC_FCS30D inventory seen before freezing (note in `02` §9) |
| 2026-12-04 | DRAFT | `02` v0.3.2: `02` §9 items 2–3 decided (overlaps; rule 2 kept); all method choices closed; freeze blocked only by `[check]` items (`02` §9) |
| 2026-12-04 | DRAFT | `02` v0.3.1: scoring rule B4 + B2 decided (D08); `02` §9 items 2–3 open |
| 2026-12-04 | DRAFT | `02` v0.3: two layers (D07); layer A cells drafted with quoted definitions; layer B open (D08); items for M. Barroso in `02` §9 |

## Findings to send to the MapBiomas Knowledge Base

| ID | Date | Finding | Sent? |
|---|---|---|---|
| F02 | 2026-12-04 | The collection 11 legend (PDF, sha256 `0f02156b…5367`) lists **Cerrado Rupestre** both in class 4 Savanna Formation ("Cerrado sensu stricto (Cerrado Denso, Típico, Ralo e Rupestre)") and in class 29 Rocky Outcrop (Cerrado: "também inclui … Cerrado Rupestre e Campo Rupestre") [D]. Which class the maps and the reference points use for cerrado rupestre is [L]. The same texts appear in the 10 m collection 4 legend [O]. | no |
| F01 | 2026-12-03 | In the **vector** file (2023-08-30) the supercarta names (`CARTA_2`) differ from the CSV names for **100 %** of the points (same `TARGETID`, identical coordinates), and match the IBGE/IMW 1:1,000,000 sheet of the location for only 0.3 % of the points (CSV: 93 %). The vector names refer to the wrong boxes: e.g. the box 63–60° W / 10–12° S is `SC-20-Z` in the CSV and `SC-21-Z` in the vector file [O]. Anyone selecting or reporting supercartas with the vector file gets wrong names. Supercartas are ~3° × 2° boxes (some larger). | no |
