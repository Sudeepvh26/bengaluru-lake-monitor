import datetime
import os
import ee

creds_dir = os.path.expanduser("~/.config/earthengine")
os.makedirs(creds_dir, exist_ok=True)
with open(os.path.join(creds_dir, "credentials"), "w") as f:
  f.write(os.environ["EARTHENGINE_TOKEN"])

ee.Initialize(project="lake-enchrochment")

lakes = ee.FeatureCollection(
    "projects/lake-enchrochment/assets/bengaluru_lakes"
)
city_bounds = lakes.geometry().bounds()
THRESH = 0.0

end_date = datetime.datetime.now(datetime.timezone.utc)
start_date = end_date - datetime.timedelta(days=30)

col = (
    ee.ImageCollection("COPERNICUS/S2_HARMONIZED")
    .filterBounds(city_bounds)
    .filterDate(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 30))
)

n_images = col.size()
img = col.median().clip(city_bounds)

mndwi = img.normalizedDifference(["B3", "B11"]).rename("mndwi")
ndvi = img.normalizedDifference(["B8", "B4"]).rename("ndvi")

water_m2 = mndwi.gt(THRESH).multiply(ee.Image.pixelArea()).rename("water_m2")
buffered = lakes.map(lambda f: f.buffer(100))

stats = water_m2.reduceRegions(
    collection=buffered,
    reducer=ee.Reducer.sum(),
    scale=10,
).map(
    lambda f: f.set({
        "window_start": start_date.strftime("%Y-%m-%d"),
        "window_end": end_date.strftime("%Y-%m-%d"),
        "n_images": n_images,
    })
)

task = ee.batch.Export.table.toDrive(
    collection=stats,
    description=f"bengaluru_lakes_30d_{end_date.strftime('%Y%m%d')}",
    folder="lake_project",
    fileFormat="CSV",
)
task.start()
print("Queued 30-day lake check.")
