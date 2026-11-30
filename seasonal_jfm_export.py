import ee

try:
  ee.Initialize(project="lake-enchrochment")
except Exception:
  ee.Authenticate()
  ee.Initialize(project="lake-enchrochment")

CRS = "EPSG:32643"
SCALE = 10
BOUNDS_32643 = [766080.0, 1421130.0, 798210.0, 1454860.0]
REGION = ee.Geometry.Rectangle(BOUNDS_32643, proj=CRS, evenOdd=False)

SEASON_TAG = "jfm"
START_MD = "-01-01"
END_MD = "-04-01"
DRIVE_FOLDER = "lake_project"
INVALID_SCL = [0, 1, 2, 3, 8, 9, 10, 11]


def prep_season_image(img):
  scl = img.select("SCL")
  valid = ee.Image(1)
  for code in INVALID_SCL:
    valid = valid.And(scl.neq(code))
  valid = valid.And(img.select("B3").mask()).And(img.select("B11").mask())

  mndwi = (
      img.select("B3")
      .subtract(img.select("B11"))
      .divide(img.select("B3").add(img.select("B11")))
      .rename("mndwi")
  )
  return (
      img.addBands([mndwi, valid.toInt16().rename("valid_obs")])
      .updateMask(valid)
      .set("date_str", img.date().format("YYYY-MM-dd"))
  )


def export_season_range(years):
  for yr in years:
    col = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(REGION)
        .filterDate(f"{yr}{START_MD}", f"{yr}{END_MD}")
        .map(prep_season_image)
    )

    obs_count = (
        col.select("valid_obs")
        .sum()
        .unmask(0)
        .clip(REGION)
        .toInt32()
        .rename("valid_obs_count")
    )
    mndwi_med = (
        col.select("mndwi").median().clip(REGION).toFloat().rename("mndwi")
    )
    water_mask = (
        mndwi_med.gt(0.0)
        .toUint8()
        .where(obs_count.gt(0).Not(), 255)
        .unmask(255)
        .toUint8()
        .rename("water_mask")
    )

    tasks = [
        (obs_count, f"valid_obs_{SEASON_TAG}_{yr}", None),
        (mndwi_med, f"mndwi_{SEASON_TAG}_{yr}", None),
        (water_mask, f"water_mask_{SEASON_TAG}_{yr}_audited", 255),
    ]
    for img_out, prefix, nodata_val in tasks:
      fmt = {"cloudOptimized": True}
      if nodata_val is not None:
        fmt["noData"] = nodata_val
      ee.batch.Export.image.toDrive(
          image=img_out,
          description=prefix,
          folder=DRIVE_FOLDER,
          fileNamePrefix=prefix,
          region=REGION,
          scale=SCALE,
          crs=CRS,
          maxPixels=1e13,
          formatOptions=fmt,
      ).start()
      print(f"Queued: {prefix}")


if __name__ == "__main__":
  export_season_range(range(2019, 2026))
