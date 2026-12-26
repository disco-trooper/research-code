#!/bin/bash
# Stáhne vstupy zkoušky, po jednom souboru, do mapa-lodi/data/ (asi 1,3 GB).
# robots.txt a podmínky všech tří webů byly přečteny předem, viz README.md.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data
P=https://data.pypsa.org/workflows/eur
E=https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/0f2f3ff1-30ef-49e1-96e7-8ca78d58a07c/attachments

stahni() { # jméno, adresa
  if [ -s "data/$1" ]; then echo "mám $1"; return; fi
  echo "stahuji $1"
  curl -fsSL --max-time 3000 -o "data/$1.cast" "$2"
  mv "data/$1.cast" "data/$1"
  sleep 10
}

stahni GEBCO_2014_2D.nc "$P/gebco/2014/GEBCO_2014_2D.nc"
stahni World_EEZ_v12_20231025_LR.zip "$P/eez/v12_20231025/World_EEZ_v12_20231025_LR.zip"
stahni natura.tiff "$P/natura/2025-08-15/natura.tiff"
stahni ref-nuts-2021-01m.geojson.zip "$P/eu_nuts2021/2021-01-01/ref-nuts-2021-01m.geojson.zip"
stahni shipdensity_global.zip "https://zenodo.org/records/16894236/files/shipdensity_global.zip?download=1"
stahni EMODnet_HA_Vessel_Density_allAvg.zip "$E/EMODnet_HA_Vessel_Density_allAvg.zip"
[ -s data/ShipDensity_OilGas.zip ] || { echo "Ropnou vrstvu stáhněte ručně do data/ShipDensity_OilGas.zip, viz README.md"; exit 1; }
(cd data && shasum -a 256 *.zip *.nc *.tiff)
