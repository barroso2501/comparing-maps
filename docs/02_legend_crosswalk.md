# Legend crosswalk: class relations and scoring rule

**Version:** 0.3.4 · **Updated:** 2026-12-04 · **Status: DRAFT, NOT FROZEN. All method choices closed; freeze blocked only by the [check] items in §9.**
Layer A (class relations, §5) is adopted as the method (D07); its cells are a draft until the
`[check]` items are closed. Layer B (scoring rule, §6) is decided: **B4 bounds, with B2 as a secondary table** (D08).
By rule 1, this crosswalk is frozen (status changed to FROZEN, with date, in `04`) **before** any
comparison result is computed. The machine-readable version of layer A is
`crosswalk/relation_matrix_v0.3.csv`; if the two disagree, this document wins and the CSV is fixed.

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

| Gradient segment (Cerrado physiognomies) | MapBiomas class [D, legend col. 11] | IBGE (1992/2012) [check] |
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

| Level 1 | MapBiomas col. 11 [check codes] | Esri | Dynamic World | WorldCover v100 | GLC_FCS30D |
|---|---|---|---|---|---|
| F | 3, 6 [§8.2] | Trees | trees | Tree cover (10) | closed forests (52, 62, 72, 82, 92); open forests (51, 61, 71, 81, 91) **[layer B decides]** |
| N | 4, 12, 15 | Rangeland | grass, shrub_and_scrub | Shrubland (20), Grassland (30) | 120–122, 130, 150, 152, 153 |
| C | all agriculture classes | Crops | crops | Cropland (40) | 10, 11, 12, 20 |
| O | everything else, incl. 9 Forest plantation; **21 Mosaic of Uses [§8.3]** | Water, Flooded veg., Built, Bare, Snow, Clouds | water, flooded_vegetation, built, bare, snow_and_ice | 50–100 | 140, 181–187, 190, 200–202, 210, 220 |

Pixel values for Esri are [check]: the catalog gives Rangeland as 11 (class value) and 9
(remapped value) [O, catalog page 2026-12-04]. Dynamic World `label`: water 0, trees 1, grass 2,
flooded_vegetation 3, crops 4, shrub_and_scrub 5, built 6, bare 7, snow_and_ice 8 [D, GEE catalog].

Thematic products (binary):

| Product | Map class = 1 | Compared with reference |
|---|---|---|
| GPW | Cultivated grassland (1) | Pasture (15), level 2 |
| GPW | Cultivated (1) or natural/semi-natural (2) grassland | N, level 1 |
| JRC GFC2020 | Forest | F, level 1 |
| GLAD forest height 2020 | height ≥ threshold [check] | F, level 1 |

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
4. A cell is **[check]** when the product definition was not read in the official source in this
   version (GLC_FCS30D, GPW, JRC, GLAD); such cells cannot be frozen.
5. Every cell not listed below is **disjoint**.

### 5.2 Definitions used (sources in §10)

**Reference (MapBiomas legend, collection 11)** [D]:

| Code | Definition (quoted, Portuguese) |
|---|---|
| 3 Forest Formation | "Tipos de vegetação caracterizados pela predominância de espécies arbóreas que formam um dossel contínuo" (Cerrado: matas ciliares, de galeria, secas, cerradão) |
| 4 Savanna Formation | "Tipos de vegetação com uma estratificação distinta de estrato arbóreo, arbustivo e herbáceo"; "diferentes fisionomias de Cerrado sensu stricto (Cerrado Denso, Típico, Ralo e Rupestre)" |
| 11 Wetland | "a matriz herbácea é intercalada com espécies arbóreas de savana (por exemplo, Parque de Cerrado)"; veredas, palm stands, wet grassland |
| 12 Grassland | "Vegetação aberta dominada por espécies herbáceas, com cobertura arbórea mínima ou inexistente" (campo sujo, campo limpo) |
| 15 Pasture | "Áreas de pastagem plantadas, diretamente relacionadas à atividade agropecuária" |
| 19 Temporary crop | "cultivos agrícolas de curta ou média duração" (code 19 = old legend; sugar cane separate as 20) |
| 36 Perennial crop | "cultivos agrícolas de ciclo vegetativo longo (mais de um ano)" |
| 9 Forest plantation | "Espécies arbóreas plantadas para fins comerciais (ex. pinus, eucalipto, araucária)" |

No class carries a numeric cover threshold ("dossel contínuo", "cobertura arbórea mínima") [D].
The Amazon text of class 3 was not read [check].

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

**GLC_FCS30D** [D for names and thresholds only, GEE community catalog; full definitions [check],
user guide not accessed]: open forests "0.15<fc<0.4"; closed forests "fc>0.4"; 120–122 Shrubland;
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
| 19 Temporary crop | Cropland | ≡ equivalent | annual, harvested within 12 months | [D]/[C] |
| 19 Temporary crop | Grassland | ∩ overlaps | "may also contain uncultivated cropland areas … in the reference year" (fallow only) | [D] |
| 20 Sugar cane | Cropland | ⊃ contains | ratoon cane is harvested yearly; plant cane cycle 12–18 months [check] | [C] |
| 36 Perennial crop | Tree cover; Shrubland | ∩ overlaps | "perennial woody crops will be classified as the appropriate tree cover or shrub" | [D] |
| 9 Forest plantation | Tree cover | ⊃ contains | "plantations … are included in this class" | [D] |

Disjoint cells worth stating: 15 Pasture × Tree cover and × Shrubland (rule 2; wooded or
shrub-invaded pastures are instances, not the definition); 12 × Tree cover ("cobertura arbórea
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
| 15 Pasture | crops | ∩ overlaps (decided, §9.2) | "human planted/plotted … grasses"; "Hay" | [D] |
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
| 19 Temporary crop | Crops | ⊃ contains | "corn, wheat, soy, fallow plots" | [D] |
| 20 Sugar cane | Crops | ⊃ contains | "grasses, and crops not at tree height" | [C] |
| 36 Perennial crop | Trees; Crops | ∩ overlaps | "plantations" vs "crops not at tree height" | [D]/[C] |
| 9 Forest plantation | Trees | ⊃ contains | "plantations" | [D] |

**GLC_FCS30D** (all cells [check] until the user guide is read)

| Ref. | Product class | Relation | Basis | Tag |
|---|---|---|---|---|
| 3 Forest | closed forests (fc > 0.4) | ⊃ contains | continuous canopy | [C] [check] |
| 3 Forest | open forests (0.15 < fc < 0.4) | ∩ overlaps | MapBiomas gives no number for "dossel contínuo"; cerradão / cerrado denso boundary | [C] [check] |
| 4 Savanna | open forests; closed forests; 120–122 shrubland; 130 grassland; 150/152/153 sparse | ∩ overlaps | 15 % and 40 % thresholds both cut cerrado s.s. | [C] [check] |
| 12 Grassland | 130; 120–122; 150/153 | ∩ overlaps | campo limpo / sujo split by life form and cover | [C] [check] |
| 11 Wetland | 181–183; 130 | ∩ overlaps | | [C] [check] |
| 15 Pasture | 130 Grassland | ⊃ contains | whether 130 admits managed pasture | [check] |
| 15 Pasture | 10, 11 cropland | [check] | whether sown pasture can fall in herbaceous cropland | [check] |
| 19, 20 crops | 10, 11, 20 | ⊃ contains | | [C] [check] |
| 36 Perennial crop | 12 Orchard cropland | ⊃ contains | "Tree or shrub cover (Orchard) cropland" | [D]/[C] |
| 9 Forest plantation | forests | [check] | whether plantations are forest | [check] |

### 5.4 MapBiomas collection 11 map

Diagonal cells are **equivalent** (same legend): 3, 6, 4, 11, 12, 15, 9. Reference 19 (old legend)
≡ the union of the col. 11 temporary-crop classes (soy, rice, cotton, other temporary) and 36 ≡ the
union of the perennial classes [check codes]. Off-diagonal: map **21 Mosaic of Uses** × reference 15,
19, 20, 36 = overlaps ("não é possível distinguir claramente entre pastagem e agricultura") [D];
21 × 4 and 12 = overlaps (the class may include "regeneração natural em estágio inicial") [D]/[C].
The bias in favour of MapBiomas (rule 4) applies to every MapBiomas figure.

### 5.5 Thematic products

Definitions read on the GEE catalog pages on 2026-12-04 (web text extraction) [D] for GPW and JRC;
GLAD not read [check].

| Product class | Ref. | Relation | Basis |
|---|---|---|---|
| GPW cultivated grassland (1) | 15 Pasture | ⊃ contains [D] | "forage grasses and plants are planted and actively managed, including native grassland that is heavily managed" |
| GPW natural/semi-natural grassland (2) | 12 Grassland | ∩ overlaps [D]/[C] | GPW splits native grassland by management intensity; heavily grazed campo goes to class 1 |
| GPW cultivated + natural grassland | 4 Savanna | ∩ overlaps | grassland extent admits up to 70 % woody cover [D, `01`] |
| JRC GFC2020 forest | 3 Forest | ⊃ contains [D] | canopy cover > 10 %, trees > 5 m, > 0.5 ha |
| JRC GFC2020 forest | 4 Savanna | ∩ overlaps [D] | same thresholds cut cerrado s.s. |
| JRC GFC2020 forest | 9 Forest plantation; 36 Perennial crop | ∅ disjoint [D] / [check] | excludes land "predominantly used for agriculture", incl. plantations (cocoa, coffee, oil palm, rubber…); whether timber plantations are excluded [check] |
| GLAD forest height ≥ threshold | 3 Forest; 4 Savanna | ⊃ [check]; ∩ [H] | |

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
- Whether the 10 m grids align with the 30 m Landsat grid is [check].

## 8. Open choices (carried from v0.2.1 §5)

1. ~~Where savanna-like tree cover counts~~ and ~~GLC_FCS30D open forests~~: **closed by layer A**
   (overlaps), with the effect decided by layer B.
2. **Floodable Forest (6):** Forest in the main analysis; sensitivity without it (unchanged
   proposal). Layer A: contains (WorldCover), overlaps (Dynamic World, Esri).
3. **MapBiomas Mosaic of Uses (21):** overlaps with 15, 19, 20, 36, 4, 12 (§5.4). Under B4 it widens
   the MapBiomas interval; report the share of points in 21.
4. Esri Rangeland and Dynamic World shrub_and_scrub have no cover thresholds [D, Venter et al. 2022];
   their cells are judged on the examples in the definitions.

## 9. To be decided by M. Barroso before freezing

1. ~~Scoring rule~~: **decided**, B4 + B2 secondary (D08).
2. ~~Pasture × Crops in Dynamic World and Esri~~: **decided, overlaps** (M. Barroso, 2026-12-04,
   D07). Both definitions include "planted/plotted … grasses" (Dynamic World also "Hay").
3. ~~Rule 2 of §5.1~~: **decided, kept** (M. Barroso, 2026-12-04, D07). Pasture × WorldCover Tree
   cover is disjoint; pasture points mapped as Tree cover are reported separately in the
   cross-tabulation.

**All method choices are closed.** What still blocks the freeze (rule 4 of §5.1: a [check] cell
cannot be frozen):

1. Pixel values read from the GEE assets in the four supercartas (Esri Rangeland 9 or 11; MapBiomas
   col. 11 crop codes and 2020 band of the col. 11 asset; GLC_FCS30D band for 2020) (`01` §3); script
   `scripts/gee_inspect_assets.js`, not yet run.
2. Official definitions of GLC_FCS30D (user guide) and GLAD forest height; JRC treatment of timber
   plantations (§5.3, §5.5).
3. Wording of the MapBiomas col. 11 legend quotes against the PDF (§10).

Cells tagged only [C] (judgement on definitions without numbers) do not block the freeze; they are
listed for sensitivity. Ribeiro & Walter cover figures (§3) are context, not a cell basis, and do
not block it either.

## 10. Sources of the class definitions (accessed 2026-12-04)

| Product | Source | How read |
|---|---|---|
| MapBiomas col. 11 | "Descrição da legenda MapBiomas Brasil Coleção 11" (PDF), https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/DESCRICAO_DA_LEGENDA_MAPBIOMAS_BRASIL_COLECAO_11_PDF.pdf | Web text extraction (direct download blocked); quotes to be re-checked against the PDF [check wording] |
| WorldCover v100 | Product User Manual v1.0, Table 2, https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/docs/WorldCover_PUM_V1.0.pdf (sha256 `1fa66044…41f8`) | PDF downloaded and read |
| Dynamic World V1 | Brown et al. 2022, *Scientific Data* 9:251, https://pmc.ncbi.nlm.nih.gov/articles/PMC9184477 (class descriptions table); label values: GEE catalog `GOOGLE_DYNAMICWORLD_V1` | Web text extraction |
| Esri 9-class series | GEE community catalog, https://gee-community-catalog.org/projects/S2TSLULC/ | Web text extraction; Impact Observatory's own documentation not read [check] |
| GLC_FCS30D | GEE community catalog, https://gee-community-catalog.org/projects/glc_fcs/ (names and thresholds only); user guide https://zenodo.org/records/8239305 not accessed | [check] |
| Cerrado physiognomies | Ribeiro & Walter (2008), *Cerrado: ecologia e flora* | not read in this version [check] |
