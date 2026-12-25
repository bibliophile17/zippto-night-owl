"""Clean the raw orders, answer the 12 questions, write data/orders_clean.parquet and results/pipeline.json.

Usage: python build.py path/to/orders.csv
"""
import json
import os
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
LAUNCH = '2026-09-28'   # definition from questions.md

QUALITY = {
    'raw_rows': "SELECT count(*) FROM typed",
    'duplicate_rows': "SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup)",
    'exact_duplicate_rows': "SELECT count(*)-(SELECT count(*) FROM (SELECT DISTINCT * FROM typed)) FROM typed",
    'conflicting_duplicate_ids': """SELECT count(*) FROM (SELECT order_id FROM (SELECT DISTINCT * EXCLUDE
        (city, created_at, source_system) FROM typed) GROUP BY 1 HAVING count(*)>1)""",
    'utc_rows': "SELECT count(*) FROM typed WHERE created_at LIKE '%Z'",
    'noncanonical_city_rows': "SELECT count(*) FROM typed WHERE city<>city_clean",
    'unknown_city_rows': "SELECT count(*) FROM typed WHERE city_clean IS NULL",
    'city_store_mismatches': "SELECT count(*) FROM typed t JOIN 'data/stores.csv' s USING(store_id) WHERE t.city_clean<>s.city",
    'refund_rows_raw': "SELECT count(*) FROM typed WHERE status='REFUNDED'",
    'refund_rows_unique': "SELECT count(*) FROM dedup WHERE status='REFUNDED'",
    'unmatched_refunds': "SELECT count(*) FROM refunds WHERE order_id NOT IN (SELECT order_id FROM orders)",
    'test_rows_raw': "SELECT count(*) FROM typed WHERE is_test",
    'cancelled_rows_raw': "SELECT count(*) FROM typed WHERE status='CANCELLED'",
    'rows_after_dedup': "SELECT count(*) FROM dedup",
    'clean_orders': "SELECT count(*) FROM orders",
}


def blocks(path):
    """{name: sql} for a file whose queries are introduced by comment lines."""
    db = duckdb.connect()
    text = (ROOT / path).read_text(encoding='utf-8')
    out = {}
    for statement in db.extract_statements(text):
        sql = statement.query.strip()
        first = sql.splitlines()[0]
        out[first.removeprefix('--').replace('name:', '').split('(')[0].strip()] = sql
    return out


def main(raw):
    raw = Path(raw).resolve()
    if not raw.is_file():
        sys.exit(f'Raw orders file not found: {raw}')
    os.chdir(ROOT)   # SQL uses paths relative to the project root
    costs = json.loads((ROOT / 'data/cost_sheet.json').read_text(encoding='utf-8'))
    db = duckdb.connect()
    variables = {
        'raw': "'" + raw.as_posix().replace("'", "''") + "'",
        'launch': f"DATE '{LAUNCH}'",
        'gross_margin': f"{float(costs['gross_margin_on_goods'])}::DOUBLE",
        'packaging': f"{float(costs['packaging_cost_per_order'])}::DOUBLE",
        'store_cost': f"{float(costs['night_store_cost_per_store_per_night_inr'])}::DOUBLE",
    }
    for name, value in variables.items():
        db.execute(f'SET VARIABLE {name} = {value}')
    db.execute((ROOT / 'sql/01_clean.sql').read_text(encoding='utf-8'))

    def rows(sql):
        return json.loads(db.sql(sql).df().to_json(orient='records'))

    quality = {k: db.sql(q).fetchall()[0][0] for k, q in QUALITY.items()}
    for check in ('conflicting_duplicate_ids', 'unknown_city_rows', 'city_store_mismatches', 'unmatched_refunds'):
        if quality[check]:
            sys.exit(f'Data check failed: {check} = {quality[check]}')
    questions = blocks('sql/02_questions.sql')
    result = {
        'quality': quality,
        'questions': {k.split()[0]: {'sql': q, 'rows': rows(q)} for k, q in questions.items()},
        'economics': {k: rows(q) for k, q in blocks('sql/03_unit_economics.sql').items()},
    }
    db.execute("COPY (SELECT * FROM econ ORDER BY order_id) TO 'data/orders_clean.parquet' "
               "(FORMAT parquet, COMPRESSION zstd)")
    Path('results').mkdir(exist_ok=True)
    Path('results/pipeline.json').write_text(json.dumps(result, indent=1), encoding='utf-8', newline='\n')
    for key, value in result['questions'].items():
        print(key, value['rows'])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
