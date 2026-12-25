import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import report  # noqa: E402

ANSWERS = [
    '316,981',
    'Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52',
    '16.89%', 'Night ₹475.08; day ₹575.30', 'Night 80.31%; day 66.58%', 'Night −₹21.52; day ₹97.17',
    'Hyderabad (−₹52.14)', '85.72%', 'Night 2.719%; day 1.810%', '3,702', '102,224',
    'Free 0.7467; control 0.6501; lift 14.85%']


def load(path):
    return json.loads((path / 'results/pipeline.json').read_text(encoding='utf-8'))


def test_twelve_answers():
    assert report.answers(load(ROOT)['questions']) == ANSWERS


def test_margins_recomputed_in_pandas():
    o = pd.read_parquet(ROOT / 'data/orders_clean.parquet')
    costs = json.loads((ROOT / 'data/cost_sheet.json').read_text(encoding='utf-8'))
    rider = pd.read_csv(ROOT / 'data/cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
    o = o[o.post]
    vm = (costs['gross_margin_on_goods'] * (o.gmv - o.discount) + o.delivery_fee
          - o.hr.map(rider) - costs['packaging_cost_per_order'])
    store_total = 16 * 56 * costs['night_store_cost_per_store_per_night_inr']
    assert round((vm[o.night].sum() - store_total) / o.night.sum(), 2) == -21.52
    assert round(vm[~o.night].mean(), 2) == 97.17
    assert o.store_cost.sum() == pytest.approx(store_total)


def test_experiment_and_scenario():
    e, x = report.experiment.run(), report.extras.run()
    ef = e['effects']
    assert round(ef['night_orders']['lift'], 2) == 14.85
    assert round(ef['all_margin']['p'], 3) == 0.020
    assert round(ef['all_margin']['p_holm'], 3) == 0.061
    assert e['weekly'][-1]['lift_lo'] < 0 < e['weekly'][-1]['lift_hi']
    assert e['pooled']['3-8']['lift_lo'] > 0
    assert round(x['cities']['Mumbai']['profit']) == -41
    assert x['cities']['Mumbai']['lo'] < 0 < x['cities']['Mumbai']['hi']


def test_report_and_memo_match_the_code(tmp_path):
    report.build(tmp_path)
    for name in ('REPORT.md', 'CFO_MEMO.md'):
        assert (tmp_path / name).read_text(encoding='utf-8') == (ROOT / name).read_text(encoding='utf-8'), \
            f'{name} is stale: run report.py'


def test_rebuild_from_raw(tmp_path):
    raw = Path(os.environ.get('ZIPPTO_ORDERS', ROOT / 'data/raw/orders.csv'))
    if not raw.is_file():
        pytest.skip('raw orders.csv not available; set ZIPPTO_ORDERS')
    copy = tmp_path / "it's a copy"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.venv', 'raw', '__pycache__', '.pytest_cache'))
    subprocess.run([sys.executable, str(copy / 'build.py'), str(raw.resolve())], check=True,
                   cwd=tmp_path, capture_output=True)
    assert load(copy)['quality'] == load(ROOT)['quality']
    assert report.answers(load(copy)['questions']) == ANSWERS
    a, b = (pd.read_parquet(p / 'data/orders_clean.parquet') for p in (ROOT, copy))
    pd.testing.assert_frame_equal(a, b)
