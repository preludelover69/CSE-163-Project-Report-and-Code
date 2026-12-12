
'''
Axel Doblado Cardenas
CSE 163
Final Project Part 3
data analysis python file

Runs the analysis for the four research questions about income and
health in Washington counties, prints the results, and saves the plotly
figures to the figures folder as HTML files.
'''

import geopandas as gpd
import pandas as pd
import plotly.express as px

import data_processing

# Readable labels for plot axes and legends
LABELS = {
    'median_income': 'Median household income ($)',
    'poor_fair_health': 'Proportion in poor or fair health',
    'poor_physical_days': 'Avg. poor physical health days per month',
    'loneliness': 'Proportion who feel lonely',
    'lack_support': 'Proportion lacking social/emotional support',
    'income_group': 'Income group',
    'pct_diff': '% difference (low vs. high income)',
    'measure': 'Health measure',
}


def income_correlations(df: pd.DataFrame) -> dict[str, float]:
    '''
    RQ1: returns a dictionary from each health measure to its correlation
    with median household income.
    '''
    return {measure: df['median_income'].corr(df[measure])
            for measure in data_processing.MEASURES}


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    '''
    RQ2: returns the average of each health measure for low and high
    income counties, plus the percent difference of the low income
    average from the high income average, sorted from largest difference
    to smallest (ignoring sign).
    '''
    result = df.groupby('income_group')[data_processing.MEASURES].mean().T
    result['pct_diff'] = (result['Low'] - result['High']) / result['High']
    result['pct_diff'] = result['pct_diff'] * 100
    return result.sort_values('pct_diff', key=abs, ascending=False)


def top_counties(df: pd.DataFrame, n: int) -> pd.DataFrame:
    '''
    RQ4: returns the n counties with the most poor physical health days,
    with their median income and income group.
    '''
    cols = ['county', 'poor_physical_days', 'median_income', 'income_group']
    return df.sort_values('poor_physical_days', ascending=False)[cols].head(n)


def plot_scatter(df: pd.DataFrame, x: str, y: str, title: str,
                 file_name: str) -> None:
    '''
    Saves a scatter plot of y against x, one point per county, colored
    by income group.
    '''
    fig = px.scatter(df, x=x, y=y, color='income_group',
                     hover_name='county', labels=LABELS, title=title)
    fig.write_html('figures/' + file_name)


def plot_group_differences(groups: pd.DataFrame) -> None:
    '''
    RQ2: saves a horizontal bar chart of the percent difference between
    low and high income counties for each health measure.
    '''
    plot_df = groups.reset_index().rename(columns={'index': 'measure'})
    fig = px.bar(plot_df, x='pct_diff', y='measure', orientation='h',
                 labels=LABELS,
                 title='Percent difference between low- and high-income '
                       'county averages')
    fig.write_html('figures/group_differences.html')


def plot_map(gdf: gpd.GeoDataFrame, column: str, title: str,
             file_name: str) -> None:
    '''
    Saves a map of Washington counties colored by the given column.
    '''
    fig = px.choropleth(gdf, geojson=gdf.geometry, locations=gdf.index,
                        color=column, hover_name='county', labels=LABELS,
                        title=title)
    fig.update_geos(fitbounds='locations', visible=False)
    fig.write_html('figures/' + file_name)


def main():
    pd.set_option('display.width', 120)
    wa = data_processing.load_health(data_processing.HEALTH_PATH)
    shapes = data_processing.load_shapes(data_processing.SHAPES_PATH)
    merged = data_processing.merge_data(shapes, wa)
    print('Counties:', len(wa), ' Joined counties:', len(merged))

    print('\nRQ1: correlation of each measure with median income')
    for measure, r in income_correlations(wa).items():
        print(f'  {measure}: {r:.3f}')

    print('\nRQ2: low vs. high income averages')
    groups = compare_groups(wa)
    print(groups)

    print('\nRQ3: loneliness vs. lack of support:',
          round(wa['loneliness'].corr(wa['lack_support']), 3))

    print('\nRQ4: counties with the most poor physical health days')
    print(top_counties(wa, 5))

    plot_scatter(wa, 'median_income', 'poor_fair_health',
                 'Median income vs. poor or fair health',
                 'income_vs_health.html')
    plot_group_differences(groups)
    plot_scatter(wa, 'lack_support', 'loneliness',
                 'Lack of social and emotional support vs. loneliness',
                 'support_vs_loneliness.html')
    plot_map(merged, 'median_income', 'Median household income by county',
             'map_income.html')
    plot_map(merged, 'poor_physical_days',
             'Average poor physical health days by county',
             'map_physical_days.html')


if __name__ == '__main__':
    main()
