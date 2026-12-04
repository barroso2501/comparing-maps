# results/gee_inspection/

Outputs of `scripts/gee_inspect_assets.js` (run in the Earth Engine Code Editor; see the header of
the script). Run on 2026-12-04 (run_utc 2026-12-04T16:55:41.310Z) by M. Barroso; files received the same day. Summary: `scripts/summarize_gee_inspection.py` → `summary_*.csv`, `run_metadata.json`.

Expected files, as exported to Google Drive:
- `inspect_values_2020.csv`: product × supercarta × pixel value → pixel count, one pixel read every
  300 m (an inventory of values, **not** an area estimate);
- `inspect_metadata_2020.csv`: asset id, type, last update, layer used for 2020, number of source
  images, bands, CRS and grid transform, per product × supercarta.

When adding them, write here: date of the run, Earth Engine account/project used (optional), and
the `run_utc` value found in the files. The script version is inside every row.
