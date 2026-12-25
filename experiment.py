"""Experiment readout: randomisation, effects, novelty, retention. All per-user statistics."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent
LAUNCH = pd.Timestamp('2026-09-28')
HOLM_FAMILY = ['converted', 'night_orders', 'day_orders', 'night_margin', 'all_margin']


def compare(t, c):
    d = t.mean() - c.mean()
    se = np.sqrt(t.var() / len(t) + c.var() / len(c))
    ratio = t.mean() / c.mean()
    rse = ratio * np.sqrt(t.var() / len(t) / t.mean() ** 2 + c.var() / len(c) / c.mean() ** 2)
    return {'free': t.mean(), 'control': c.mean(), 'diff': d, 'lo': d - 1.96 * se, 'hi': d + 1.96 * se,
            'lift': 100 * (ratio - 1), 'lift_lo': 100 * (ratio - 1 - 1.96 * rse),
            'lift_hi': 100 * (ratio - 1 + 1.96 * rse), 'p': stats.ttest_ind(t, c, equal_var=False).pvalue}


def run():
    o = pd.read_parquet(ROOT / 'data/orders_clean.parquet')
    o['margin'] = o.net_rev - o.rider - o.packaging   # before the shared store cost
    u = pd.read_csv(ROOT / 'data/experiment_assignment.csv').merge(
        pd.read_csv(ROOT / 'data/customers.csv'), on='customer_id', validate='1:1').set_index('customer_id')

    def per_user(mask, col=None):
        g = o[mask].groupby('customer_id')
        return (g.size() if col is None else g[col].sum()).reindex(u.index, fill_value=0)

    post, night, day = o.post, o.post & o.night, o.post & ~o.night
    u['pre_orders'], u['pre_gmv'] = per_user(~o.post), per_user(~o.post, 'gmv')
    u['night_orders'], u['day_orders'] = per_user(night), per_user(day)
    u['night_gmv'], u['night_margin'] = per_user(night, 'gmv'), per_user(night, 'margin')
    u['all_margin'] = per_user(post, 'margin')
    u['converted'] = (u.night_orders > 0).astype(float)
    u['tenure'] = (LAUNCH - pd.to_datetime(u.signup_date)).dt.days
    free = u.experiment_group == 'free_delivery'
    t, c = u[free], u[~free]
    out = {'n_free': len(t), 'n_control': len(c),
           'srm_p': stats.chisquare([len(t), len(c)]).pvalue,
           'city_p': stats.chi2_contingency(pd.crosstab(u.city, u.experiment_group)).pvalue}
    out['balance'] = {m: compare(t[m], c[m]) | {'smd': (t[m].mean() - c[m].mean()) / np.sqrt((t[m].var() + c[m].var()) / 2)}
                      for m in ['pre_orders', 'pre_gmv', 'tenure']}
    out['effects'] = {m: compare(t[m], c[m]) for m in HOLM_FAMILY}

    # Holm step-down over the five per-user outcomes (family chosen after seeing results).
    running = 0.0
    for i, m in enumerate(sorted(HOLM_FAMILY, key=lambda k: out['effects'][k]['p'])):
        running = max(running, min(1.0, (len(HOLM_FAMILY) - i) * out['effects'][m]['p']))
        out['effects'][m]['p_holm'] = running

    # Covariate adjustment (tenure, pre-launch orders) with robust (HC0) standard errors.
    X = np.c_[np.ones(len(u)), free, u.tenure - u.tenure.mean(), u.pre_orders - u.pre_orders.mean()].astype(float)
    inv = np.linalg.inv(X.T @ X)
    for m in HOLM_FAMILY:
        y = u[m].to_numpy(float)
        beta = inv @ X.T @ y
        r = y - X @ beta
        se = np.sqrt((inv @ (X.T * r ** 2) @ X @ inv)[1, 1])
        out['effects'][m] |= {'adj': beta[1], 'adj_lo': beta[1] - 1.96 * se, 'adj_hi': beta[1] + 1.96 * se}

    # Per night order (delta method, clustered by user). Descriptive: conditional on ordering.
    out['per_order'] = {}
    for m in ['night_gmv', 'night_margin']:
        parts = []
        for g in (t, c):
            ratio = g[m].sum() / g.night_orders.sum()
            parts.append((ratio, (g[m] - ratio * g.night_orders).var() / len(g) / g.night_orders.mean() ** 2))
        d, se = parts[0][0] - parts[1][0], np.sqrt(parts[0][1] + parts[1][1])
        out['per_order'][m] = {'free': parts[0][0], 'control': parts[1][0], 'diff': d, 'lo': d - 1.96 * se,
                               'hi': d + 1.96 * se, 'p': 2 * stats.norm.sf(abs(d / se))}

    # Novelty.
    n = o[night].assign(w=lambda x: (x.ist - LAUNCH).dt.days // 7)
    weeks = n.groupby(['customer_id', 'w']).size().unstack(fill_value=0).reindex(u.index, fill_value=0)

    def lift(cols):
        y = weeks[cols].sum(axis=1)
        r = compare(y[free], y[~free])
        return {k: r[k] for k in ('lift', 'lift_lo', 'lift_hi')}

    cols = list(weeks.columns)
    out['weekly'] = [lift([w]) | {'week': int(w) + 1} for w in cols]
    out['pooled'] = {f'{a}-{b}': lift(cols[a - 1:b]) for a, b in [(1, 2), (3, 8), (5, 8), (7, 8)]}
    x = np.arange(len(cols)) - (len(cols) - 1) / 2
    slope = pd.Series(weeks.to_numpy() @ x / (x @ x), index=u.index)
    out['trend_p'] = stats.ttest_ind(slope[free], slope[~free], equal_var=False).pvalue
    late_fit = stats.linregress(range(len(cols) - 2), [w['lift'] for w in out['weekly'][2:]])
    out['late_slope'], out['late_slope_p'] = late_fit.slope, late_fit.pvalue

    # Habit: of users with a night order in weeks 1-2, share with one in weeks 7-8. Descriptive.
    early, late = weeks[cols[:2]].sum(axis=1) > 0, weeks[cols[-2:]].sum(axis=1) > 0
    out['retention'] = {k: 100 * late[early & m].mean() for k, m in [('free', free), ('control', ~free)]}
    out['repeat'] = {k: 100 * (u[(u.night_orders > 0) & m].night_orders >= 2).mean()
                     for k, m in [('free', free), ('control', ~free)]}
    day_n = o[day].groupby('customer_id').size()
    out['day_repeat'] = 100 * (day_n >= 2).mean()
    night_user = u.night_orders > 0
    out['day_ordering'] = {k: {'users': int(m.sum()), 'before': u[m].pre_orders.mean(), 'after': u[m].day_orders.mean()}
                           for k, m in [('night users', night_user), ('other users', ~night_user)]}
    return out


if __name__ == '__main__':
    print(json.dumps(run(), indent=1, default=float))
