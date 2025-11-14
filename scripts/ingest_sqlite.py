#!/usr/bin/env python3
"""Ingest generated CSVs into a SQLite database with enforced relationships."""
from __future__ import annotations
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
DB_PATH = DATA_DIR / 'ecommerce.db'

TABLE_SCHEMAS = {
    'users': '''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            signup_date TEXT NOT NULL
        );''',
    'products': '''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        );''',
    'orders': '''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            total_items INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );''',
    'order_items': '''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );''',
    'payments': '''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        );'''
}

CSV_CONFIG = {
    'users': {
        'file': DATA_DIR / 'users.csv',
        'columns': ['id','first_name','last_name','email','signup_date'],
        'casts': {'id': int}
    },
    'products': {
        'file': DATA_DIR / 'products.csv',
        'columns': ['id','name','category','price'],
        'casts': {'id': int, 'price': float}
    },
    'orders': {
        'file': DATA_DIR / 'orders.csv',
        'columns': ['id','user_id','order_date','status','total_amount','total_items'],
        'casts': {'id': int, 'user_id': int, 'total_amount': float, 'total_items': int}
    },
    'order_items': {
        'file': DATA_DIR / 'order_items.csv',
        'columns': ['id','order_id','product_id','quantity','unit_price','line_total'],
        'casts': {'id': int, 'order_id': int, 'product_id': int, 'quantity': int, 'unit_price': float, 'line_total': float}
    },
    'payments': {
        'file': DATA_DIR / 'payments.csv',
        'columns': ['id','order_id','amount','payment_method','payment_date','status'],
        'casts': {'id': int, 'order_id': int, 'amount': float}
    }
}

INSERT_ORDER = ['users','products','orders','order_items','payments']

def load_rows(table: str):
    config = CSV_CONFIG[table]
    path = config['file']
    if not path.exists():
        raise FileNotFoundError(f"Missing CSV for {table}: {path}")
    with path.open('r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = [dict(row) for row in reader]
    casts = config['casts']
    for row in rows:
        for key, caster in casts.items():
            value = row.get(key)
            if value in (None, ''):
                continue
            row[key] = caster(value)
    return rows

def prepare_database(conn: sqlite3.Connection):
    conn.execute('PRAGMA foreign_keys = OFF;')
    for table in reversed(INSERT_ORDER):
        conn.execute(f'DROP TABLE IF EXISTS {table};')
    for ddl in TABLE_SCHEMAS.values():
        conn.execute(ddl)
    conn.commit()

def insert_rows(conn: sqlite3.Connection, table: str, rows):
    if not rows:
        return 0
    columns = CSV_CONFIG[table]['columns']
    placeholders = ','.join('?' for _ in columns)
    ordered_rows = [tuple(row[col] for col in columns) for row in rows]
    conn.executemany(
        f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})",
        ordered_rows,
    )
    return len(rows)

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        prepare_database(conn)
        totals = {}
        for table in INSERT_ORDER:
            rows = load_rows(table)
            count = insert_rows(conn, table, rows)
            totals[table] = count
        conn.commit()
        conn.execute('PRAGMA foreign_keys = ON;')
    finally:
        conn.close()

    for table in INSERT_ORDER:
        print(f"Inserted {totals[table]} rows into {table}.")
    print(f"SQLite database ready at {DB_PATH}.")

if __name__ == '__main__':
    main()
