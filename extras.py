"""Rs 25 night-fee scenario, night promise vs actual time, and a 4-week night forecast."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def run():
    o = pd.read_parquet(ROOT / 'data/orders_clean.parquet')
    costs = json.loads((ROOT / 'data/cost_sheet.json').read_text(encoding='utf-8'))
    store_cost = costs['night_store_cost_per_store_per_night_inr']
    stores = pd.read_csv(ROOT / 'data/stores.csv')
    enabled = stores[stores.night_enabled]
    users = pd.read_csv(ROOT / 'data/experiment_assignment.csv')
    n = o[o.night & o.post].assign(vm=lambda x: x.net_rev - x.rider - x.packaging,
                                   date=lambda x: x.ist.dt.normalize())
    dates = pd.date_range('2026-09-28', o.ist.max().normalize())
    nights = len(dates)
    control = n[n.grp == 'control']
    scale = len(users) / (users.experiment_group == 'control').sum()   # control behaviour for all users
    rng = np.random.default_rng(1)
    cities = {}
    for city, g in control.groupby('city'):
        count = int((enabled.city == city).sum())
        daily = (g.groupby('date').vm.sum().reindex(dates, fill_value=0).to_numpy() * scale / count - store_cost)
        boot = daily[rng.integers(0, nights, (10000, nights))].mean(axis=1)
        orders = len(g) * scale / (count * nights)
        cities[city] = {'stores': count, 'orders': orders, 'profit': daily.mean(),
                        'lo': np.percentile(boot, 2.5), 'hi': np.percentile(boot, 97.5),
                        'break_even': store_cost / g.vm.mean(),
                        'retention_2_stores': 100 * 2 * store_cost / (g.vm.mean() * orders * count),
                        'total': daily.mean() * count * nights}
    by_store = n.groupby('store_id').vm.sum().reindex(enabled.store_id, fill_value=0) - store_cost * nights

    weekly = n.groupby((n.date - dates[0]).dt.days // 7).size()

    daily = n.groupby('date').size().reindex(dates, fill_value=0)

    def weekday_mean(history, days):
        recent = history.tail(28)
        return recent.groupby(recent.index.dayofweek).mean().loc[days.dayofweek].to_numpy()

    errors = {'weekday_average': [], 'last_week': []}
    for start in range(nights - 28, nights, 7):   # four one-week holdouts
        train, test = daily.iloc[:start], daily.iloc[start:start + 7]
        for name, pred in [('weekday_average', weekday_mean(train, test.index)),
                           ('last_week', train.tail(7).to_numpy())]:
            errors[name].extend(np.abs(test.to_numpy() - pred) / test.to_numpy())
    future = pd.date_range(dates[-1] + pd.Timedelta(days=1), periods=28)
    by_city = n.groupby(['date', 'city']).size().unstack(fill_value=0).reindex(dates, fill_value=0)
    forecast = {c: float(weekday_mean(by_city[c], future).sum() / 4) for c in by_city}
    return {'nights': nights, 'store_nights': int(len(enabled) * nights),
            'empty_store_nights': int(len(enabled) * nights - n.groupby(['store_id', 'date']).ngroups),
            'orders_per_store_night': len(n) / (len(enabled) * nights),
            'vm_per_order': n.vm.mean(), 'break_even': store_cost / n.vm.mean(), 'total_loss': n.vm.sum() - store_cost * len(enabled) * nights,
            'cities': cities, 'stores_profitable': int((by_store > 0).sum()), 'stores': len(enabled),
            'first_week_orders': int(weekly.iloc[0]), 'last_week_orders': int(weekly.iloc[-1]),
            'forecast_week': forecast, 'forecast_from': str(future[0].date()), 'forecast_to': str(future[-1].date()),
            'mape': {k: 100 * float(np.mean(v)) for k, v in errors.items()}}


if __name__ == '__main__':
    print(json.dumps(run(), indent=1, default=float))
