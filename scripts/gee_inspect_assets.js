/**
 * gee_inspect_assets.js  —  comparing-maps, v0.3.4 (2026-12-04)
 *
 * WHAT IT DOES
 *   Inspects, in Google Earth Engine, every product of the 2020 pilot (docs/01) inside the four
 *   supercartas (docs/03 §4), to close the [check] items that block the freeze of the crosswalk
 *   (docs/02 §9, item 1):
 *     (a) does each asset exist, what type it is, when it was last updated, which bands it has;
 *     (b) which layer is used for 2020 (MapBiomas collection/version, GLC_FCS30D band, etc.);
 *     (c) the DISTINCT PIXEL VALUES present in each supercarta, with counts, so that the values in
 *         docs/02 §4 (e.g. Esri Rangeland = 9 or 11?) are read from the data, not from catalog pages;
 *     (d) the projection and grid (CRS and pixel transform) of each product in each supercarta,
 *         to check whether the 10 m grids align with the 30 m Landsat grid (docs/02 §7).
 *
 * WHAT IT DOES NOT DO
 *   It computes NO comparison with the reference points and NO accuracy figure (method rule 1).
 *   The pixel counts are a coarse inventory of values (one pixel read every 300 m), not area
 *   estimates: do not report them as areas.
 *
 * HOW TO RUN (Earth Engine Code Editor, https://code.earthengine.google.com)
 *   1. Open a new, empty script and paste this whole file.
 *   2. Click "Run". The Console (right panel) prints the asset check, step by step.
 *   3. Open the "Tasks" tab (right panel). Two tasks appear:
 *        inspect_values_2020  and  inspect_metadata_2020.
 *      Click "RUN" on each and confirm. They write two CSV files to your Google Drive, folder
 *      "comparing-maps" (created if missing). They may take from a few minutes to ~1 hour
 *      (Dynamic World is the slowest).
 *   4. Download both CSVs and put them in results/gee_inspection/ of the repository, together with
 *      the date you ran it. Send them to Claude to update docs/01 and docs/02.
 *
 * OUTPUTS (CSV, one row per line described)
 *   inspect_values_2020.csv   : product × supercarta × pixel value → count (300 m sampling).
 *   inspect_metadata_2020.csv : product × supercarta → asset id, type, last update, bands, the
 *                               layer chosen for 2020, number of images used, CRS and transform.
 *   Every row carries the script name/version and the run time (UTC) for provenance.
 */

// ============================================================================================
// 0. SETTINGS  (the only part you might want to change)
// ============================================================================================

var SCRIPT_ID = 'gee_inspect_assets.js v0.3.4';   // written in every output row (provenance)
var YEAR = 2020;                                   // reference year of the pilot (decision D02)
var SCALE_M = 300;      // read one pixel every 300 m: enough to list the values, cheap to run
var DRIVE_FOLDER = 'comparing-maps';               // Google Drive folder for the CSV files
var RUN_UTC = new Date().toISOString();            // time of this run, written in every row

// The four supercartas (docs/03 §4). Each is a 3° × 2° box, in decimal degrees (west, south,
// east, north). Names are those of the CSV version of the points (decision D06).
var SUPERCARTAS = [
  {name: 'SE-22-V', biome: 'Cerrado', box: [-54, -18, -51, -16]},
  {name: 'SD-21-Z', biome: 'Cerrado', box: [-57, -16, -54, -14]},
  {name: 'SD-23-V', biome: 'Cerrado', box: [-48, -14, -45, -12]},
  {name: 'SC-20-Z', biome: 'Amazon',  box: [-63, -12, -60, -10]}
];

// Year window used to filter collections whose images carry a date.
var START = ee.Date.fromYMD(YEAR, 1, 1);
var END = START.advance(1, 'year');

// ============================================================================================
// 1. HELPERS
// ============================================================================================

// Ask Earth Engine whether an asset exists, and what it is. Returns null if it does not exist
// (or if you have no access), instead of stopping the whole script.
function assetInfo(id) {
  try {
    return ee.data.getAsset(id);          // synchronous call in the Code Editor
  } catch (err) {
    print('⚠ NOT FOUND or no access: ' + id, String(err));
    return null;
  }
}

// Turn a box [w, s, e, n] into an Earth Engine rectangle (flat, not geodesic, like the sheet).
function boxGeom(box) {
  return ee.Geometry.Rectangle(box, 'EPSG:4326', false);
}

// Union of the four boxes: used to filter large collections once.
var ALL_BOXES = ee.Geometry.MultiPolygon(SUPERCARTAS.map(function (s) {
  return boxGeom(s.box).coordinates();
}));

// MapBiomas assets: pick the 2020 layer whatever the asset layout.
//   Image            -> band 'classification_2020' (nImages = 1 if that band exists, else 0);
//   ImageCollection  -> image(s) whose property 'year' is 2020.
// The metadata file lists all band names, so you can see which years the asset contains.
function buildMapBiomas(p) {
  var bandName = 'classification_' + YEAR;
  if (p.type === 'IMAGE_COLLECTION') {
    var ic = ee.ImageCollection(p.id).filter(ee.Filter.eq('year', YEAR));
    var first = ee.Image(ic.first());
    return {
      image: ic.mosaic().select(0).rename('value'),
      nImages: ic.size(),
      layer: ee.String('ImageCollection filtered by year = ').cat(ee.Number(YEAR).format('%d')),
      sampleImage: first
    };
  }
  var img = ee.Image(p.id);
  var hasBand = img.bandNames().contains(bandName);
  return {
    // If the band is missing, a dummy band is used but never computed (nImages = 0).
    image: ee.Image(ee.Algorithms.If(hasBand, img.select([bandName]), ee.Image(0)))
      .rename('value'),
    nImages: ee.Number(ee.Algorithms.If(hasBand, 1, 0)),
    layer: ee.String(ee.Algorithms.If(hasBand, bandName,
      ee.String('NO BAND ').cat(bandName))),
    sampleImage: img
  };
}

// ============================================================================================
// 2. PRODUCTS
//    Each entry says where the asset is and how the 2020 layer is built. `build(region)` returns
//    an object {image, nImages, layer, sampleImage}:
//      image       : one-band image named 'value' with the 2020 classes;
//      nImages     : how many source images were used (ee.Number), to spot empty filters;
//      layer       : text saying which layer/band was chosen (written in the metadata);
//      sampleImage : one source image, used to read its CRS and pixel grid.
// ============================================================================================

var PRODUCTS = [

  // --- MapBiomas Brazil, collection 11 (Landsat, 30 m). Path given by M. Barroso (2026-12-04).
  // Expected: one Image with one band per year ('classification_2020'). If the asset turns out to
  // be an ImageCollection, the script filters it by the property 'year' instead.
  {
    name: 'MapBiomas_col11',
    id: 'projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3',
    build: function (region) { return buildMapBiomas(this); }
  },

  // --- MapBiomas Brazil 10 m, collection 4 (Sentinel-2). Path given by M. Barroso (2026-12-04).
  // INSPECTION ONLY: this product is not in the list of decision D03; adding it to the comparison
  // is a decision to be logged in docs/04. The script also shows whether a 2020 layer exists.
  {
    name: 'MapBiomas10m_col4',
    id: 'projects/mapbiomas-public/assets/brazil/lulc_10m/collection4/mapbiomas_10m_collection4_coverage_v1',
    build: function (region) { return buildMapBiomas(this); }
  },

  // --- Esri / Impact Observatory 10 m (community catalog). Tiles per year: keep 2020 tiles that
  // touch the region and mosaic them. The value of Rangeland (9 or 11) is what we want to see.
  {
    name: 'Esri_IO',
    id: 'projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS',
    build: function (region) {
      var ic = ee.ImageCollection(this.id).filterDate(START, END).filterBounds(region);
      return {
        image: ic.mosaic().select(0).rename('value'),
        nImages: ic.size(),
        layer: ee.String('first band of the 2020 tiles, mosaic'),
        sampleImage: ee.Image(ic.first())
      };
    }
  },

  // --- Dynamic World V1. Annual composite = most frequent `label` over the 2020 scenes (docs/01).
  // This is the slowest product; the CSV export can take tens of minutes.
  {
    name: 'DynamicWorld',
    id: 'GOOGLE/DYNAMICWORLD/V1',
    build: function (region) {
      var ic = ee.ImageCollection(this.id).filterDate(START, END).filterBounds(region)
        .select('label');
      return {
        image: ic.reduce(ee.Reducer.mode()).rename('value'),
        nImages: ic.size(),
        layer: ee.String('mode of label over 2020 scenes'),
        sampleImage: ee.Image(ic.first())
      };
    }
  },

  // --- ESA WorldCover v100 (2020 only). One global image inside the collection; band 'Map'.
  {
    name: 'WorldCover_v100',
    id: 'ESA/WorldCover/v100',
    build: function (region) {
      var ic = ee.ImageCollection(this.id);
      var img = ee.Image(ic.first());
      return {
        image: img.select('Map').rename('value'),
        nImages: ic.size(),
        layer: ee.String('Map band of the only image (v100 = 2020)'),
        sampleImage: img
      };
    }
  },

  // --- GLC_FCS30D annual (community catalog). Tiles with one band per year, assumed to start in
  // 2000, so 2020 is band index 20 (counting from 0). The metadata prints the band NAMES of a tile:
  // CHECK that the 21st name corresponds to 2020 before trusting this product's values.
  {
    name: 'GLC_FCS30D',
    id: 'projects/sat-io/open-datasets/GLC-FCS30D/annual',
    build: function (region) {
      var ic = ee.ImageCollection(this.id).filterBounds(region);
      var bandIndex = YEAR - 2000;
      var first = ee.Image(ic.first());
      return {
        image: ic.mosaic().select(bandIndex).rename('value'),
        nImages: ic.size(),
        layer: ee.String('band index ').cat(ee.Number(bandIndex).format('%d'))
          .cat(' = ').cat(ee.String(first.bandNames().get(bandIndex)))
          .cat(' (assumes first band = 2000); all bands: ')
          .cat(first.bandNames().join('|')),
        sampleImage: first
      };
    }
  },

  // --- Global Pasture Watch, grassland class v1. One image per year; band 'dominant_class'
  // (0 other, 1 cultivated grassland, 2 natural/semi-natural grassland).
  {
    name: 'GPW_grassland',
    id: 'projects/global-pasture-watch/assets/ggc-30m/v1/grassland_c',
    build: function (region) {
      var ic = ee.ImageCollection(this.id).filterDate(START, END).filterBounds(region);
      return {
        image: ic.mosaic().select('dominant_class').rename('value'),
        nImages: ic.size(),
        layer: ee.String('dominant_class, 2020 image(s)'),
        sampleImage: ee.Image(ic.first())
      };
    }
  },

  // --- JRC Global Forest Cover 2020, V4 (an Image; band 'Map' = 1 where forest, masked elsewhere).
  // Unmasked to 0 so that non-forest is counted too (0 = "not forest or no data").
  {
    name: 'JRC_GFC2020_V4',
    id: 'JRC/GFC2020/V4',
    build: function (region) {
      var img = ee.Image(this.id);
      return {
        image: img.select('Map').unmask(0).rename('value'),
        nImages: ee.Number(1),
        layer: ee.String('Map, unmasked to 0'),
        sampleImage: img
      };
    }
  },

  // --- GLAD forest height 2020. Type not confirmed (Image or ImageCollection): the script finds
  // out in step 3 and adapts. Values are heights in metres, so many distinct values are expected.
  {
    name: 'GLAD_forest_height_2020',
    id: 'projects/glad/GLCLU2020/Forest_height_2020',
    build: function (region) {
      var isCollection = (this.type === 'IMAGE_COLLECTION');
      var img = isCollection ?
        ee.ImageCollection(this.id).filterBounds(region).mosaic() : ee.Image(this.id);
      var sample = isCollection ?
        ee.Image(ee.ImageCollection(this.id).filterBounds(region).first()) : ee.Image(this.id);
      return {
        image: img.select(0).rename('value'),
        nImages: isCollection ? ee.ImageCollection(this.id).filterBounds(region).size() : ee.Number(1),
        layer: ee.String('first band'),
        sampleImage: sample
      };
    }
  }
];

// ============================================================================================
// 3. CHECK THAT EACH ASSET EXISTS (printed in the Console)
// ============================================================================================

print('Run ' + RUN_UTC + ' — ' + SCRIPT_ID + ' — year ' + YEAR);

var available = [];
PRODUCTS.forEach(function (p) {
  var info = assetInfo(p.id);
  if (info === null) return;                       // skipped: the reason was printed above
  p.type = info.type;                              // IMAGE, IMAGE_COLLECTION, ...
  p.updateTime = info.updateTime || '';            // last update of the asset, if given
  print('✔ ' + p.name + ' | ' + p.type + ' | updated ' + p.updateTime + ' | ' + p.id);
  available.push(p);
});

// For each MapBiomas asset, print which years it contains (band names), in the Console.
available.forEach(function (p) {
  if (p.name.indexOf('MapBiomas') === 0 && p.type === 'IMAGE') {
    print(p.name + ' bands (years available):', ee.Image(p.id).bandNames());
  }
});

// ============================================================================================
// 4. VALUES AND METADATA, PER PRODUCT AND SUPERCARTA
// ============================================================================================

var valueTables = [];
var metaRows = [];

available.forEach(function (p) {
  SUPERCARTAS.forEach(function (s) {
    var region = boxGeom(s.box);
    var built = p.build(region);

    // (c) Distinct values and their counts, reading one pixel every SCALE_M metres
    //     (nearest-neighbour: classes are never averaged).
    //     If no source image was found (empty filter), nothing is computed and the product
    //     simply has no rows for this supercarta; the metadata file then says 'NO IMAGES'.
    var hasImages = ee.Number(built.nImages).gt(0);
    var hist = ee.Algorithms.If(hasImages,
      built.image.reduceRegion({
        reducer: ee.Reducer.frequencyHistogram(),
        geometry: region,
        scale: SCALE_M,
        maxPixels: 1e10,
        tileScale: 4
      }).get('value'),
      null);
    // If the region has no data for this product, the histogram is empty (no rows in the CSV).
    hist = ee.Dictionary(ee.Algorithms.If(hist, hist, ee.Dictionary({})));
    var rows = ee.FeatureCollection(hist.keys().map(function (k) {
      return ee.Feature(null, {
        product: p.name,
        asset_id: p.id,
        supercarta: s.name,
        biome: s.biome,
        value: ee.Number.parse(k),
        count_pixels: hist.get(k),
        sampling_scale_m: SCALE_M,
        year: YEAR,
        script: SCRIPT_ID,
        run_utc: RUN_UTC
      });
    }));
    valueTables.push(rows);

    // (a, b, d) Metadata: layer used, number of source images, grid of one source image.
    //     Each field is computed only if source images exist; otherwise it says 'NO IMAGES'.
    var proj = built.sampleImage.select(0).projection();
    function ifImages(x) { return ee.Algorithms.If(hasImages, x, 'NO IMAGES'); }
    metaRows.push(ee.Feature(null, {
      product: p.name,
      asset_id: p.id,
      asset_type: p.type,
      asset_updated: p.updateTime,
      supercarta: s.name,
      layer_used: ifImages(built.layer),
      n_source_images: built.nImages,
      bands_of_sample: ifImages(built.sampleImage.bandNames().join('|')),
      crs: ifImages(proj.crs()),
      crs_transform: ifImages(proj.transform()),   // text (WKT) of the pixel grid transform
      nominal_scale_m: ifImages(proj.nominalScale()),
      year: YEAR,
      script: SCRIPT_ID,
      run_utc: RUN_UTC
    }));
  });
});

var valuesFc = ee.FeatureCollection(valueTables).flatten();
var metaFc = ee.FeatureCollection(metaRows);

// A quick look in the Console (may time out for Dynamic World; the exports do not).
print('Metadata (one row per product × supercarta):', metaFc);

// ============================================================================================
// 5. EXPORTS TO GOOGLE DRIVE (start them in the Tasks tab)
// ============================================================================================

Export.table.toDrive({
  collection: valuesFc,
  description: 'inspect_values_' + YEAR,
  folder: DRIVE_FOLDER,
  fileFormat: 'CSV',
  selectors: ['product', 'asset_id', 'supercarta', 'biome', 'value', 'count_pixels',
              'sampling_scale_m', 'year', 'script', 'run_utc']
});

Export.table.toDrive({
  collection: metaFc,
  description: 'inspect_metadata_' + YEAR,
  folder: DRIVE_FOLDER,
  fileFormat: 'CSV',
  selectors: ['product', 'asset_id', 'asset_type', 'asset_updated', 'supercarta', 'layer_used',
              'n_source_images', 'bands_of_sample', 'crs', 'crs_transform', 'nominal_scale_m',
              'year', 'script', 'run_utc']
});

// ============================================================================================
// 6. MAP (visual check only): the four boxes over the WorldCover 2020 map
// ============================================================================================

Map.setCenter(-54, -14, 5);
Map.addLayer(ee.Image(ee.ImageCollection('ESA/WorldCover/v100').first()), {}, 'WorldCover 2020', false);
SUPERCARTAS.forEach(function (s) {
  Map.addLayer(boxGeom(s.box), {color: 'red'}, s.name);
});
