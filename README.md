# Bengaluru Lake Monitoring Pipeline

Automated weekly Sentinel-2 surface-water monitoring for 181 Bengaluru lakes using Google Earth Engine, GitHub Actions, and Google Drive.

## How It Works
- `monitor.py`: Pulls the trailing 30-day window of `COPERNICUS/S2_HARMONIZED` (`CLOUDY_PIXEL_PERCENTAGE < 30`), computes MNDWI (`B3` vs `B11`, threshold `0.0`), sums pixel area inside a `100m` lake buffer, and exports a CSV (`bengaluru_lakes_30d_YYYYMMDD.csv`) to the `lake_project` Drive folder.
- `.github/workflows/weekly_monitor.yml`: Runs `monitor.py` every Monday at 09:30 AM IST (`0 4 * * 1` UTC) or manually via **Actions -> Run workflow**.

## Key Details
- **GEE Project:** `lake-enchrochment`
- **Lake Asset:** `projects/lake-enchrochment/assets/bengaluru_lakes`
- **GitHub Secret Required:** `EARTHENGINE_TOKEN` (single-line JSON credentials from Earth Engine auth)

## Important Notes for Analysis
1. **Column name:** Earth Engine exports the water area column as `sum`; rename `sum` to `water_m2` (`water_ha = water_m2 / 10000`) in Python/Colab.
2. **Drive mount:** Mount Google Drive in Colab using the account that has access to `lake_project`. If accessed via **Shared with me**, add a shortcut into `My Drive/lake_project`.
3. **Noise check:** Filter out low-image windows (`n_images < 2`) and compare against same-season historical values before flagging encroachment.
