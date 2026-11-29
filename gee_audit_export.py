import ee

CRS = "EPSG:32643"
SCALE = 10
BOUNDS_32643 = [766080.0, 1421130.0, 798210.0, 1454860.0]
REGION = ee.Geometry.Rectangle(BOUNDS_32643, proj=CRS, evenOdd=False)

MNDWI_THRESHOLD = 0.0
DRIVE_FOLDER = "lake_project"
INVALID_SCL_CLASSES = [0, 1, 2, 3, 8, 9, 10, 11]


def mask_s2_sr_with_indices(img):
  """Mask invalid SCL pixels and attach MNDWI and valid_obs bands."""
  scl = img.select("SCL")
  valid_mask = ee.Image(1)
  for code in INVALID_SCL_CLASSES:
    valid_mask = valid_mask.And(scl.neq(code))

  valid_obs = valid_mask.toInt16().rename("valid_obs")
  mndwi = (
      img.select("B3")
      .subtract(img.select("B11"))
      .divide(img.select("B3").add(img.select("B11")))
      .rename("mndwi")
  )
  return img.addBands([mndwi, valid_obs]).updateMask(valid_mask)


def mask_s2_sr_only(img):
  """Mask invalid SCL pixels for spectral composites."""
  scl = img.select("SCL")
  valid_mask = ee.Image(1)
  for code in INVALID_SCL_CLASSES:
    valid_mask = valid_mask.And(scl.neq(code))
  return img.updateMask(valid_mask)


def start_export(img, desc, prefix, nodata_val=None):
  fmt_opts = {"cloudOptimized": True}
  if nodata_val is not None:
    fmt_opts["noData"] = nodata_val

  ee.batch.Export.image.toDrive(
      image=img,
      description=desc,
      folder=DRIVE_FOLDER,
      fileNamePrefix=prefix,
      region=REGION,
      scale=SCALE,
      crs=CRS,
      maxPixels=1e13,
      formatOptions=fmt_opts,
  ).start()
  print(f"Queued: {desc}")


def export_year_audit(year):
  """Export valid_obs_count, annual median MNDWI, and 0/1/255 audited mask."""
  col = (
      ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
      .filterBounds(REGION)
      .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
      .map(mask_s2_sr_with_indices)
  )

  valid_obs_count = (
      col.select("valid_obs")
      .sum()
      .unmask(0)
      .clip(REGION)
      .toInt32()
      .rename("valid_obs_count")
  )

  mndwi_median = (
      col.select("mndwi")
      .median()
      .clip(REGION)
      .toFloat()
      .rename("mndwi")
  )

  has_valid_obs = valid_obs_count.gt(0)
  water_binary = mndwi_median.gt(MNDWI_THRESHOLD).toUint8()
  audited_mask = (
      water_binary.where(has_valid_obs.Not(), 255)
      .unmask(255)
      .toUint8()
      .rename("water_mask")
  )

  start_export(
      valid_obs_count,
      f"valid_obs_count_{year}",
      f"valid_obs_count_{year}",
      nodata_val=None,
  )
  start_export(
      mndwi_median,
      f"bengaluru_mndwi_{year}",
      f"bengaluru_mndwi_{year}",
      nodata_val=None,
  )
  start_export(
      audited_mask,
      f"water_mask_{year}_audited",
      f"water_mask_{year}_audited",
      nodata_val=255,
  )


def export_composites(year):
  """Export cloud-masked RGB (B4, B3, B2) and 6-band MS composites."""
  col = (
      ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
      .filterBounds(REGION)
      .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
      .map(mask_s2_sr_only)
  )

  rgb_comp = (
      col.select(["B4", "B3", "B2"])
      .median()
      .clip(REGION)
      .toInt16()
      .rename(["red_B4", "green_B3", "blue_B2"])
  )

  ms_comp = (
      col.select(["B2", "B3", "B4", "B8", "B11", "B12"])
      .median()
      .clip(REGION)
      .toInt16()
      .rename(["B2", "B3", "B4", "B8", "B11", "B12"])
  )

  start_export(rgb_comp, f"rgb_composite_{year}", f"rgb_composite_{year}")
  start_export(
      ms_comp,
      f"multispectral_composite_{year}",
      f"multispectral_composite_{year}",
  )


if __name__ == "__main__":
  ee.Initialize()

  # Batch 1: 2017–2021
  for yr in range(2017, 2022):
    export_year_audit(yr)

  # Batch 2: 2022–2026
  for yr in range(2022, 2027):
    export_year_audit(yr)

  # Composites for 2019 and 2024
  for yr in (2019, 2024):
    export_composites(yr)
