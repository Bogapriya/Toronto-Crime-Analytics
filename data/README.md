# Data

The raw CSV is not stored in this repository (it is large and is published by the Toronto Police Service).

1. Go to the Toronto Police Service **Public Safety Data Portal**: https://data.torontopolice.on.ca
2. Open the **Major Crime Indicators** open dataset and download it as CSV.
3. Save it as `data/raw/Major_Crime_Indicators.csv`.

The app reads these columns: `OCC_DATE`, `OCC_HOUR`, `OFFENCE`, `PREMISES_TYPE`,
`NEIGHBOURHOOD_158`, `LAT_WGS84`, `LONG_WGS84`.

## Cleaning applied by the app
- Rows containing the placeholder `NSA` ("not specified area") are removed.
- Rows with `0, 0` coordinates are removed.
- Dates and hours are converted to proper types; rows with unparseable coordinates are dropped.

The data is open data; check the licence terms on the portal and cite the Toronto Police Service when using it.
