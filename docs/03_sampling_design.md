# Sampling design: the MapBiomas validation points as common reference

**Version:** 0.2.1 · **Updated:** 2026-12-03 · Numbers in §4 come from
`scripts/select_supercartas.py` (outputs and input hashes in `results/supercarta_selection/`).
Details of the point set: `reference_snapshot/mapbiomas_kb_v0.12.2/11_pontos_validacao.md`.

## 1. The reference set [D/O, KB fact sheet]

- 85,152 points, stratified by **127 supercartas × 6 slope classes**; at least 500 points per
  supercarta; each point is one Landsat 30 m pixel labelled every year 1985–2022 by three
  interpreters (TVI, LAPIG/UFG), with agreement (`COUNT_`) and edge (`BORDA_`) flags.
- Published as a Zenodo data record (Parente et al. 2021, 10.5281/zenodo.5136666, CC BY 4.0); the
  methods paper is listed as "in preparation" [L].
- Two versions are distributed with different classes (revisions), weights and biome fields
  (KB fact sheet §7). They are **not interchangeable**.

## 2. Why supercartas, not a 500 km² area (D01)

- One point represents ~94 km² (median) [O, v0.1]. A 500 km² area holds ~5 points: no estimate is
  possible.
- The supercarta is the stratum of the design. Each holds 502–889 points [O], enough for per-class
  estimates with useful (if wide) intervals.
- **Results describe the supercarta, not the biome.** Four supercartas are case studies.

## 3. Version of the points

| Version | Status in this project |
|---|---|
| **CSV** (`mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv`, internal date 2024-08-20, sha256 `e0ad3451…3d35`) | **Adopted (D06).** Class **names**; revised labels; weights in 30 m pixels [O, KB]; "Treinamento" flag; `LON`/`LAT` correct and identical to the vector geometry for all 85,152 points [O]; supercarta names (`CARTA_2`) agree with the IBGE/IMW sheet of the location for 93 % of the points [O] |
| Vector (`mapbiomas_85k_points_validation.zip`, internal date 2023-08-30, zip sha256 `ee7ce4e2…addd`) | Not used. Class codes; `LON`/`LAT` attributes swapped (geometry correct); weight unit not confirmed [L]; no "Treinamento" flag; **`CARTA_2` names differ from the CSV for 100 % of the points** and match the location for 0.3 % [O] (F01) |

v0.2 selected the supercartas with the vector file. The same physical areas, with the same class
counts in 2020, are obtained with the CSV; only their names change (v0.2 → v0.2.1): SC-21-Z →
**SC-20-Z**, SC-23-X → **SE-22-V**, SB-22-Z → **SD-21-Z**, SE-22-Y → **SD-23-V** [O].

## 4. Supercarta selection (D05)

**Rule, fixed before any product was extracted:** year 2020; reference codes grouped as in
`02` §3 (Forest = 3 only, for counting); Not observed (27) excluded; the biome of a supercarta is the
biome of most of its points (`BIOMA_250K` of the CSV).

- **Cerrado:** rank supercartas by the *smallest* count among forest, savanna, pasture and
  cropland; take the top 2.
- **Amazon:** rank by the smaller of forest and pasture; take the top 1 (savanna and cropland are
  nearly absent in Amazon supercartas: median 1 and 0 points [O]).
- Ties: larger total of the ranked classes.

**Result and decision** (counts of points, 2020; in brackets, high-confidence points with
`COUNT_ = 3` and `BORDA_ = 0`; "Tr." = points flagged "Treinamento"):

| Supercarta | Biome | Selected by | Points | Forest | Savanna | Pasture | Cropland | Other | Tr. | Extent (lon / lat, °) |
|---|---|---|---|---|---|---|---|---|---|---|
| SE-22-V | Cerrado | rule (1st) | 726 | 131 (66) | 102 (21) | 286 (170) | 172 (114) | 35 (9) | 0 | −54 to −51 / −18 to −16 |
| SD-21-Z | Cerrado | rule (2nd) | 655 | 152 (87) | 100 (22) | 231 (143) | 118 (73) | 54 (15) | 6 | −57 to −54 / −16 to −14 |
| SD-23-V | Cerrado | **decision** | 734 | 82 (26) | 341 (61) | 118 (57) | 127 (77) | 66 (16) | 0 | −48 to −45 / −14 to −12 |
| SC-20-Z | Amazon | rule (1st) | 781 | 416 (376) | 1 (0) | 349 (286) | 3 (1) | 12 (4) | 223 | −63 to −60 / −12 to −10 |

- SE-22-V: SW Goiás / E Mato Grosso (Caiapônia, Mineiros, Alto Araguaia). SD-21-Z: central Mato
  Grosso (Chapada dos Guimarães, Rosário Oeste, Paranatinga, Diamantino); it holds 24 Amazon and 5
  Pantanal points. SD-23-V: western Bahia, NE Goiás and SE Tocantins (Correntina, São Desidério,
  Paranã, Cavalcante; MATOPIBA). SC-20-Z: Rondônia / NW Mato Grosso (Ji-Paraná, Rondolândia, Aripuanã).
- The two rule picks are **diagonal neighbours** with similar agricultural landscapes and few
  high-confidence savanna points (~21 each). SD-23-V was **added by decision** (M. Barroso,
  2026-12-03) to cover a savanna-rich region; it was 4th by the rule. Choosing it used the reference
  counts but no product result.
- Other Cerrado supercartas hold more savanna points than SD-23-V (e.g. SC-23-V, south Maranhão / north Tocantins: 402
  savanna, 203 high-confidence, 100 % Cerrado, but only 74 pasture points) [O, `supercarta_counts_2020.csv`].
- In SC-20-Z, savanna and cropland cannot be assessed. **223 of its 781 points (29 %) are flagged
  "Treinamento"** (110 forest, 108 pasture) [O]; if these were training samples of the MapBiomas
  map [H], they are not independent of it. Without them, 306 forest and 241 pasture points remain.
  The main MapBiomas result in SC-20-Z will be reported without them, with all points as sensitivity.
- In the Cerrado supercartas the flag is absent or negligible (0, 6, 0 points).

## 5. Analysis plan (to be scripted; not yet run)

1. **Extraction (GEE):** product class at each point of the four supercartas, by the point-to-pixel
   rule in `02` §6; export with product asset IDs and extraction date.
2. **Estimates per supercarta, design-based:** strata = slope classes (`DECLIVIDAD`) within the
   supercarta; inclusion probabilities from the chosen version (D06). Report overall, user's and
   producer's accuracy with 95 % confidence intervals, and error-adjusted class proportions.
   **No Kappa** (its use for accuracy assessment is discouraged in the literature, e.g. Pontius &
   Millones 2011 [check]); good-practice reference: Olofsson et al. 2014 [check].
3. **Level 1:** all products. **Level 2:** MapBiomas accuracy; for the global products, weighted
   cross-tabulation of reference level-2 classes × native product classes; GPW pasture as a binary
   map.
4. **Sensitivity analyses (pre-registered):** high-confidence points only (`COUNT_ = 3`,
   `BORDA_ = 0`); with and without "Treinamento" points (SC-20-Z); 10 m centre pixel instead of the 3×3
   majority; the open choices in `02` §8; the secondary scoring table B2 (`02` §6).
5. **Reporting:** every table states the reference bias in favour of MapBiomas (rule 4) and, by
   extension, of 30 m Landsat-based products [H] (`05`).

## 6. What a sceptical reviewer would attack

1. **Circularity:** the reference was produced by the same initiative, with the same legend and the
   same sensor scale, as one of the compared maps. Mitigation: declared; level 1 for fairness; no
   "winner" claim for MapBiomas.
2. **Reference error:** in the Cerrado only 41 % of savanna and 22 % of grassland point-years have
   three agreeing votes [O, KB]. Accuracy figures for savanna and pasture include reference error.
3. **Four supercartas** do not represent the biomes; selection by class abundance favours
   heterogeneous landscapes, where errors tend to be higher [H].
4. **Point vs. pixel scale:** a 30 m pixel against 10 m products (mitigated by the 3×3 rule).
5. **Independence:** "Treinamento" points (29 % of SC-20-Z), meaning undocumented [L]; also unknown whether the global
   products used any MapBiomas data for training [L].
