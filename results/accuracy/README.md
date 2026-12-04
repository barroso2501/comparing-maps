# results/accuracy/

Outputs of `scripts/accuracy.py`. First run on the real extraction: 2026-12-04 19:25 UTC (v0.4.7),
after the Esri-only re-run and D10. Summary and reading of the results: `REPORT.md`. `scripts/paired_comparison.py` (v0.4.8) adds
`paired_b2_overall.csv`, `paired_b4_producer.csv`, `crosstab_review.csv` and `paired_run_metadata.json`.

Every run writes `run_metadata.json` with the sha256 of all inputs, the script version and the
Python/pandas/numpy versions. Every reported figure must carry the reference-bias statement
(README rule 4).

## Tests of v0.4.5 (synthetic data, 2026-12-04) [O]

- Perfect map (MapBiomas col. 11 value = reference class, codes 19 → 39 and 36 → 46): B4 lower and
  upper = 1 for all classes and supercartas; B2 overall, producer's and user's = 1.
- Shuffled values: one estimate (Esri, SD-23-V, Forest, B4 lower) recomputed independently as a
  weighted mean (0.345, n = 81, same value) and its SE (0.0529) close to the simple-random value
  √(p(1−p)/n) = 0.0528, as expected with nearly constant weights.
