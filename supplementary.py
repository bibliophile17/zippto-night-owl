"""Delivery times and the night/day contribution-margin bridge (since launch).

Usage: python supplementary.py data/raw/orders.csv   (run build.py first)
Writes results/supplementary.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def run(raw_path):
    clean = pd.read_parquet(ROOT / 'data/orders_clean.parquet')
    clean = clean[clean.post]
    raw = pd.read_csv(raw_path, usecols=['order_id', 'promised_minutes', 'delivered_minutes'])
    d = clean.merge(raw.drop_duplicates('order_id'), on='order_id', validate='1:1')
    assert len(d) == len(clean), 'raw file does not contain every cleaned order'
    d['margin'] = d.net_rev - d.rider - d.packaging - d.store_cost
    cols = ['net_rev', 'rider', 'packaging', 'store_cost', 'margin', 'promised_minutes', 'delivered_minutes']
    out = {}
    for name, g in [('night', d[d.night]), ('day', d[~d.night])]:
        out[name] = {'orders': len(g), **{c: float(g[c].mean()) for c in cols}}
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    result = run(sys.argv[1])
    (ROOT / 'results/supplementary.json').write_text(json.dumps(result, indent=1), encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=1))
