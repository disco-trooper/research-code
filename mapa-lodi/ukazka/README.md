# Ship density check for PyPSA-Eur

PyPSA-Eur excludes offshore wind where the World Bank ship density raster exceeds `ship_threshold: 400`, that is 400 × 8760 × 6 = 21,024,000. This script checks that raster in Danish waters. It reads the same files the model downloads (commit `d2824381`) and does not need PyPSA-Eur itself.

## Run it

You need [uv](https://docs.astral.sh/uv/) and 0.7 GB of disk space. The download is about 630 MB, the script itself runs in under a minute.

```sh
mkdir shipdata
base=https://data.pypsa.org/workflows/eur
curl -f --output-dir shipdata -O $base/ship_raster/v5/shipdensity_global.zip
curl -f --output-dir shipdata -O $base/eez/v12_20231025/World_EEZ_v12_20231025_LR.zip
curl -f --output-dir shipdata -O $base/gebco/2014/GEBCO_2014_2D.nc
curl -f --output-dir shipdata -O $base/natura/2025-08-15/natura.tiff
uv run ship_density_check.py shipdata
```

## What you should see

```text
Threshold: 21,024,000
Danish cells above it: 351,973 of 602,114

Longest west-east run of neighbouring cells rising by exactly 1: 16 cells,
at 56.720 N, 10.572 to 10.647 E. First ten:
  31301095, 31301096, 31301097, 31301098, 31301099, 31301100, 31301101, 31301102, 31301103, 31301104

Cells with an almost equal value nearby in the same row: 59.2 %
Same test against a row 50 rows away (control): 0.00 %

Open to offshore wind without the ship layer: 85,239 km2
Removed by the ship layer: 52,982 km2 = 62.2 %
```

## What it means

- **Running numbers.** Real counts around 30 million would not rise by exactly 1 from one cell to the next. The control compares each row with a row 50 cells away and finds no such pairs. The test covers Denmark only. In some countries, such as the Netherlands and Belgium, a similar test finds the pattern in less than half of the cells.
- **Removed area.** "Open" means that a cell passes the model's depth limits (0 to 1000 m for the three offwind types together) and lies outside Natura 2000. It does not mean the sea is free for wind farms, because ships still need room.

## Limits

- This is not a PyPSA-Eur run. The script tests points on the raster's own 0.005° grid, while the model resamples to 200 m. Our calculation with atlite and the model's settings gives 62.0 % for Denmark.
- Cell areas use a sphere, so the km² values are good to about 1 %.
- The script does not say what a correct map would exclude, or how costs would change.

## Data

Ship density: World Bank and IMF, CC BY 4.0. Maritime boundaries: Marine Regions v12, CC BY 4.0. Bathymetry: GEBCO 2014. Protected areas: Natura 2000, EEA, CC BY 4.0. All files come from the PyPSA data archive.
