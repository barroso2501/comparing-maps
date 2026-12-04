/**
 * gee_extract_points.js  —  comparing-maps, v0.4.5 (2026-12-04)
 *
 * WHAT IT DOES
 *   For each reference point of the four pilot supercartas, reads the 2020 class of every product
 *   (docs/01) with the frozen point-to-pixel rule (docs/02 §7):
 *     - 30 m products (MapBiomas col. 11, GLC_FCS30D, GPW, GLAD): the pixel that contains the point,
 *       in the product's OWN grid (no resampling);
 *     - 10 m products (Esri, Dynamic World, WorldCover, JRC, and MapBiomas 10 m col. 4 for inspection):
 *       the MAJORITY class of the 3×3 window centred on the pixel that contains the point, in the
 *       product's own grid; if two or more classes tie, the class of the centre pixel. The centre
 *       pixel is also exported (sensitivity analysis, docs/02 §7).
 *   Products tiled in different grids (Esri, Dynamic World, GLC_FCS30D) are read TILE BY TILE, each in
 *   its own projection, so that the window is always made of the product's real pixels.
 *
 * WHAT IT DOES NOT DO
 *   No accuracy, no comparison with the reference label (method rule 1). Values are exported RAW:
 *   -1 means "no data" for every product. The no-data rules of decision D09 (JRC: no data = not
 *   forest; GPW: no data = other, or excluded in sensitivity) and the rules for values outside the
 *   legends (docs/02 §4) are applied later, in the accuracy script, so that they stay visible.
 *
 * BEFORE RUNNING: UPLOAD THE POINTS (once)
 *   1. File: data/derived/points_pilot_2020.csv of the repository (2,896 points; made by
 *      scripts/prepare_points_for_gee.py; sha256 in points_pilot_2020_meta.json).
 *   2. Code Editor → "Assets" tab (left) → "NEW" → "CSV file (.csv)" → choose the file.
 *   3. Asset ID: e.g. points_pilot_2020. In "Advanced options": X column = LON, Y column = LAT,
 *      CRS = EPSG:4326. Click "UPLOAD". Wait until the task in the "Tasks" tab finishes.
 *   4. In the Assets tab, click the new asset and copy its full ID (e.g.
 *      "projects/<your-cloud-project>/assets/points_pilot_2020" or "users/<you>/points_pilot_2020").
 *      Paste it in POINTS_ASSET below.
 *
 * HOW TO RUN
 *   1. Paste this whole file in a new script of the Code Editor; set POINTS_ASSET (section 0).
 *   2. FIRST RUN, with MODE = 'test' (default): the script reads only 5 points and prints, in the
 *      Console: the points per supercarta (726 / 655 / 734 / 781); how many points have a valid
 *      location inside the supercartas (must be 2,896); and, for each product, a check line and a
 *      small table with the values of the 5 points. If a product shows an error, tell Claude its
 *      name and the error text. Nothing is exported in test mode.
 *   3. SECOND RUN, with MODE = 'export': the Console prints only the product checks (no counting,
 *      which is what made Dynamic World run out of memory), and the export task appears.
 *   4. "Tasks" tab → RUN on "extract_points_2020". The CSV goes to Google Drive, folder
 *      "comparing-maps". It can take from several minutes to about an hour (Dynamic World).
 *   5. Put the CSV in results/point_extraction/ of the repository and send it to Claude.
 *
 * OUTPUT: extract_points_2020.csv, one row per point × product (≈ 2,896 × 9 rows), columns:
 *   TARGETID, CARTA_2, product, asset_id, rule ('pixel' or '3x3_majority'),
 *   value (class by the rule), value_centre (centre pixel), tie (1 if the 3×3 majority tied and the
 *   centre was used), n_nodata_window (no-data pixels in the 3×3 window), tile (tile used, if tiled;
 *   empty for products stored as one image), n_scenes (Dynamic World: scenes in the point's composite),
 *   year, script, run_utc.
 */

// ============================================================================================
// 0. SETTINGS
// ============================================================================================

var POINTS_ASSET = 'PASTE/THE/FULL/ID/OF/YOUR/POINTS/ASSET/HERE';   // see "BEFORE RUNNING" above
var MODE = 'test';        // 'test' = 5 points, printed in the Console; 'export' = all points, to Drive
var SCRIPT_ID = 'gee_extract_points.js v0.4.5';
var YEAR = 2020;
var DRIVE_FOLDER = 'comparing-maps';
var RUN_UTC = new Date().toISOString();
var NODATA = -1;                         // value written where a product has no data
// To re-run only some products after a failure, list their names here (e.g. ['DynamicWorld']);
// leave empty to run all.
var ONLY_PRODUCTS = [];
// Added to the export name, to tell partial exports apart (e.g. '_sem_DW' and '_DW').
var EXPORT_SUFFIX = '';

var START = ee.Date.fromYMD(YEAR, 1, 1);
var END = START.advance(1, 'year');

// ============================================================================================
// 1. POINTS
// ============================================================================================

// The point location is rebuilt from the LON / LAT columns of the table, so the script works
// whatever X/Y options were chosen at upload. (v0.4.2 returned 0 rows for every product: the most
// likely cause is points uploaded without a location, which sampling silently drops.)
function asNumber(x) {
  return ee.Number(ee.Algorithms.If(ee.Algorithms.IsEqual(ee.Algorithms.ObjectType(x), 'String'),
    ee.Number.parse(x), x));
}
var raw = ee.FeatureCollection(POINTS_ASSET);
var points = raw.map(function (f) {
  var hasLonLat = f.propertyNames().contains('LON');
  var geom = ee.Algorithms.If(hasLonLat,
    ee.Geometry.Point([asNumber(f.get('LON')), asNumber(f.get('LAT'))]), f.geometry());
  return ee.Feature(ee.Geometry(geom), {TARGETID: f.get('TARGETID'), CARTA_2: f.get('CARTA_2')});
});
print('Points per supercarta (expect SC-20-Z 781, SD-21-Z 655, SD-23-V 734, SE-22-V 726):',
  points.aggregate_histogram('CARTA_2'));
print('Columns of the uploaded table (LON and LAT must be there):', raw.first().propertyNames());
// Region used to filter large collections: the four supercarta boxes, widened by 0.01° (~1 km)
// because 2 points lie a few tens of metres outside the nominal 3° × 2° boxes (TARGETID 57783,
// SD-23-V, and 43988, SE-22-V; found in the v0.4.3 test: 2,894 of 2,896 inside).
var M = 0.01;
var REGION = ee.Geometry.MultiPolygon([
  ee.Geometry.Rectangle([-54 - M, -18 - M, -51 + M, -16 + M], 'EPSG:4326', false).coordinates(),
  ee.Geometry.Rectangle([-57 - M, -16 - M, -54 + M, -14 + M], 'EPSG:4326', false).coordinates(),
  ee.Geometry.Rectangle([-48 - M, -14 - M, -45 + M, -12 + M], 'EPSG:4326', false).coordinates(),
  ee.Geometry.Rectangle([-63 - M, -12 - M, -60 + M, -10 + M], 'EPSG:4326', false).coordinates()
], 'EPSG:4326', false);

print('Points with a valid location inside the (widened) supercartas (expect 2,896):',
  points.filterBounds(REGION).size());

// In test mode, keep only 5 points (one per supercarta at least is not guaranteed; enough to see
// whether values come out).
if (MODE === 'test') {
  points = points.limit(5);
}

// ============================================================================================
// 2. READING RULES
// ============================================================================================

// 3×3 window of the product's own pixels.
var WINDOW = ee.Kernel.square({radius: 1, units: 'pixels'});

// Rule for 30 m products: the pixel containing the point, in the image's own projection `proj`.
// Masked pixels are turned into NODATA (sameFootprint = false: also outside the image footprint).
function readPixel(img, proj, pts) {
  var v = img.rename('v').unmask(NODATA, false).toInt();
  return v.addBands(v.rename('vc')).addBands(ee.Image.constant(0).rename('tie'))
    .addBands(v.eq(NODATA).rename('nnd'))
    .sampleRegions({collection: pts, properties: ['TARGETID', 'CARTA_2'], projection: proj,
                    geometries: false, tileScale: 4});
}

// Rule for 10 m products: majority of the 3×3 window; tie -> centre pixel.
// `classes` lists every value that can occur (NODATA included); counts are made class by class,
// so ties can be detected (ee.Reducer.mode alone hides them).
function readMajority(img, proj, pts, classes) {
  var v = img.rename('v').unmask(NODATA, false).toInt();
  var cls = ee.List(classes).add(NODATA).distinct();
  var clsImg = ee.Image.constant(cls);                       // one band per class
  var counts = v.eq(clsImg).reduceNeighborhood({reducer: ee.Reducer.sum(), kernel: WINDOW});
  var maxCount = counts.reduce(ee.Reducer.max());
  var isMax = counts.eq(maxCount);
  var nMax = isMax.reduce(ee.Reducer.sum());                 // >1 means a tie
  var majority = isMax.multiply(clsImg).reduce(ee.Reducer.sum());   // valid when nMax == 1
  var tie = nMax.gt(1);
  var value = majority.where(tie, v).toInt().rename('v');
  var nNoData = v.eq(NODATA).reduceNeighborhood({reducer: ee.Reducer.sum(), kernel: WINDOW});
  return value.addBands(v.rename('vc')).addBands(tie.rename('tie'))
    .addBands(nNoData.rename('nnd'))
    .sampleRegions({collection: pts, properties: ['TARGETID', 'CARTA_2'], projection: proj,
                    geometries: false, tileScale: 4});
}

// Tiled products: read each tile in its own projection, then keep one row per point
// (points in the overlap of two tiles are read twice; the first tile is kept).
function readTiled(tiles, unused, rule, classes) {
  var rows = ee.FeatureCollection(tiles.map(function (t) {
    t = ee.Dictionary(t);
    var img = ee.Image(t.get('image'));
    var proj = ee.Projection(t.get('proj'));
    var pts = points.filterBounds(ee.Geometry(t.get('geom')));
    var fc = (rule === 'pixel') ? readPixel(img, proj, pts) : readMajority(img, proj, pts, classes);
    fc = fc.map(function (f) { return f.set('tile', t.get('tile')); });
    // A tile with no points is skipped without being computed.
    return ee.FeatureCollection(ee.Algorithms.If(pts.size().gt(0), fc, ee.FeatureCollection([])));
  })).flatten();
  // Points in the overlap of two tiles are read twice. Keep the read WITH data: in the v0.4.4 run,
  // 18 Esri points were taken from a neighbouring UTM tile whose footprint covers them but holds no
  // data there (value -1). Rule: a point read with data in any tile keeps that read; a point with
  // no data in every tile keeps one no-data row.
  rows = rows.map(function (f) { return f.set('is_nodata', ee.Number(f.get('v')).eq(NODATA)); });
  var good = rows.filter(ee.Filter.eq('is_nodata', 0)).distinct('TARGETID');
  var bad = rows.filter(ee.Filter.eq('is_nodata', 1)).distinct('TARGETID');
  var badOnly = ee.Join.inverted().apply(bad, good,
    ee.Filter.equals({leftField: 'TARGETID', rightField: 'TARGETID'}));
  return good.merge(badOnly);
}

// ============================================================================================
// 3. PRODUCTS (2020 layers as checked by the inspection, docs/01 §4)
// ============================================================================================

// 1 if the image exists and has the band, else 0 (used by the per-product check).
function bandCount(id, band) {
  return ee.Number(ee.Algorithms.If(ee.Image(id).bandNames().contains(band), 1, 0));
}

// Class lists of the 10 m products (all legend values; the inspection found no others except
// Esri 3 and 6, included here so that they are counted, docs/01 §4).
var CLASSES = {
  Esri_IO: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
  DynamicWorld: [0, 1, 2, 3, 4, 5, 6, 7, 8],
  WorldCover_v100: [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100],
  JRC_GFC2020_V4: [1],
  // MapBiomas codes 0–80 (covers every code of the 10 m collection 4 legend)
  MapBiomas10m_col4: ee.List.sequence(0, 80)
};

var PRODUCTS = [

  {name: 'MapBiomas_col11', rule: 'pixel',
   count: function () { return bandCount(this.id, 'classification_' + YEAR); },
   id: 'projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3',
   read: function () {
     var img = ee.Image(this.id).select('classification_' + YEAR);
     return readPixel(img, img.projection(), points);
   }},

  {name: 'MapBiomas10m_col4', rule: '3x3_majority',   // inspection only (not in D03)
   count: function () { return bandCount(this.id, 'classification_' + YEAR); },
   id: 'projects/mapbiomas-public/assets/brazil/lulc_10m/collection4/mapbiomas_10m_collection4_coverage_v1',
   read: function () {
     var img = ee.Image(this.id).select('classification_' + YEAR);
     return readMajority(img, img.projection(), points, CLASSES.MapBiomas10m_col4);
   }},

  {name: 'WorldCover_v100', rule: '3x3_majority', id: 'ESA/WorldCover/v100',
   count: function () { return ee.ImageCollection(this.id).size(); },
   read: function () {
     var img = ee.Image(ee.ImageCollection(this.id).first()).select('Map');
     return readMajority(img, img.projection(), points, CLASSES.WorldCover_v100);
   }},

  {name: 'JRC_GFC2020_V4', rule: '3x3_majority', id: 'JRC/GFC2020/V4',
   count: function () { return bandCount(this.id, 'Map'); },
   read: function () {
     var img = ee.Image(this.id).select('Map');     // 1 = forest; masked = no data (-1), D09 later
     return readMajority(img, img.projection(), points, CLASSES.JRC_GFC2020_V4);
   }},

  {name: 'GPW_grassland', rule: 'pixel', id: 'projects/global-pasture-watch/assets/ggc-30m/v1/grassland_c',
   count: function () { return ee.ImageCollection(this.id).filterDate(START, END).filterBounds(REGION).size(); },
   read: function () {
     // mosaic the 2020 image(s) over the region, keeping the product's own 0.00025° grid
     var ic = ee.ImageCollection(this.id).filterDate(START, END).filterBounds(REGION)
       .select('dominant_class');
     var proj = ee.Image(ic.first()).projection();
     var img = ic.mosaic().setDefaultProjection(proj);
     return readPixel(img, proj, points);
   }},

  {name: 'GLAD_forest_height_2020', rule: 'pixel', id: 'projects/glad/GLCLU2020/Forest_height_2020',
   count: function () { return ee.Image(this.id).bandNames().size().min(1); },
   read: function () {
     var img = ee.Image(this.id).select(0);          // height in metres; forest = >= 5 m (later)
     return readPixel(img, img.projection(), points);
   }},

  // GLC_FCS30D: one image per 5°×5° tile, 23 bands (2000–2022); 2020 = band index 20 ('b21').
  {name: 'GLC_FCS30D', rule: 'pixel', id: 'projects/sat-io/open-datasets/GLC-FCS30D/annual',
   count: function () { return ee.ImageCollection(this.id).filterBounds(REGION).size(); },
   read: function () {
     var ic = ee.ImageCollection(this.id).filterBounds(REGION);
     var tiles = ic.toList(100).map(function (im) {
       im = ee.Image(im);
       return ee.Dictionary({image: im.select(YEAR - 2000), proj: im.select(0).projection(),
                             geom: im.geometry(), tile: im.get('system:index')});
     });
     return readTiled(tiles, null, 'pixel', null);
   }},

  // Esri: one image per UTM tile and year; band 'b1'; Rangeland = 11 (docs/01 §4).
  {name: 'Esri_IO', rule: '3x3_majority', id: 'projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS',
   count: function () { return ee.ImageCollection(this.id).filterDate(START, END).filterBounds(REGION).size(); },
   read: function () {
     var ic = ee.ImageCollection(this.id).filterDate(START, END).filterBounds(REGION);
     var tiles = ic.toList(100).map(function (im) {
       im = ee.Image(im);
       return ee.Dictionary({image: im.select(0), proj: im.select(0).projection(),
                             geom: im.geometry(), tile: im.get('system:index')});
     });
     return readTiled(tiles, null, '3x3_majority', CLASSES.Esri_IO);
   }},

  // Dynamic World: annual composite = mode of `label` over the 2020 scenes. Built POINT BY POINT:
  // for each point, only the 2020 scenes that contain it, and only those of one Sentinel-2 tile
  // (MGRS id = last 6 characters of the scene id), so the composite has a single grid. This keeps
  // the memory small (v0.4.3 ran out of memory building whole-tile composites from 3,611 scenes).
  // The `tile` column gives the Sentinel-2 tile used for each point.
  {name: 'DynamicWorld', rule: '3x3_majority', id: 'GOOGLE/DYNAMICWORLD/V1',
   count: function () { return ee.ImageCollection(this.id).filterDate(START, END).filterBounds(REGION).size(); },
   read: function () {
     var id = this.id;
     return points.map(function (f) {
       var scenes = ee.ImageCollection(id).filterDate(START, END).filterBounds(f.geometry())
         .select('label');
       var first = ee.Image(scenes.first());
       var tid = ee.String(first.get('system:index')).slice(-6);
       var same = scenes.filter(ee.Filter.stringEndsWith('system:index', tid));
       var proj = first.select('label').projection();
       var comp = same.reduce(ee.Reducer.mode()).setDefaultProjection(proj);
       var row = ee.Feature(readMajority(comp, proj, ee.FeatureCollection([f]), CLASSES.DynamicWorld)
         .first());
       row = row.set('tile', tid).set('n_scenes', same.size());
       // A point with no 2020 scene gets no data (-1) instead of stopping the whole export.
       var empty = ee.Feature(null, {TARGETID: f.get('TARGETID'), CARTA_2: f.get('CARTA_2'),
         v: NODATA, vc: NODATA, tie: 0, nnd: 9, tile: 'NO SCENES', n_scenes: 0});
       return ee.Feature(ee.Algorithms.If(scenes.size().gt(0), row, empty));
     });
   }}
];

// ============================================================================================
// 4. RUN AND EXPORT
// ============================================================================================

var tables = [];
PRODUCTS.forEach(function (p) {
  if (ONLY_PRODUCTS.length > 0 && ONLY_PRODUCTS.indexOf(p.name) < 0) return;

  // Check that the product has a 2020 layer over the supercartas before using it. This call waits
  // for Earth Engine (a few seconds per product) so that a missing product is named in the Console.
  var n;
  try {
    n = p.count().getInfo();
  } catch (err) {
    print('⚠ ' + p.name + ': ERROR while checking the asset, skipped — ' + String(err));
    return;
  }
  if (!n) {
    print('⚠ ' + p.name + ': no 2020 image over the supercartas, skipped');
    return;
  }
  print('✔ ' + p.name + ': ' + n + ' source image(s)');

  var rows = p.read().map(function (f) {
    return ee.Feature(null, {
      TARGETID: f.get('TARGETID'), CARTA_2: f.get('CARTA_2'),
      product: p.name, asset_id: p.id, rule: p.rule,
      value: f.get('v'), value_centre: f.get('vc'), tie: f.get('tie'),
      n_nodata_window: f.get('nnd'),
      tile: ee.Algorithms.If(f.get('tile'), f.get('tile'), ''),
      n_scenes: ee.Algorithms.If(f.get('n_scenes'), f.get('n_scenes'), ''),
      year: YEAR, script: SCRIPT_ID, run_utc: RUN_UTC
    });
  });
  // Test mode: show the 5 points of this product (an error appears on this product's line only).
  if (MODE === 'test') {
    print(p.name + ' — test values (5 points; value -1 = no data):',
      rows.select(['TARGETID', 'value', 'value_centre', 'tie', 'n_nodata_window', 'tile', 'n_scenes']));
  }
  tables.push(rows);
});

var out = ee.FeatureCollection(tables).flatten();
// Export only in export mode. If a product printed an error in test mode, leave it out of
// ONLY_PRODUCTS for now and send Claude the error.
if (MODE === 'export') {
Export.table.toDrive({
  collection: out,
  description: 'extract_points_' + YEAR + EXPORT_SUFFIX,
  folder: DRIVE_FOLDER,
  fileFormat: 'CSV',
  selectors: ['TARGETID', 'CARTA_2', 'product', 'asset_id', 'rule', 'value', 'value_centre', 'tie',
              'n_nodata_window', 'tile', 'n_scenes', 'year', 'script', 'run_utc']
});
}
