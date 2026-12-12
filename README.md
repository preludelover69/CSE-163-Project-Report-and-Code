# Health and Wellbeing Across Washington Counties

CSE 163 Final Project, Axel Doblado Cardenas

This project compares income and health across Washington's 39 counties. It uses the 2025 County Health Rankings data and the 2018 Census county boundary file.

## 1. Install libraries

```
pip install pandas geopandas plotly flake8
```

## 2. Download the data

Make a folder named `data` in the project folder. Put both files below in it, and keep the names exactly as shown.

1. **County Health Rankings 2025 CSV** (`analytic_data2025_v3.csv`)
   - Go to https://www.countyhealthrankings.org/health-data/methodology-and-sources/rankings-data-documentation
   - Under "2025 County Health Rankings", download the "National Data & Documentation" CSV.
2. **Census county boundaries** (`cb_2023_us_county_20m.zip`)
   - Direct download: https://www2.census.gov/geo/tiger/GENZ2018/shp/cb_2018_us_county_20m.zip
   - Do not unzip it. geopandas reads the zip file directly.

## 3. Folder layout

```
project/
├── README.md
├── data_processing.py
├── analysis.py
├── test_project.py
├── data/
│   ├── analytic_data2025_v3.csv
│   └── cb_2018_us_county_20m.zip
├── test_data/
│   ├── small_counties.csv
│   └── small_shapes.geojson
└── figures/          (make this empty folder before running)
```

## 4. Files

- `data_processing.py`: loads both datasets, keeps only Washington counties, renames columns, adds the High/Low income group, and joins the health data to the county shapes on FIPS code.
- `analysis.py`: answers the four research questions, prints the results and saves 5 plotly figures as HTML in `figures/`.
- `test_project.py`: tests the functions on the small files in `test_data/` and checks the real data.

## 5. Run

From the project folder:

```
mkdir figures
python analysis.py
python test_project.py
```

To save a figure as a PNG, open the HTML file in a browser and click the camera icon in the plot's toolbar.
