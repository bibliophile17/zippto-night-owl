from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / 'data' / 'orders_clean.parquet'
BANDS = ['00-02', '02-04', '06-12', '12-17', '17-22', '22-24']
PERIODS = ['Since launch', 'Before launch', 'All 16 weeks']
ROWS = 500

st.set_page_config(page_title='Zippto Night Owl', layout='wide')


@st.cache_resource   # one shared copy (never modified below), to save memory on the free host
def load():
    o = pd.read_parquet(DATA, columns=['order_id', 'customer_id', 'store_id', 'city', 'ist', 'hr', 'night',
                                       'post', 'week', 'gmv', 'discount', 'delivery_fee', 'on_time', 'grp',
                                       'net_rev', 'rider', 'packaging', 'store_cost'])
    o['margin_before_store'] = o.net_rev - o.rider - o.packaging
    o['margin_after_store'] = o.margin_before_store - o.store_cost
    o['band'] = pd.cut(o.hr, [-1, 1, 3, 11, 16, 21, 23], labels=BANDS).astype(str)
    o['week'] = o.week.astype(str).str[:10]
    return o


def repeat_rate(df):
    """% of customers in df with 2 or more orders in df. NaN if df has no customers."""
    n = df.groupby('customer_id').size()
    return (n >= 2).mean() * 100 if len(n) else float('nan')


def night_repeat_rate(df):
    """Same, counting only night orders since launch (the Q8 definition)."""
    return repeat_rate(df[df.night & df.post])


def summary(df, by):
    g = df.groupby(by).agg(orders=('gmv', 'size'), gmv=('gmv', 'sum'), aov=('gmv', 'mean'),
                           margin_per_order=('margin', 'mean'), on_time_pct=('on_time', 'mean'))
    g['on_time_pct'] *= 100
    g['repeat_pct'] = pd.Series({k: repeat_rate(d) for k, d in df.groupby(by)})
    g['night_repeat_pct'] = pd.Series({k: night_repeat_rate(d) for k, d in df.groupby(by)})
    return g.round(2)


def money(x, decimals=0, scale=1, unit=''):
    sign = '−' if x < 0 else ''
    return f'{sign}₹{abs(x) / scale:,.{decimals}f}{unit}'


def pct(x):
    return '—' if pd.isna(x) else f'{x:.1f}%'


full = load()
st.title('Zippto Night Owl')

# Options always come from the FULL data, so one filter never resets another.
period = st.sidebar.radio('Period', PERIODS, key='period')
picks = {}
for col, label, options in [('city', 'City', sorted(full.city.unique())),
                            ('band', 'Hour band', BANDS),
                            ('week', 'Week', sorted(full.week.unique())),
                            ('grp', 'Experiment group', sorted(full.grp.unique()))]:
    picks[col] = st.sidebar.multiselect(label, options, key=col)

o = full
if period != 'All 16 weeks':
    o = o[o.post == (period == 'Since launch')]
for col, chosen in picks.items():
    if chosen:
        o = o[o[col].isin(chosen)]
if o.empty:
    st.info('No orders match these filters. Check that the Period includes the selected weeks. '
            'Night hours have no orders before launch.')
    st.stop()

# The night store cost is shared by both experiment groups, so it is not
# split between them when a single group is being viewed.
one_group = len(picks['grp']) == 1
margin_col = 'margin_before_store' if one_group else 'margin_after_store'
margin_label = 'Margin before store cost / order' if one_group else 'Margin after store cost / order'
o = o.assign(margin=o[margin_col])

tiles = [('Orders', f'{len(o):,}'), ('GMV', money(o.gmv.sum(), 2, 1e6, 'M')),
         ('AOV', money(o.gmv.mean())), (margin_label, money(o.margin.mean(), 2)),
         ('Repeat rate (all orders)', pct(repeat_rate(o))),
         ('Night repeat rate', pct(night_repeat_rate(o))),
         ('On-time', pct(o.on_time.mean() * 100))]
for row in (tiles[:4], tiles[4:]):
    for column, (name, value) in zip(st.columns(4), row):
        column.metric(name, value)

st.caption('Margin excludes refunds. Repeat rate: share of customers with 2+ orders inside the current '
           'selection. Night repeat rate counts only night orders since launch. '
           'On-time uses each order’s promise: 15 minutes at night, 10 by day, so night and day '
           'percentages do not compare delivery speed.')
if one_group:
    st.caption('One experiment group selected: margin is shown before the night store cost. Groups are '
               'assignments made at launch; orders before launch are not affected by them.')

st.subheader('Weekly trend')
st.caption(f'margin_per_order is: {margin_label.lower()}. Repeat rates in this chart are within each week.')
metric = st.selectbox('Trend metric', ['orders', 'gmv', 'aov', 'margin_per_order', 'on_time_pct',
                                       'repeat_pct', 'night_repeat_pct'])
trend = summary(o, 'week')[metric]
(st.line_chart if len(trend) > 1 else st.bar_chart)(trend)

st.subheader('Drill down: city → store → orders')
st.dataframe(summary(o, 'city'), width='stretch')
city = st.selectbox('City', sorted(o.city.unique()))
sub = o[o.city == city]
st.dataframe(summary(sub, 'store_id'), width='stretch')
store = st.selectbox('Store', sorted(sub.store_id.unique()))
orders = sub[sub.store_id == store].sort_values('ist', ascending=False)
st.caption(f'Showing the latest {min(len(orders), ROWS):,} of {len(orders):,} orders.')
st.dataframe(orders.head(ROWS)[['order_id', 'ist', 'gmv', 'discount', 'delivery_fee', 'margin',
                                'on_time', 'grp']], hide_index=True)
