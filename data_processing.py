
'''
Axel Doblado Cardenas
CSE 163
Final Project Part 3
data processing python file

Loads and cleans the two datasets used in the project: the 2025 County
Health Rankings data and the 2018 Census county boundary file. Also joins
them on county FIPS code so the health data can be mapped.
'''

import geopandas as gpd
import pandas as pd

HEALTH_PATH = 'data/analytic_data2025_v3.csv'
SHAPES_PATH = 'data/cb_2018_us_county_20m.zip'

# Original column name -> short name
COLUMNS = {
    '5-digit FIPS Code': 'fips',
    'Name': 'county',
    'Median Household Income raw value': 'median_income',
    'Poor or Fair Health raw value': 'poor_fair_health',
    'Poor Physical Health Days raw value': 'poor_physical_days',
    'Poor Mental Health Days raw value': 'poor_mental_days',
    'Life Expectancy raw value': 'life_expectancy',
    'Uninsured raw value': 'uninsured',
    'Feelings of Loneliness raw value': 'loneliness',
    'Lack of Social and Emotional Support raw value': 'lack_support',
}

# Health measures compared between low and high income counties
MEASURES = ['poor_fair_health', 'poor_physical_days', 'poor_mental_days',
            'life_expectancy', 'uninsured', 'loneliness', 'lack_support']


def load_health(path: str) -> pd.DataFrame:
    '''
    Reads the County Health Rankings CSV (skipping its second header row),
    keeps only Washington counties, keeps and renames the columns in COLUMNS,
    and adds an 'income_group' column: 'High' if the county's median income
    is above the median of all counties, otherwise 'Low'.
    '''
    df = pd.read_csv(path, skiprows=[1], low_memory=False)
    wa = df[(df['State Abbreviation'] == 'WA') &
            (df['County FIPS Code'] != 0)]
    wa = wa[list(COLUMNS.keys())].rename(columns=COLUMNS)
    cutoff = wa['median_income'].median()
    wa['income_group'] = wa['median_income'].apply(
        lambda income: 'High' if income > cutoff else 'Low')
    return wa.reset_index(drop=True)


def load_shapes(path: str) -> gpd.GeoDataFrame:
    '''
    Reads the Census county boundary file and returns only Washington
    counties (state code '53'), with a numeric 'fips' column made from
    the text GEOID column so it can be joined with the health data.
    '''
    shapes = gpd.read_file(path)
    shapes = shapes[shapes['STATEFP'] == '53']
    shapes['fips'] = shapes['GEOID'].astype(int)
    return shapes[['fips', 'geometry']]


def merge_data(shapes: gpd.GeoDataFrame,
               health: pd.DataFrame) -> gpd.GeoDataFrame:
    '''
    Joins the county shapes with the health data on FIPS code using an
    inner join, so only counties found in both datasets are kept.
    '''
    return shapes.merge(health, on='fips')
