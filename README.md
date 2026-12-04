# comparing-maps

Pilot comparison of global and regional land use / land cover (LULC) products in Brazil, using
the **MapBiomas validation points** as a common reference.

| | |
|---|---|
| **Question** | How well do global and regional LULC products represent **forest, savanna, pasture and cropland** in selected areas of the Cerrado and the Amazon? |
| **Year** | 2020 |
| **Areas** | Four supercartas (the sampling strata of the MapBiomas validation points): SC-20-Z in the Amazon; SE-22-V, SD-21-Z and SD-23-V in the Cerrado (see `docs/03`) |
| **Products** | Products already available in Google Earth Engine (see `docs/01`) |
| **Legend** | Two-level legend; crosswalk in two layers: class relations from quoted definitions, and a scoring rule (see `docs/02`) |
| **Status** | v0.4.8: crosswalk **frozen** 2026-12-04; point extraction complete; accuracy results, paired comparison between products and level-2 cross-tabulation in `results/accuracy/REPORT.md` (MapBiomas reference bias declared there). Savanna treatment under review (post-result, `docs/04` Q2). |

## Repository layout

```
README.md                         this file
docs/
  00_overview.md                  scope, epistemic tags, method rules, version history
  01_products.md                  candidate products for 2020: resolution, legend, GEE asset
  02_legend_crosswalk.md          legend levels, class relations, scoring rule (FROZEN 2026-12-04)
  03_sampling_design.md           use of the MapBiomas points; supercarta selection
  04_decision_log.md              durable method decisions, each with a critical test
  05_literature_notes.md          notes on comparison studies relevant to the design
crosswalk/
  relation_matrix_v0.3.6.csv        class relations (layer A of docs/02), machine-readable
scripts/
  select_supercartas.py           counts points per supercarta and class; applies the selection rule
  point_density.py                points per area / supercarta (CSV version of the points)
  gee_inspect_assets.js           Earth Engine Code Editor: checks assets, 2020 layers, pixel values, grids
  summarize_gee_inspection.py     summary of the GEE inspection outputs (values, no-data shares, grids)
  prepare_points_for_gee.py       subset of the reference points for the 4 supercartas, ready for GEE upload
  gee_extract_points.js           Earth Engine Code Editor: product class at each reference point (no accuracy)
  accuracy.py                     design-based accuracy per supercarta: B4 bounds, B2, thematic products
  paired_comparison.py            paired differences between products; level-2 cross-tabulation with names
results/
  supercarta_selection/           outputs of select_supercartas.py, with run_metadata.json
  gee_inspection/                 outputs of gee_inspect_assets.js (run 2026-12-04) and their summary
  point_extraction/               outputs of gee_extract_points.js (run 2026-12-04), with provenance
  accuracy/                       outputs of accuracy.py and REPORT.md (first run 2026-12-04)
reference_snapshot/
  mapbiomas_kb_v0.12.2/           dated copy of the MapBiomas Knowledge Base fact sheet on the
                                  validation points (Portuguese, read-only)
data/README.md                    how to obtain the input data (data are not versioned here)
data/derived/                     points of the pilot for Earth Engine (small, versioned)
environment/requirements.txt      Python environment
```

## Rules of the project

1. The legend crosswalk (`docs/02`) is **frozen before any comparison result**. Later changes are
   logged in `docs/04` with the reason.
2. Every durable method decision passes a **critical test** (what a sceptical reviewer would attack)
   before it is logged.
3. **Reproducibility:** every reported number comes from a script in `scripts/`, with the
   environment and the input files (name and sha256) recorded.
4. **The MapBiomas reference is not neutral:** it was interpreted with the MapBiomas legend and
   criteria, so any comparison that includes the MapBiomas map is biased in its favour. This is
   declared in every result.

Statements in the documents carry epistemic tags (`[D]`, `[O]`, `[C]`, `[H]`, `[L]`, `[E]`,
`[check]`), defined in `docs/00_overview.md`.

## Reproducing the current outputs

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r environment/requirements.txt
# download the validation points (see data/README.md), then:
python -I scripts/select_supercartas.py data/mapbiomas_85k_col2_1_points_w_edge_and_edited_v1.csv
```

## Data and licences

The MapBiomas validation points are CC BY 4.0 (Parente et al. 2021, Zenodo
10.5281/zenodo.5136666; see `data/README.md`). They are not redistributed here because of their size.
A licence for the code and documents of this repository has not been chosen yet.
