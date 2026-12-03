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
- **Pending:** freeze `02` (choices §5.1–5.4; class values `[check]`) before any result.
- **Under discussion (2026-12-03):** M. Barroso proposed scoring each (reference, product) class
  pair as correct / acceptable / error from the product's own definitions (`02` §7). If adopted, it
  replaces the fixed level-1 grouping and closes choices §5.1 and §5.4.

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

---

## Crosswalk status

| Date | Status | Note |
|---|---|---|
| 2026-12-03 | DRAFT | `02` v0.2 |

## Findings to send to the MapBiomas Knowledge Base

| ID | Date | Finding | Sent? |
|---|---|---|---|
| F01 | 2026-12-03 | In the **vector** file (2023-08-30) the supercarta names (`CARTA_2`) differ from the CSV names for **100 %** of the points (same `TARGETID`, identical coordinates), and match the IBGE/IMW 1:1,000,000 sheet of the location for only 0.3 % of the points (CSV: 93 %). The vector names refer to the wrong boxes: e.g. the box 63–60° W / 10–12° S is `SC-20-Z` in the CSV and `SC-21-Z` in the vector file [O]. Anyone selecting or reporting supercartas with the vector file gets wrong names. Supercartas are ~3° × 2° boxes (some larger). | no |
