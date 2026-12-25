import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import supplementary  # noqa: E402

URL = 'https://zippto-night-owl-ar2pswjpjvqfappzbsmcg3q.streamlit.app/'
DOCS = ['README.md', 'FINAL_REPORT.md', 'CFO_MEMO.md', 'REPORT.md']
SUPP = json.loads((ROOT / 'results/supplementary.json').read_text(encoding='utf-8'))


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


@pytest.mark.parametrize('name', DOCS)
def test_formatting_and_headlines(name):
    text = read(name)
    for bad in ('₹-', '-₹', 'p=<', 'p = <', '−0.0'+'%', '| −0.0 |', '(MEMO.md)'):
        assert bad not in text, bad
    for figure in ('−₹21.52', '₹97.17'):
        assert figure in text, figure


def test_headline_lift_has_two_decimals():
    for name in DOCS:
        assert '14.85%' in read(name), name
        assert '14.9%' not in read(name), name


def test_one_memo_and_dashboard_link():
    assert not (ROOT / 'MEMO.md').exists()
    assert URL in read('README.md') and URL in read('FINAL_REPORT.md')


def test_margin_bridge():
    day, night = SUPP['day'], SUPP['night']
    for s in (day, night):
        assert s['net_rev'] - s['rider'] - s['packaging'] - s['store_cost'] == pytest.approx(s['margin'])
    assert (round(day['margin'], 2), round(night['margin'], 2)) == (97.17, -21.52)
    assert night['store_cost'] == pytest.approx(16 * 56 * 2300 / night['orders'])
    text = read('FINAL_REPORT.md')
    for value in (day['net_rev'] - night['net_rev'], night['rider'] - day['rider'], night['store_cost'],
                  night['delivered_minutes'], day['delivered_minutes']):
        assert f'{value:.2f}' in text


def test_supplementary_reproduces_from_raw():
    raw = Path(os.environ.get('ZIPPTO_ORDERS', ROOT / 'data/raw/orders.csv'))
    if not raw.is_file():
        pytest.skip('raw orders.csv not available; set ZIPPTO_ORDERS')
    fresh = supplementary.run(raw)
    for segment in SUPP:
        assert fresh[segment] == pytest.approx(SUPP[segment])
