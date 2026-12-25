from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
NIGHT = ['00-02', '02-04']
DAY = ['06-12', '12-17', '17-22', '22-24']


def run(period=None, **filters):
    app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=300).run()
    if period:
        app.radio(key='period').set_value(period).run()
    for key, value in filters.items():   # one at a time, like a real user
        app.multiselect(key=key).set_value(value).run()
    assert not app.exception
    return app


def tiles(app):
    return {m.label: m.value for m in app.metric}


@pytest.fixture(scope='module')
def data():
    return pd.read_parquet(ROOT / 'data' / 'orders_clean.parquet')


def test_default_is_since_launch(data):
    t = tiles(run())
    assert t['Orders'] == f'{data.post.sum():,}' == '173,726'
    assert t['Margin after store cost / order'] == '₹77.13'
    assert t['Night repeat rate'] == '85.7%'          # Q8 = 85.72


def test_all_orders_repeat_matches_direct_calculation(data):
    n = data[data.post].groupby('customer_id').size()
    assert tiles(run())['Repeat rate (all orders)'] == f'{(n >= 2).mean():.1%}'


def test_later_filter_does_not_reset_week():
    app = run('All 16 weeks', week=['2026-08-03'])
    assert tiles(app)['Orders'] == '17,931'
    app.multiselect(key='band').set_value(NIGHT).run()
    assert app.multiselect(key='week').value == ['2026-08-03']
    assert not app.metric and 'No orders match' in app.info[0].value


def test_day_only_has_no_night_repeat():
    assert tiles(run(band=DAY))['Night repeat rate'] == '—'


def test_night_margin():
    assert tiles(run(band=NIGHT))['Margin after store cost / order'] == '−₹21.52'


@pytest.mark.parametrize('group, margin', [('free_delivery', '₹37.26'), ('control', '₹61.99')])
def test_group_margin_is_before_store_cost(group, margin):
    t = tiles(run(band=NIGHT, grp=[group]))
    assert t['Margin before store cost / order'] == margin
    assert 'Margin after store cost / order' not in t


def test_city_table_uses_same_repeat_definitions(data):
    table = run().dataframe[0].value
    d = data[data.post & (data.city == 'Mumbai')]
    every = d.groupby('customer_id').size()
    night = d[d.night].groupby('customer_id').size()
    assert table.loc['Mumbai', 'repeat_pct'] == round((every >= 2).mean() * 100, 2)
    assert table.loc['Mumbai', 'night_repeat_pct'] == round((night >= 2).mean() * 100, 2)
