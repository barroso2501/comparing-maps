# Legend crosswalk: class relations and scoring rule

**Version:** 0.3.6 · **Updated:** 2026-12-04 · **Status: FROZEN on 2026-12-04 by M. Barroso** (`04`, crosswalk status). No comparison result existed at freezing. Any later change needs a new entry in `04` with the reason. Remaining gaps are declared [L] (§9).
Layer A (class relations, §5) is adopted as the method (D07); its cells are complete. Layer B (scoring rule, §6) is decided: **B4 bounds, with B2 as a secondary table** (D08).
By rule 1, this crosswalk is frozen (status changed to FROZEN, with date, in `04`) **before** any
comparison result is computed. The machine-readable version of layer A is
`crosswalk/relation_matrix_v0.3.6.csv`; if the two disagree, this document wins and the CSV is fixed.

**Change from v0.2.1:** the single "correct / acceptable / error" score (v0.2.1 §7) is replaced by
two separate layers (agreed with M. Barroso, 2026-12-04, D07):

- **Layer A, class relation:** what the *definitions* say about how a reference class and a product
  class relate. Four values, each cell backed by the quoted definitions.
- **Layer B, scoring rule:** how each relation enters the accuracy figures. A choice of method,
  kept apart so that it can be criticised, changed and tested in sensitivity without touching
  layer A.

## 1. Why two legend levels (decision D04, unchanged)

Global products have **no savanna class** and **no pasture class**. Savanna is split between
trees, shrub and grass by each product's own cover thresholds; pasture falls in grass-type classes
together with native grassland and open savanna. Level 1 (§2) is the comparison every product can
take; level 2 (§3) is the question of interest. Layer A (§5) now says, cell by cell, *why* a
product cannot answer level 2.

## 2. Level 1 classes

| Level 1 | Definition |
|---|---|
| **F** Forest | Natural woody vegetation with continuous canopy, incl. riparian, gallery, dry forest and cerradão |
| **N** Non-forest herbaceous-shrub vegetation | Savanna + native grassland + pasture (planted) |
| **C** Cropland | Temporary, semi-perennial and perennial crops |
| **O** Other | Water, built-up, bare, wetlands, forest plantation, everything else |

Reference points labelled **Not observed (27)** are excluded.

## 3. Level 2 classes and what "savanna" means here

| Level 2 | Reference codes (validation points; names in the CSV, codes from the KB table) |
|---|---|
| Forest | 3 Forest Formation; 6 Floodable Forest **[open, §8.2]** |
| Savanna | 4 Savanna Formation |
| Pasture | 15 Pasture |
| Cropland | 19 Temporary crop, 20 Sugar cane (old legend codes), 36 Perennial crop |
| Other | everything else (5, 9, 11, 12, 13, 23, 24, 25, 29, 30, 31, 32, 33, 50) |

Native grassland (12) is **Other** at level 2 and **N** at level 1.

**Savanna is an operational class, not the ecological concept.** Ecologically, savanna is a
physiognomic gradient between forest (full dominance of the woody layer) and grassland (full
dominance of the herbaceous layer). Each legend cuts that gradient at its own places:

| Gradient segment (Cerrado physiognomies) | MapBiomas class [D, legend col. 11] | IBGE (1992/2012) [check names; codes per class in §5.2] |
|---|---|---|
| Cerradão, dry forest, gallery/riparian forest | 3 Forest Formation | Savana Florestada (cerradão); forest classes |
| Cerrado sensu stricto: denso, típico, ralo, rupestre | **4 Savanna Formation** | Savana Arborizada |
| Parque de cerrado, veredas, palm stands, wet grasslands | 11 Wetland ("Campo Alagado e Área Pantanosa") | Savana Parque; others |
| Campo sujo, campo limpo | 12 Grassland ("Formação Campestre") | Savana Gramíneo-Lenhosa |

In this project, **"savanna" means MapBiomas class 4 and nothing else**; the term "savanna
grassland" is not used. Two consequences:

1. A reader trained on the IBGE system reads "Savana" as the whole gradient, cerradão to campo limpo.
   Every result table states the operational definition.
2. **Parque de cerrado is in class 11, not 4** [D, legend col. 11: "a matriz herbácea é intercalada
   com espécies arbóreas de savana (por exemplo, Parque de Cerrado)"]. The open end of the
   ecological savanna is therefore outside "savanna" here.

Tree cover of the class-4 physiognomies (Ribeiro & Walter 2008) [check]: cerrado denso ~50–70 %,
típico ~20–50 %, ralo ~5–20 %, rupestre ~5–20 %. If confirmed, every product threshold between 5 %
and 70 % (WorldCover 10 %, GLC_FCS30D 15 % and 40 %) **cuts through class 4**, which is why
savanna has no "contains" cell in any global product (§5).

## 4. Product classes → level 1

Unchanged from v0.2.1 except where layer A (§5) shows that a fixed grouping hides a relation.

| Level 1 | MapBiomas col. 11 (codes [O], `01` §4) | Esri | Dynamic World | WorldCover v100 | GLC_FCS30D |
|---|---|---|---|---|---|
| F | 3, 6 [§8.2] | Trees (2) | trees (1) | Tree cover (10) | closed forests (52, 62, 72, 82, 92); open forests (51, 61, 71, 81, 91) **[layer B decides]** |
| N | 4, 12, 15 | Rangeland (11) | grass (2), shrub_and_scrub (5) | Shrubland (20), Grassland (30) | 120–122, 130, 150, 152, 153 |
| C | 20, 39, 41, 46, 48, 62 (all agriculture classes found) | Crops (5) | crops (4) | Cropland (40) | 10, 11, 12, 20 |
| O | everything else, incl. 9 Forest plantation; **21 Mosaic of Uses [§8.3]** | Water, Flooded veg., Built, Bare, Snow, Clouds | water, flooded_vegetation, built, bare, snow_and_ice | 50–100 | 140, 181–187, 190, 200–202, 210, 220 |

Pixel values read from the assets (`01` §4) [O]: Esri Rangeland = **11**; Dynamic World `label`
0–8 as documented; MapBiomas codes as above; GLC_FCS30D 2020 = band `b21` [C].

**Values outside the legends (rule fixed before results):** Esri 3 and 6, GLC_FCS30D 0 (fill value),
and pixels with no data in any product are **not scored**: the point is excluded for that product and
the number of such points is reported. Exceptions proposed in §9 (GPW and JRC no-data).

Thematic products (binary):

| Product | Map class = 1 | Compared with reference |
|---|---|---|
| GPW | Cultivated grassland (1) | Pasture (15), level 2 |
| GPW | Cultivated (1) or natural/semi-natural (2) grassland | N, level 1 |
| JRC GFC2020 | Forest | F, level 1 |
| GLAD forest height 2020 | height ≥ 5 m [D] | F, level 1 |

## 5. Layer A: relation between class definitions

### 5.1 Values and reading rules

| Relation | Meaning (read from the reference class) |
|---|---|
| **equivalent (≡)** | Both definitions cover the same part of the cover gradient; no threshold of either cuts the other |
| **contains (⊃)** | The product class definition admits the **whole defined range** of the reference class (by explicit mention, or because the reference range lies inside the product's thresholds), and admits more |
| **overlaps (∩)** | A threshold or criterion of the product **cuts through** the defined range of the reference class: part of it goes to this product class, part to another. Also used when the product class is narrower than the reference class |
| **disjoint (∅)** | The definitions are incompatible on the cover dimension |

Reading rules (agreed with M. Barroso, 2026-12-04, D07):

1. **Cover dimension.** The relation is judged on land cover (life form, cover fraction, height).
   The lack of a *use* class (planted pasture, crop type) is a limitation of the product, not an
   error: pasture × grass-type class = contains.
2. **Definition against definition, not instance against instance.** The reference class is taken
   as its legend defines it. Atypical instances (a pasture with scattered remnant trees, a
   shrub-invaded pasture) do not change the cell. Example: Pasture × WorldCover Tree cover is
   disjoint, although a pasture with ≥ 10 % tree canopy is Tree cover by WorldCover's definition.
   Confirmed by M. Barroso, 2026-12-04.
3. **The reference definitions are those of the MapBiomas collection 11 legend** (Cerrado text where
   the legend differs by biome). The points were interpreted earlier, with the legend of an older
   collection; whether the definitions changed between that collection and col. 11 is [L].
   M. Barroso checked on the MapBiomas platform that the Landsat (30 m) and Sentinel (10 m) maps
   use the same native vegetation classes [O, M. Barroso, 2026-12-04]. This supports using one set
   of native-class definitions across MapBiomas products; it does not close the [L] on older
   collections.
4. Where a product publishes **no class definition** (GLC_FCS30D: names and thresholds only), the
   cell is judged on the class name and thresholds, tagged [C], and the missing definition is
   declared [L]. Under B4 such cells are set to **overlaps**, never "contains", unless the reference
   definition alone decides them (conservative: they widen the interval instead of adding hits).
5. Every cell not listed below is **disjoint**.

### 5.2 Definitions used (sources in §10)

**Reference (MapBiomas legend, collection 11)** [D]:

| Code | Definition (quoted, Portuguese) |
|---|---|
| 3 Forest Formation | "Tipos de vegetação caracterizados pela predominância de espécies arbóreas que formam um dossel contínuo" (Cerrado: matas ciliares, de galeria, secas, cerradão) |
| 4 Savanna Formation | "Tipos de vegetação com uma estratificação distinta de estrato arbóreo, arbustivo e herbáceo"; "diferentes fisionomias de Cerrado sensu stricto (Cerrado Denso, Típico, Ralo e Rupestre)"; "A classe também pode incluir áreas nativas de Cerrado sensu stricto passíveis de uso pastoril, desde que mantenham sua estrutura e composição natural" (IBGE: Sa, Ta) |
| 11 Wetland | "a matriz herbácea é intercalada com espécies arbóreas de savana (por exemplo, Parque de Cerrado)"; veredas, palm stands, wet grassland |
| 12 Grassland | "Vegetação aberta dominada por espécies herbáceas, com cobertura arbórea mínima ou inexistente" (campo sujo, campo limpo) |
| 15 Pasture | "Áreas de pastagem plantadas, diretamente relacionadas à atividade agropecuária. As áreas de pastagem natural, por sua vez, são predominantemente caracterizadas como formações campestres ou campo alagado […]. Podem ocorrer áreas desmatadas recentemente, sem ainda ter iniciado a atividade agropecuária. Pode conter também áreas em estágios iniciais de regeneração. Pequenas áreas agrícolas podem estar contidas." |
| 19 Temporary crop | "cultivos agrícolas de curta ou média duração" (code 19 = old legend; sugar cane separate as 20) |
| 36 Perennial crop | "cultivos agrícolas de ciclo vegetativo longo (mais de um ano)" |
| 9 Forest plantation | "Espécies arbóreas plantadas para fins comerciais (ex. pinus, eucalipto, araucária)" |

Wording checked against the official PDF supplied by M. Barroso (sha256 `0f02156b…5367`) [D]. IBGE
correspondences given in the PDF: 3 (Cerrado) Td, Fa, Fb, Fm, Fs, Cb, Cm, Cs; 4 Sa, Ta; 11 Pa, **Sp**
(Savana Parque); 12 Sg, Tp, Tg. No class carries a numeric cover threshold [D].

Further points from the PDF that bear on the matrix [D]:
- **Amazon class 3 includes "Savana Arborizada"**, burned or logged forest and secondary forest; the
  Amazon class 4 is "Formação vegetal aberta com um estrato arbustivo e/ou arbóreo mais ou menos
  desenvolvido, estrato herbáceo sempre presente". In SC-20-Z (1 savanna point) this hardly matters.
- **29 Rocky outcrop (Cerrado) "também inclui … Cerrado Rupestre e Campo Rupestre"**, while class 4
  lists Cerrado Rupestre too: the legend places cerrado rupestre in two classes (finding F02, `04`).
- **25 Other non-vegetated (Cerrado) includes "terras cultiváveis fora do período de cultivo"**:
  fallow cropland can be mapped as 25.
- **Pasture (15) is broader than "planted pasture"**: recently cleared land, early regeneration and
  small crop patches can be in it. This changes three cells by rule 2 (§5.3: pasture × shrub, ×
  cropland, × bare).
- The **MapBiomas 10 m collection 4 legend** has the same native-vegetation texts as collection 11
  (word-by-word comparison of the two PDFs, sha256 `31c57068…94e4`) [O], confirming the observation of
  M. Barroso (D07); its crop classes are only "Lavoura Temporária" (19) and "Lavoura Perene" (36).

**WorldCover v100** [D, Product User Manual v1.0, Table 2]:
- *Tree cover (10):* "any geographic area dominated by trees with a cover of 10% or more. Other land
  cover classes (shrubs and/or herbs in the understorey, built-up, permanent water bodies, …) can be
  present below the canopy, even with a density higher than trees. Areas planted with trees for
  afforestation purposes and plantations (e.g. oil palm, olive trees) are included … also includes
  tree covered areas seasonally or permanently flooded with fresh water except for mangroves."
- *Shrubland (20):* "dominated by natural shrubs having a cover of 10% or more … less than 5 m tall.
  Trees can be present in scattered form if their cover is less than 10%. Herbaceous plants can
  also be present at any density."
- *Grassland (30):* "dominated by natural herbaceous plants … (grasslands, prairies, steppes,
  savannahs, pastures) with a cover of 10% or more, irrespective of different human and/or animal
  activities, such as: grazing, selective fire management etc. Woody plants (trees and/or shrubs)
  can be present assuming their cover is less than 10%. It may also contain uncultivated cropland
  areas (without harvest/ bare soil period) in the reference year."
- *Cropland (40):* "annual cropland that is sowed/planted and harvestable at least once within the
  12 months after the sowing/planting date … Note that perennial woody crops will be classified as
  the appropriate tree cover or shrub land cover type."
- *Herbaceous wetland (90):* "natural herbaceous vegetation (cover of 10% or more) that is
  permanently or regularly flooded".

**Dynamic World V1** [D, Brown et al. 2022, class descriptions]:
- *trees:* "Any significant clustering of dense vegetation, typically with a closed or dense canopy";
  examples include "Dense green shrubs", "Cluster of dense, tall vegetation within savannas",
  "Plantations such as apples, bananas, citrus, and rubber", "Swamp (dense/tall vegetation with no
  obvious water)".
- *grass:* "Open areas covered in homogenous grasses with little to no taller vegetation";
  examples include "Natural meadows and fields with sparse or no tree cover", "Open savanna with
  little to no tree cover", "**Pastures**".
- *shrub_and_scrub:* "Mix of small clusters of plants or individual plants dispersed on a landscape
  that shows exposed soil and rock"; examples include "Moderate to sparse cover of bushes, shrubs,
  and tufts of grass", "Savannas with very sparse grasses, trees, or other plants".
- *crops:* "Human planted/plotted cereals, grasses, and crops"; examples "Corn, wheat, soy, etc.",
  "Hay and fallow plots of structured land".
- *flooded_vegetation:* "Areas of any type of vegetation with obvious intermixing of water";
  example "Seasonally flooded areas that are a mix of grass/shrub/trees/bare ground".

**Esri / Impact Observatory, 9-class series (the GEE asset)** [D, GEE community catalog]:
- *Trees:* "Any significant clustering of tall (~15 feet or higher) dense vegetation, typically with a
  closed or dense canopy; examples: wooded vegetation, clusters of dense tall vegetation within
  savannas, plantations, swamp or mangroves (dense/tall vegetation with ephemeral water or canopy
  too thick to detect water underneath)."
- *Rangeland* (grass + scrub merged): "Open areas covered in homogeneous grasses with little to no
  taller vegetation; wild cereals and grasses with no obvious human plotting (i.e., not a plotted
  field); examples: natural meadows and fields with sparse to no tree cover, open savanna with few to
  no trees, parks/golf courses/lawns, pastures. Mix of small clusters of plants or single plants
  dispersed on a landscape that shows exposed soil or rock; scrub-filled clearings within dense
  forests that are clearly not taller than trees; examples: moderate to sparse cover of bushes,
  shrubs and tufts of grass, savannas with very sparse grasses, trees or other plants."
- *Crops:* "Human planted/plotted cereals, grasses, and crops not at tree height; examples: corn,
  wheat, soy, fallow plots of structured land."

**GLC_FCS30D** [D for names and thresholds only, GEE community catalog; full definitions [L],
user guide not reachable]: open forests "0.15<fc<0.4"; closed forests "fc>0.4"; 120–122 Shrubland;
130 Grassland; 150 Sparse vegetation, 152 Sparse shrubland, 153 Sparse herbaceous "fc<0.15";
10 Rainfed cropland; 11 Herbaceous cover cropland; 12 "Tree or shrub cover (Orchard) cropland";
20 Irrigated cropland; 181 Swamp, 182 Marsh, 183 Flooded flat.

### 5.3 Relation matrix: multi-class global products

Cells not listed are disjoint. "Basis" names the words of the definitions that decide the cell.

**WorldCover v100**

| Ref. | Product class | Relation | Basis | Tag |
|---|---|---|---|---|
| 3 Forest | Tree cover | ⊃ contains | continuous canopy is ≥ 10 % tree cover | [D]/[C] |
| 6 Floodable forest | Tree cover | ⊃ contains | "tree covered areas seasonally or permanently flooded" | [D] |
| 4 Savanna | Tree cover | ∩ overlaps | 10 % threshold cuts cerrado s.s. (denso/típico above, ralo partly below) | [D] + cover figures [check] |
| 4 Savanna | Shrubland | ∩ overlaps | trees < 10 %, shrubs ≥ 10 %: open cerrado ralo/rupestre | [D]/[C] |
| 4 Savanna | Grassland | ∩ overlaps | names "savannahs" but woody cover < 10 % | [D] |
| 11 Wetland | Herbaceous wetland; Grassland; Tree cover | ∩ overlaps | flooded herbaceous; parque de cerrado and veredas cut by the 10 % threshold | [D]/[C] |
| 12 Grassland | Grassland | ∩ overlaps | campo limpo; campo sujo with ≥ 10 % shrubs goes to Shrubland | [D]/[C] |
| 12 Grassland | Shrubland | ∩ overlaps | campo sujo | [D]/[C] |
| 15 Pasture | Grassland | ⊃ contains | "(… savannahs, pastures) … irrespective of … grazing" | [D] |
| 15 Pasture | Shrubland | ∩ overlaps | MapBiomas: "áreas em estágios iniciais de regeneração" | [D] (changed v0.3.6) |
| 15 Pasture | Cropland | ∩ overlaps | MapBiomas: "Pequenas áreas agrícolas podem estar contidas" | [D] (changed v0.3.6) |
| 15 Pasture | Bare / sparse (60) | ∩ overlaps | MapBiomas: "áreas desmatadas recentemente" | [D] (changed v0.3.6) |
| 19 Temporary crop | Cropland | ≡ equivalent | annual, harvested within 12 months | [D]/[C] |
| 19 Temporary crop | Grassland | ∩ overlaps | "may also contain uncultivated cropland areas … in the reference year" (fallow only) | [D] |
| 20 Sugar cane | Cropland | ⊃ contains | ratoon cane is harvested yearly; plant cane cycle 12–18 months [check] | [C] |
| 36 Perennial crop | Tree cover; Shrubland | ∩ overlaps | "perennial woody crops will be classified as the appropriate tree cover or shrub" | [D] |
| 9 Forest plantation | Tree cover | ⊃ contains | "plantations … are included in this class" | [D] |

Disjoint cells worth stating: 15 Pasture × Tree cover (rule 2; wooded pastures are instances,
not the definition); 12 × Tree cover ("cobertura arbórea
mínima" vs ≥ 10 %) [C]; 36 × Cropland (explicitly excluded) [D].

**Dynamic World V1** (annual mode of `label`)

| Ref. | Product class | Relation | Basis | Tag |
|---|---|---|---|---|
| 3 Forest | trees | ⊃ contains | "closed or dense canopy"; also "dense green shrubs", plantations | [D] |
| 6 Floodable forest | trees; flooded_vegetation | ∩ overlaps | "swamp … no obvious water" vs "obvious intermixing of water" | [D] |
| 4 Savanna | trees | ∩ overlaps | "cluster of dense, tall vegetation within savannas" | [D] |
| 4 Savanna | grass | ∩ overlaps | "open savanna with little to no tree cover" | [D] |
| 4 Savanna | shrub_and_scrub | ∩ overlaps | "savannas with very sparse grasses, trees, or other plants" | [D] |
| 11 Wetland | flooded_vegetation; grass | ∩ overlaps | "seasonally flooded areas … mix of grass/shrub/trees" | [D]/[C] |
| 12 Grassland | grass | ∩ overlaps | campo limpo: "natural meadows and fields with sparse or no tree cover" | [D] |
| 12 Grassland | shrub_and_scrub | ∩ overlaps | campo sujo: "bushes, shrubs, and tufts of grass" | [D]/[C] |
| 15 Pasture | grass | ⊃ contains | "Pastures" listed as an example | [D] |
| 15 Pasture | crops | ∩ overlaps (decided, §9.2) | "human planted/plotted … grasses"; "Hay"; MapBiomas "pequenas áreas agrícolas" | [D] |
| 15 Pasture | shrub_and_scrub; bare | ∩ overlaps | MapBiomas: early regeneration; recently cleared land | [D] (changed v0.3.6) |
| 19 Temporary crop | crops | ⊃ contains | "corn, wheat, soy"; "fallow plots of structured land" | [D] |
| 20 Sugar cane | crops | ⊃ contains | planted grass crop | [C] |
| 36 Perennial crop | trees | ∩ overlaps | "plantations such as apples, bananas, citrus, and rubber" | [D] |
| 36 Perennial crop | crops | ∩ overlaps | non-tree perennials (e.g. coffee) not covered by the trees examples | [C] |
| 9 Forest plantation | trees | ⊃ contains | plantations; wooded vegetation | [D]/[C] |

Correction to v0.2.1 §7: that version said the Dynamic World *grass* definition "does not mention
pastures". It does: "Pastures" is one of its examples in Brown et al. (2022) [D]. The v0.2.1 text
relied on the definitions as quoted by Venter et al. (2022).

**Esri / Impact Observatory (Rangeland series)**

| Ref. | Product class | Relation | Basis | Tag |
|---|---|---|---|---|
| 3 Forest | Trees | ⊃ contains | "tall (~15 feet or higher) dense vegetation … closed or dense canopy" | [D]/[C] |
| 6 Floodable forest | Trees; Flooded vegetation | ∩ overlaps | "swamp … ephemeral water" vs water "throughout a majority of the year" | [D] |
| 4 Savanna | Trees | ∩ overlaps | "clusters of dense tall vegetation within savannas" | [D] |
| 4 Savanna | Rangeland | ∩ overlaps | "open savanna with few to no trees"; "savannas with very sparse grasses, trees" | [D] |
| 11 Wetland | Flooded vegetation; Rangeland | ∩ overlaps | as Dynamic World | [D]/[C] |
| 12 Grassland | Rangeland | ⊃ contains | "natural meadows and fields with sparse to no tree cover" + scrub | [D] |
| 15 Pasture | Rangeland | ⊃ contains | "pastures" listed | [D] |
| 15 Pasture | Crops | ∩ overlaps (decided, §9.2) | "human planted/plotted … grasses" vs Rangeland "not a plotted field" | [D] |
| 15 Pasture | Bare ground | ∩ overlaps | MapBiomas: recently cleared land | [D] (changed v0.3.6) |
| 19 Temporary crop | Crops | ⊃ contains | "corn, wheat, soy, fallow plots" | [D] |
| 20 Sugar cane | Crops | ⊃ contains | "grasses, and crops not at tree height" | [C] |
| 36 Perennial crop | Trees; Crops | ∩ overlaps | "plantations" vs "crops not at tree height" | [D]/[C] |
| 9 Forest plantation | Trees | ⊃ contains | "plantations" | [D] |

**GLC_FCS30D** (no published class definitions found: the ESSD papers give names only, Zhang et al. 2021, 2024; the user guide could not be downloaded [L]. Cells judged on names and thresholds, rule 4)

| Ref. | Product class | Relation | Basis | Tag |
|---|---|---|---|---|
| 3 Forest | closed forests (fc > 0.4) | ⊃ contains | continuous canopy | [C] |
| 3 Forest | open forests (0.15 < fc < 0.4) | ∩ overlaps | MapBiomas gives no number for "dossel contínuo"; cerradão / cerrado denso boundary | [C] |
| 4 Savanna | open forests; closed forests; 120–122 shrubland; 130 grassland; 150/152/153 sparse | ∩ overlaps | 15 % and 40 % thresholds both cut cerrado s.s. | [C] |
| 12 Grassland | 130; 120–122; 150/153 | ∩ overlaps | campo limpo / sujo split by life form and cover | [C] |
| 11 Wetland | 181–183; 130 | ∩ overlaps | | [C] |
| 15 Pasture | 130 Grassland | ∩ overlaps | no definition [L]; overlaps, not contains (rule 4) | [C] |
| 15 Pasture | 10, 11 cropland | ∩ overlaps | decided by the **reference** definition ("pequenas áreas agrícolas"), not by the GLC_FCS30D inventory (note in §9) | [D] |
| 15 Pasture | 120–122 shrubland; 200 bare | ∩ overlaps | MapBiomas: early regeneration; recently cleared | [D] |
| 19, 20 crops | 10, 11, 20 | ⊃ contains | | [C] |
| 36 Perennial crop | 12 Orchard cropland | ⊃ contains | "Tree or shrub cover (Orchard) cropland" | [D]/[C] |
| 9 Forest plantation | forests | ∩ overlaps | no definition [L] | [C] |

### 5.4 MapBiomas collection 11 map

Diagonal cells are **equivalent** (same legend): 3, 6, 4, 11, 12, 15, 9. Reference 19 (old legend)
≡ the union of the col. 11 temporary-crop classes found in the supercartas: 39 soy, 41 other
temporary, 62 cotton (40 rice, if present); 20 ≡ 20; 36 ≡ 46 coffee, 48 other perennial (35, 47 if
present) [O codes, `01` §4]. Off-diagonal: map **21 Mosaic of Uses** × reference 15,
19, 20, 36 = overlaps ("não é possível distinguir claramente entre pastagem e agricultura") [D];
21 × 4 and 12 = overlaps (the class may include "regeneração natural em estágio inicial") [D]/[C];
map **25** × reference 19, 20 = overlaps ("terras cultiváveis fora do período de cultivo") [D].
The bias in favour of MapBiomas (rule 4) applies to every MapBiomas figure.

### 5.5 Thematic products

Definitions: GPW and JRC from the GEE catalog pages; JRC plantations from Bourgoin et al. (ESSD 18:1331,
2026); GLAD from the GLCLUC2020 product page (web text extraction, 2026-12-04) [D].

| Product class | Ref. | Relation | Basis |
|---|---|---|---|
| GPW cultivated grassland (1) | 15 Pasture | ⊃ contains [D] | "forage grasses and plants are planted and actively managed, including native grassland that is heavily managed" |
| GPW natural/semi-natural grassland (2) | 12 Grassland | ∩ overlaps [D]/[C] | GPW splits native grassland by management intensity; heavily grazed campo goes to class 1 |
| GPW cultivated + natural grassland | 4 Savanna | ∩ overlaps | grassland extent admits up to 70 % woody cover [D, `01`] |
| JRC GFC2020 forest | 3 Forest | ⊃ contains [D] | canopy cover > 10 %, trees > 5 m, > 0.5 ha |
| JRC GFC2020 forest | 4 Savanna | ∩ overlaps [D] | same thresholds cut cerrado s.s. |
| JRC GFC2020 forest | 9 Forest plantation | ⊃ contains [D] | "Large-scale managed plantations for wood production are typically identified as forest areas" |
| JRC GFC2020 forest | 36 Perennial crop | ∅ disjoint [D] | "all plantations of relevant non-wood commodities, such as cocoa, coffee, oil palm, rubber" excluded (the paper reports overestimation in agroforestry) |
| GLAD forest height ≥ 5 m | 3 Forest | ⊃ contains [D]/[C] | "pixels with ≥ 5 m forest height as the 'forest' land cover class"; value = height in metres |
| GLAD forest height ≥ 5 m | 4 Savanna | ∩ overlaps [D]/[C] | taller cerrado s.s. reaches 5 m |
| GLAD forest height ≥ 5 m | 9 Forest plantation; 36 Perennial crop | ⊃ contains [C]; ∩ overlaps [C] | height only, no use criterion |

### 5.6 What layer A already shows (before any result)

- **Savanna (4) has no "equivalent" or "contains" cell in any global or thematic product.** Every
  product cuts the class with a cover threshold or a structure criterion [D]. Any figure of
  "savanna accuracy" for these products is therefore decided by layer B, not by the maps.
- **Pasture (15) is "contained"** in WorldCover Grassland, Dynamic World grass and Esri Rangeland:
  these products can be right about the *cover* of a pasture point but say nothing about its *use*.
- Forest (3) and the crop classes have contains/equivalent cells in every product: these are the
  classes where an accuracy comparison across products is meaningful.

## 6. Layer B: scoring rule (decided: B4 main, B2 secondary; D08)

Four options. In all of them, **disjoint = miss**, the level-2 cross-tabulation (reference class ×
native product class, design-weighted) is always reported, and so is the **share of each relation**
per product and reference class.

| Option | Equivalent | Contains | Overlaps | What it measures |
|---|---|---|---|---|
| **B1 Strict** | hit | miss | miss | Whether the product maps the reference class *as such* |
| **B2 Level 1 only** | hit | hit only at level 1 | hit only at level 1 | The v0.2 design: level-2 accuracy only for MapBiomas; global products judged with the fixed level-1 grouping (§4) |
| **B3 Inclusive** | hit | hit | miss | Whether the product's class *admits* the reference class |
| **B4 Bounds** | hit | hit | **miss in the lower bound, hit in the upper bound** | An interval [lower, upper] per product and class; its width is the share of points the definitions cannot decide |

**Critique.**

- **B1** gives the global products ~0 for savanna and pasture *by construction*: it measures their
  legends, not their maps. Uninformative.
- **B2** is simple and comparable with the literature, but the fixed grouping hides relations:
  WorldCover Tree cover on a cerrado típico point (true by WorldCover's definition) is a level-1 error
  (F vs N), while WorldCover Shrubland on a pasture point (disjoint) is a level-1 hit (N vs N).
- **B3** rewards broad classes: Rangeland "contains" both grassland and pasture, so a product that
  maps all open vegetation as Rangeland scores well on both. Overlaps count as misses, which
  penalises a product for where it puts its threshold, not for mapping badly. For savanna, B3 = B1.
- **B4** makes no arbitrary choice for overlap cells and keeps one denominator for all products.
  A sceptic will say: (i) the upper bound counts as a hit WorldCover Grassland on a cerrado denso
  point, which is wrong for that point; we cannot tell, because the reference records no tree
  cover or cerrado subtype [L]; (ii) for savanna the interval will be wide (lower ≈ 0, upper ≈ the
  share of natural vegetation), and no product ranking will be possible. Answer: that is the
  result, and B4 states it instead of hiding it in a choice of rule. (iii) Bounds on producer's
  accuracy are straightforward; bounds on user's accuracy and area estimates need a defined rule
  per product class [C], to be written in the analysis script before results.
- In all options, "contains" is a hit only on the cover dimension. The **share of "contains" hits**
  must be reported next to accuracy (the "uninformative class" objection of v0.2.1 §7).

**Decision (M. Barroso, 2026-12-04, D08), as recommended by Claude:** **B4 as the main rule**, with B2 as a secondary table for comparability
with other studies. Precedent: fuzzy accuracy assessment with MAX/RIGHT operators (Gopal &
Woodcock 1994) [check]; B4 is the same idea with relations taken from the definitions instead of an
interpreter's linguistic scale.

## 7. Point-to-pixel rule

- **Reference unit:** one Landsat pixel (30 m) per point, located by `LON`/`LAT` of the CSV
  (identical to the vector geometry, D06).
- **30 m products** (MapBiomas, GLC_FCS30D, GPW, GLAD): the pixel containing the point.
- **10 m products** (Esri, Dynamic World, WorldCover, JRC): the **majority class of the 3×3 window**
  centred on the pixel containing the point; ties → class of the centre pixel. Sensitivity: centre
  pixel only.
- No product grid aligns with the MapBiomas col. 11 grid (`01` §4) [O]; the rule is applied in each
  product's own grid, without resampling.

## 8. Open choices (carried from v0.2.1 §5)

1. ~~Where savanna-like tree cover counts~~ and ~~GLC_FCS30D open forests~~: **closed by layer A**
   (overlaps), with the effect decided by layer B.
2. **Floodable Forest (6):** Forest in the main analysis; sensitivity without it (unchanged
   proposal). Layer A: contains (WorldCover), overlaps (Dynamic World, Esri).
3. **MapBiomas Mosaic of Uses (21):** overlaps with 15, 19, 20, 36, 4, 12 (§5.4). Under B4 it widens
   the MapBiomas interval; report the share of points in 21.
4. Esri Rangeland and Dynamic World shrub_and_scrub have no cover thresholds [D, Venter et al. 2022];
   their cells are judged on the examples in the definitions.

## 9. Decisions and blockers before freezing

**Decisions by M. Barroso (2026-12-04), all closed:** scoring rule B4 + B2 secondary (D08); pasture ×
crops in Dynamic World and Esri = overlaps; rule 2 (definition against definition) kept (D07);
no-data rules (D09): **JRC** extracted with `unmask(0, false)`, outside the footprint = not forest;
**GPW** no data = "other" (0) in the main analysis, points excluded in a sensitivity analysis.

**Source checks, all closed:** pixel values, layers and grids (GEE inspection, `01` §4); MapBiomas
col. 11 wording (official PDF); JRC plantations and GLAD threshold (§5.5).

**Gaps declared, not blocking [L]:** GLC_FCS30D publishes no class definitions that we could reach
(cells [C], rule 4); meaning of the GPW mask; whether the reference interpreters used the col. 11
definitions (rule 3); Esri values 3 and 6.

**Note on GLC_FCS30D class 11 (seen before the freeze, recorded for transparency).** In the inventory,
class 11 "Herbaceous cover cropland" is the most frequent GLC_FCS30D class in all four supercartas,
while 130 Grassland is almost absent in the Cerrado boxes [O, `summary_values.csv`]. This suggests [H]
that GLC_FCS30D labels much planted pasture as herbaceous cropland. The cell 15 Pasture × 10/11 was
set to **overlaps from the MapBiomas pasture definition** ("pequenas áreas agrícolas podem estar
contidas"), which applies to every product's cropland class, not from this inventory. A reviewer may
still ask whether the inventory influenced the reading; this note is the answer on record. Under B4
the consequence is a wide pasture interval for GLC_FCS30D, not a hit.

**Changes in v0.3.6 that M. Barroso has not yet seen:** pasture × shrub, × cropland and × bare
became **overlaps** in every product, because the official pasture definition includes early
regeneration, small crop patches and recently cleared land (§5.2). Under B4 these widen the pasture
intervals; they add no hit to the lower bound.

## 10. Sources of the class definitions (accessed 2026-12-04)

| Product | Source | How read |
|---|---|---|
| MapBiomas col. 11 | "Descrição das classes da legenda da Coleção 11 do MapBiomas Brasil" (PDF, supplied by M. Barroso, sha256 `0f02156bd0e70ec99654d5b390e68b3444b02df9a0f7dab72b8157bfaba85367`); public copy at https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/DESCRICAO_DA_LEGENDA_MAPBIOMAS_BRASIL_COLECAO_11_PDF.pdf | PDF read |
| MapBiomas 10 m col. 4 | "Descrição detalhada de legenda Cobertura 10m Col4" (PDF, supplied by M. Barroso, sha256 `31c57068b9b22babbde7620111c05ed7183276518da95253e92d045eef2a94e4`) | PDF read; compared with col. 11 |
| WorldCover v100 | Product User Manual v1.0, Table 2, https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/docs/WorldCover_PUM_V1.0.pdf (sha256 `1fa66044…41f8`) | PDF downloaded and read |
| Dynamic World V1 | Brown et al. 2022, *Scientific Data* 9:251, https://pmc.ncbi.nlm.nih.gov/articles/PMC9184477 (class descriptions table); label values: GEE catalog `GOOGLE_DYNAMICWORLD_V1` | Web text extraction |
| Esri 9-class series | GEE community catalog, https://gee-community-catalog.org/projects/S2TSLULC/ | Web text extraction; Impact Observatory's own documentation not read [check] |
| GLC_FCS30D | GEE community catalog (names and thresholds); Zhang et al. 2021 (ESSD 13:2753) and 2024 (ESSD 16:1353): names only; user guide https://zenodo.org/records/8239305 not downloadable from here | [L] definitions |
| JRC GFC2020 | GEE catalog `JRC/GFC2020/V4`; Bourgoin et al. 2026, ESSD 18:1331, https://essd.copernicus.org/articles/18/1331/2026/ | Web text extraction |
| GLAD forest height 2020 | https://glad.geog.umd.edu/dataset/GLCLUC2020 | Web text extraction |
| GPW | GEE catalog `projects/global-pasture-watch/assets/ggc-30m/v1/grassland_c` | Web text extraction |
| Cerrado physiognomies | Ribeiro & Walter (2008), *Cerrado: ecologia e flora* | not read in this version [check] |
