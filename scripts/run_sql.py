#!/usr/bin/env python3
"""Execute a saved SQL query against the ecommerce SQLite database."""
from __future__ import annotations
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'data' / 'ecommerce.db'
SQL_PATH = ROOT / 'sql' / 'order_revenue_by_customer.sql'


def load_query() -> str:
    if not SQL_PATH.exists():
        raise FileNotFoundError(f"SQL file not found: {SQL_PATH}")
    return SQL_PATH.read_text(encoding='utf-8')


def fetch_results(query: str):
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(query).fetchall()
    finally:
        conn.close()


def format_table(rows):
    if not rows:
        return 'No results.'
    headers = rows[0].keys()
    str_rows = [[str(row[h]) for h in headers] for row in rows]
    widths = [max(len(h), *(len(r[i]) for r in str_rows)) for i, h in enumerate(headers)]

    def fmt(values):
        return ' | '.join(value.ljust(width) for value, width in zip(values, widths))

    lines = [fmt(headers), '-+-'.join('-' * w for w in widths)]
    for row in str_rows:
        lines.append(fmt(row))
    return '\n'.join(lines)


def main():
    query = load_query()
    rows = fetch_results(query)
    print(format_table(rows))


if __name__ == '__main__':
    main()
