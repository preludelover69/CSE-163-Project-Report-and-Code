
'''
Axel Doblado Cardenas
CSE 163
Final Project Part 3
Tests for data_processing.py and analysis.py.

test_data/small_counties.csv has the same layout as the real health data
with a Washington statewide row, 4 Washington counties (Alpha, Beta,
Gamma, Delta, with incomes 40k, 50k, 60k, 70k), and 1 Oregon county.
test_data/small_shapes.geojson has shapes for Alpha, Beta, and Gamma,
one extra Washington county, and one Oregon county.
'''

import math
import analysis
import data_processing

SMALL_CSV = 'test_data/small_counties.csv'
SMALL_SHAPES = 'test_data/small_shapes.geojson'


def test_load_health() -> None:
    '''
    Only the 4 Washington counties should be kept. The median income is
    55k, so Alpha and Beta are Low and Gamma and Delta are High.
    '''
    wa = data_processing.load_health(SMALL_CSV)
    assert list(wa['county']) == ['Alpha County', 'Beta County',
                                  'Gamma County', 'Delta County']
    assert list(wa['income_group']) == ['Low', 'Low', 'High', 'High']


def test_load_and_merge_shapes() -> None:
    '''
    The shapes file has 4 Washington counties, but only Alpha, Beta, and
    Gamma are also in the health data, so the join keeps 3 rows.
    '''
    shapes = data_processing.load_shapes(SMALL_SHAPES)
    assert list(shapes['fips']) == [53001, 53003, 53005, 53099]
    merged = data_processing.merge_data(
        shapes, data_processing.load_health(SMALL_CSV))
    assert sorted(merged['county']) == ['Alpha County', 'Beta County',
                                        'Gamma County']


def test_income_correlations() -> None:
    '''
    Income (40, 50, 60, 70) vs poor or fair health (0.3, 0.2, 0.2, 0.1):
    deviations (-15, -5, 5, 15) and (0.1, 0, 0, -0.1), so
    r = -3 / sqrt(500 * 0.02) = -0.9487.
    Life expectancy (70, 75, 80, 85) rises in a straight line with
    income, so r = 1.
    '''
    r = analysis.income_correlations(data_processing.load_health(SMALL_CSV))
    assert math.isclose(r['poor_fair_health'], -3 / math.sqrt(500 * 0.02))
    assert math.isclose(r['life_expectancy'], 1.0)


def test_compare_groups() -> None:
    '''
    Poor or fair health: Low = (0.3, 0.2) average 0.25, High = (0.2, 0.1)
    average 0.15, so pct_diff = (0.25 - 0.15) / 0.15 * 100 = 66.67.
    Poor physical days: Low = (5, 4), High = (6, 3), both average 4.5,
    so pct_diff = 0, the smallest, which should be sorted last.
    '''
    groups = analysis.compare_groups(data_processing.load_health(SMALL_CSV))
    assert math.isclose(groups.loc['poor_fair_health', 'Low'], 0.25)
    assert math.isclose(groups.loc['poor_fair_health', 'High'], 0.15)
    assert math.isclose(groups.loc['poor_fair_health', 'pct_diff'], 200 / 3)
    assert math.isclose(groups.loc['poor_physical_days', 'pct_diff'], 0,
                        abs_tol=1e-9)
    assert groups.index[-1] == 'poor_physical_days'


def test_top_counties() -> None:
    '''
    Poor physical days are Alpha 5, Beta 4, Gamma 6, Delta 3 (the Oregon
    county has 9 but should already be filtered out), so the top 2 are
    Gamma then Alpha.
    '''
    top = analysis.top_counties(data_processing.load_health(SMALL_CSV), 2)
    assert list(top['county']) == ['Gamma County', 'Alpha County']


def test_real_data() -> None:
    '''
    Washington has 39 counties, each listed once, and all 39 should match
    a county shape.
    '''
    wa = data_processing.load_health(data_processing.HEALTH_PATH)
    assert len(wa) == 39
    assert wa['fips'].duplicated().sum() == 0
    shapes = data_processing.load_shapes(data_processing.SHAPES_PATH)
    assert len(data_processing.merge_data(shapes, wa)) == 39


def main():
    test_load_health()
    test_load_and_merge_shapes()
    test_income_correlations()
    test_compare_groups()
    test_top_counties()
    test_real_data()
    print('All tests passed!')


if __name__ == '__main__':
    main()
