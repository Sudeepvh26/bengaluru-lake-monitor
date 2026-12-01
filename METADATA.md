# Bengaluru Urban Lakes Water Mask Audit (2017–2026) — Technical Metadata

## 1. Satellite Collection & Grid Specification
- **Collection:** `COPERNICUS/S2_SR_HARMONIZED` (Sentinel-2 Level-2A Surface Reflectance)
- **Coordinate Reference System:** `EPSG:32643` (WGS 84 / UTM zone 43N)
- **Spatial Resolution & Grid:** `10 m` pixel spacing, `3373 × 3213` pixels, bounds `[766080.0, 1421130.0, 798210.0, 1454860.0]`
- **20 m Band Resampling:** Native `20 m` SWIR bands (`B11`, `B12`) are aligned to the `10 m` `EPSG:32643` export grid using Earth Engine's default resampling at `scale=10`.

## 2. Compositing Windows & Acquisition Logs
- **Annual Windows:** Each year `Y` (`2017`–`2026`) covers `Y-01-01` to `(Y+1)-01-01` (with `2026` covering available acquisitions through late November 2026).
- **Scene IDs & Exact Dates:** Full per-scene metadata (`year`, `scene_id`, `system_index`, `acquisition_utc`, `mgrs_tile`, `cloud_pct`) across all 629 intersecting scenes is recorded in `lake_project/s2_scenes_2017_2026.csv`.

## 3. Cloud Masking, Observation Counts & MNDWI Water Classification
- **Cloud & Shadow Masking:** Uses the Sentinel-2 Scene Classification Layer (`SCL`), masking out classes `[0, 1, 2, 3, 8, 9, 10, 11]` (No Data, Saturated/Defective, Dark Area Pixels, Cloud Shadows, Cloud Medium/High Probability, Thin Cirrus, Snow/Ice).
- **Valid Observation Count (`valid_obs_count_<year>.tif`):** Per-pixel `int32` sum of unmasked (`1`) observations across all scenes in the annual window.
- **Compositing & MNDWI (`bengaluru_mndwi_<year>.tif`):** Annual per-pixel median (`ee.ImageCollection.median()`) of `MNDWI = (B3 - B11) / (B3 + B11)` exported as `float32`.
- **Audited Water Mask (`water_mask_<year>_audited.tif`):** Exported as `uint8` (`nodata=255.0`) with:
  - `1` = Valid water (`valid_obs_count > 0` and `MNDWI > 0.0`)
  - `0` = Valid non-water (`valid_obs_count > 0` and `MNDWI <= 0.0`)
  - `255` = Invalid / zero valid observations (`valid_obs_count == 0`)

## 4. Lake Boundaries
- **GEE Asset:** `projects/lake-enchrochment/assets/bengaluru_lakes` (`181` unbuffered lake polygons, exported to `lake_project/bengaluru_lakes_unbuffered_181.geojson`).
- **Buffering:** Any `100 m` buffer used in downstream encroachment checks was applied dynamically in code and is not stored in the base boundary asset.
- **Official / Surveyed Records:** Surveyed cadastral / Full Tank Level (FTL) boundaries are maintained by Karnataka state authorities (KLCDA / BBMP / BDA / state revenue survey records) and are external to this GEE asset.

## 5. Higher-Resolution Imagery & Cross-Check Notes
- **NICFI / Planet:** `projects/planet-nicfi/assets/basemaps/asia` (~4.77 m) is not accessible on this GEE account; open GEE Sentinel-2 L2A remains at `10 m` (`20 m` SWIR) without artificial upscaling. Independent high-resolution visual checks (e.g., Bellandur and Varthur for 2019/2024) require Google Earth Pro historical imagery or licensed/Bhuvan VHR archives.
- **Latest File Versions:** Use `water_mask_<year>_audited.tif`, `bengaluru_mndwi_<year>.tif`, `valid_obs_count_<year>.tif` (`2017–2026`), and `rgb_composite_<year>.tif` / `multispectral_composite_<year>.tif` (`2019`, `2024`). Ignore legacy `bengaluru_water_mask_<year>.tif` and `(1)` duplicate files.
## 6. Monitoring & Annual Pipeline Harmonization
- **Grid & Boundaries:** Both the short-interval monitoring checks (`bengaluru_lakes_30d_*` / sub-annual runs) and the `2017–2026` annual or `Jan–Mar` audited exports use `EPSG:32643` at `10 m` resolution (`3373 × 3213`, bounds `[766080.0, 1421130.0, 798210.0, 1454860.0]`) and the `181` unbuffered polygons from `projects/lake-enchrochment/assets/bengaluru_lakes`. Any `100 m` buffer is applied dynamically in analysis rather than stored in the base boundary asset.
- **Masking, Index & NoData Rules:** Both workflows exclude `SCL` classes `[0, 1, 2, 3, 8, 9, 10, 11]`, compute `MNDWI = (B3 - B11) / (B3 + B11)` with water defined as `MNDWI > 0.0`, and assign `255` (`nodata=255.0`) where valid observations equal `0`.
- **Temporal Windowing:** Short-interval monitoring reflects recent or sub-annual conditions from a smaller set of passes (where sparse cloud-free views can increase `255` NoData pixels), whereas annual and `Jan–Mar` masks take the pixel-wise median across longer windows. Compare short-interval deltas against audited masks using `valid_obs_count` to account for observation density.
## Valid Observation Count (`valid_obs_count`) Definition
- `valid_obs_count` counts observations where the Sentinel-2 Scene Classification Layer (`SCL`) is valid (excluding classes `0, 1, 2, 3, 8, 9, 10, 11` for cloud, shadow, and no-data).
- It does not apply separate per-band mask checks on `B3` and `B11` individually; `B3` (`10 m`) and `B11` (`20 m`) are used together to compute `MNDWI = (B3 - B11) / (B3 + B11)` on `SCL`-valid observations, and pixels with `valid_obs_count == 0` are set to `255` in the audited water mask.
- If strict per-band mask checks on `B3` and `B11` are needed in a future run, `valid_mask` can also require `img.select("B3").mask()` and `img.select("B11").mask()`.
- ## High-Resolution Validation, Optional Layers & Surveyed Boundaries
- **High-Resolution Imagery (Bellandur & Varthur):** Open `COPERNICUS/S2_SR_HARMONIZED` data is `10 m` (`20 m` SWIR) and is not artificially upscaled. NICFI basemaps are not accessible on this Earth Engine account. For independent high-resolution validation of Bellandur and Varthur, use Google Earth Pro historical imagery or external sources such as NRSC Bhuvan or licensed commercial VHR imagery.
- **Sentinel-1 VV/VH & Monthly Water Persistence:** Both are feasible in Earth Engine on the same `EPSG:32643` `10 m` Bengaluru grid (`COPERNICUS/S1_GRD` `VV`/`VH` for cloud-free radar checks, and monthly `MNDWI > 0.0` wet-month counts across months `1–12` to separate seasonal from persistent water). They are not exported by default and can be generated on request.
- **Official Surveyed Lake Boundaries:** The project uses `projects/lake-enchrochment/assets/bengaluru_lakes` (`181` unbuffered polygons, exported as `bengaluru_lakes_unbuffered_181.geojson`), with any `100 m` buffer applied dynamically in code rather than stored in the asset. Formal surveyed cadastral or Full Tank Level (FTL) boundaries are maintained by Karnataka state/civic authorities (such as KLCDA, BBMP, or BDA) outside this pipeline.
## Optional Enhancements & Validation Notes
- **Seasonal Preprocessing Script (`seasonal_jfm_export.py`):** Added to version dry-season (`Jan–Mar`, `01-01` to `04-01`) exports (`valid_obs_jfm_<year>`, `mndwi_jfm_<year>`, `water_mask_jfm_<year>_audited` with `255` / `nodata=255.0`) on `EPSG:32643` at `10 m` (`BOUNDS_32643 = [766080.0, 1421130.0, 798210.0, 1454860.0]`) using `SCL` exclusion `[0, 1, 2, 3, 8, 9, 10, 11]`, `B3`/`B11` validity, and `MNDWI > 0.0`, while keeping existing annual `2017–2026` datasets unchanged.
- **Monthly Water-Frequency Exports:** Generated per-month (`01–12`) distinct valid observation day counts (`monthly_valid_obs_<year>_m<MM>.tif`) and monthly water frequency (`monthly_water_freq_<year>_m<MM>.tif`, ratio of `MNDWI > 0.0` days to valid days, `0.0` when valid days equal `0`) on the `EPSG:32643` `10 m` grid in `lake_project/` for persistence analysis.
- **Additional RGB & Multispectral Composites:** Added extra-year median composites (`rgb_<year>_extra.tif` with `B4, B3, B2` and `ms_<year>_extra.tif` with `B2, B3, B4, B8, B11, B12`) on `EPSG:32643` at `10 m` in `lake_project/` alongside existing composites.
- **Independent Reference Imagery Checks:** Sentinel-2 L2A remains at native `10 m` (`20 m` SWIR) without artificial upscaling, and NICFI basemaps are not accessible on this Earth Engine account. Independent visual and accuracy checks rely on Google Earth Pro historical imagery dates (including Bellandur and Varthur) and external sources such as NRSC Bhuvan or licensed commercial VHR data.
# Bengaluru Lakes Water Detection — V3 Pipeline Metadata

## Overview & Preservation Policy
- **Pipeline Version:** V3 Multi-Index & Aquatic Vegetation-Aware Water Classification (`COPERNICUS/S2_SR_HARMONIZED`).
- **Preservation:** All existing V1 and V2 datasets (`lake_project/` and earlier annual/JFM exports) remain untouched. V3 outputs are exported separately to `lake_project_v3/`.
- **Temporal Coverage & Incomplete Year Notice:** Covers `2017–2026` across separate **Annual** (`YYYY-01-01` to `YYYY-12-31`) and **JFM Dry-Season** (`YYYY-01-01` to `YYYY-04-01`) periods. **2026 is a partial/incomplete calendar year** and must be treated as incomplete in trend and change-detection analyses.

## Spatial Reference, Grid & Boundary Layer
- **CRS:** `EPSG:32643` (WGS 84 / UTM zone 43N).
- **Spatial Resolution:** `10 m` output grid (`scale = 10`, Cloud-Optimized GeoTIFF).
- **Extent (`BOUNDS_32643`):** `[766080.0, 1421130.0, 798210.0, 1454860.0]`.
- **Lake Reference Layer:** `projects/lake-enchrochment/assets/bengaluru_lakes` (`181` polygons; `LAKE_MASK` = `1` inside polygons, `0` outside; `50 m` focal buffer used only for adaptive Otsu histogram sampling).

## Preprocessing, Distinct-Date Deduplication & NoData Rules
- **Surface Reflectance Scaling:** `B2`, `B3`, `B4`, `B8`, `B11`, and `B12` are multiplied by `0.0001` at the scene level prior to index calculation (required for `AWEIsh`, `AWEInsh`, `MBWI`, and `EVI`).
- **Validity Masking:** Excludes `SCL` classes `[0, 1, 2, 3, 8, 9, 10, 11]` and requires valid masks on `B2`, `B3`, `B4`, `B8`, `B11`, and `B12`.
- **Distinct-Date Deduplication:** Scenes are grouped by UTC date (`YYYY-MM-dd`) into daily mosaics so overlapping granules on the same date do not inflate `valid_obs_days`.
- **NoData Conventions:** Missing / zero-observation pixels (`valid_obs_days == 0`) are preserved as `NoData` (`255` for `uint8` class/uncertainty masks; `-9999.0` for `float32` probability/index rasters) rather than `0`.

## Spectral Indices & V3 Classification Scheme
Computed at the individual-scene level before temporal aggregation:
- **Water Indices (5):** `NDWI`, `MNDWI`, `AWEIsh`, `AWEInsh`, `MBWI` (ensemble vote `water_vote` = fraction of these 5 indices greater than `0.0`).
- **Vegetation & Land Indices (4):** `NDVI`, `EVI`, `NDMI`, `NDBI`.
- **Aquatic Vegetation Rule:** Inside `LAKE_MASK == 1`, pixels with `NDVI >= 0.40`, `NDMI > 0.10`, and `NDBI < 0.0` are flagged for aquatic vegetation (`aquatic_veg_vote`) so floating macrophytes/algal mats (such as at Bellandur and Varthur) are separated from terrestrial land and open water.
- **Adaptive Thresholding:** Otsu threshold (`compute_otsu_threshold`) computed on median `MNDWI` inside the buffered lake zone (`50 m`), combined with `water_prob` ensemble voting.

### V3 Class Codes (`water_mask_<tag>_<year>_v3.tif`)
| Value | Meaning | Notes |
| :--- | :--- | :--- |
| `0` | Non-water / Land | Dry land, built-up, or non-water pixels outside open/veg-water criteria |
| `1` | Open Water | High ensemble water vote (`>= 0.60`) or `MNDWI > Otsu` with `water_prob >= 0.40` |
| `2` | Vegetation-Covered Water | Aquatic vegetation inside lakes (`veg_water_prob >= 0.50`, not classified as `1`) |
| `3` | Uncertain | Borderline/mixed signal (`water_prob >= 0.25` or `veg_water_prob >= 0.25`, not `1` or `2`) |
| `255` | NoData | Zero valid observation days (`valid_obs_days == 0`) |

### Uncertainty Mask (`uncertainty_<tag>_<year>_v3.tif`)
- `0`: Confident classification with `valid_obs_days >= 3`.
- `1`: Uncertain pixel (`uncertain` class or `valid_obs_days < 3`).
- `255`: NoData (`valid_obs_days == 0`).

## Exported File Naming Convention (`lake_project_v3/`)
For each `<tag>` (`annual` or `jfm`) and `<year>` (`2017–2026`):
- `water_mask_<tag>_<year>_v3.tif` (`uint8`, `noData = 255`)
- `uncertainty_<tag>_<year>_v3.tif` (`uint8`, `noData = 255`)
- `valid_obs_days_<tag>_<year>_v3.tif` (`int32` count of distinct valid observation days)
- `water_prob_<tag>_<year>_v3.tif` (`float32`, `noData = -9999.0`)
- `indices_9band_<tag>_<year>_v3.tif` (`float32` 9-band median stack: `NDWI`, `MNDWI`, `AWEIsh`, `AWEInsh`, `MBWI`, `NDVI`, `EVI`, `NDMI`, `NDBI`, `noData = -9999.0`)

## Validation & Reference Guidance
- Sentinel-2 L2A remains at native `10 m` (`20 m` SWIR) without artificial upscaling; NICFI basemaps are not accessible on this GEE account.
- Perform independent accuracy checks (confusion matrix, precision, recall, F1-score, IoU, overall accuracy) on held-out reference points from Google Earth Pro historical dates or external VHR/survey sources—especially across Bellandur, Varthur, and comparator lakes—before finalizing method selection.
