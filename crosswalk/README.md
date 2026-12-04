# crosswalk/

`relation_matrix_v0.3.csv`: layer A of the legend crosswalk (`docs/02` §5) in machine-readable form,
for the extraction and accuracy scripts. One row per (product, reference class, product class) cell
that is **not disjoint**, plus disjoint cells stated explicitly in `docs/02`. Any cell absent from the
file is disjoint.

Columns: `product`; `ref_code` (MapBiomas code of the reference point class, via the KB name → code
table); `ref_class`; `product_class`; `product_values` (pixel values; `check` = not yet read from the
GEE asset); `relation` (`equivalent` | `contains` | `overlaps` | `disjoint` | `check`); `tag`
(epistemic tags, `docs/00`); `basis` (words of the definitions that decide the cell); `open_item`
(section of `docs/02` §9 where the cell awaits a decision).

Status: DRAFT (v0.3.4, 2026-12-04); method choices closed, [check] cells pending. `docs/02` wins if the two disagree. Frozen together with `docs/02`.
