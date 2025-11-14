# E-commerce Synthetic Data Project

This project generates a realistic-but-fake e-commerce dataset, ingests it into SQLite, and exposes a helper SQL query plus a Python runner for quick analysis.

## What it does
- `scripts/generate_data.py` builds five CSV files with internally consistent foreign keys.
- `scripts/ingest_sqlite.py` creates/refreshes `data/ecommerce.db`, recreates tables, loads the CSVs in parent→child order, and reports inserted rows.
- `scripts/run_sql.py` executes `sql/order_revenue_by_customer.sql` against the SQLite database and prints the aggregated results in a readable table.

## Generating CSV data
```
python scripts/generate_data.py
```
This creates 20–40 orders across 25 users, referencing 25 products, and writes:
`data/users.csv`, `data/products.csv`, `data/orders.csv`, `data/order_items.csv`, `data/payments.csv`.

## Loading into SQLite
```
python scripts/ingest_sqlite.py
```
The script disables foreign-key checks while dropping/recreating tables, inserts data in a safe order, then re-enables checks and logs row counts. The resulting database lives at `data/ecommerce.db`.

## Running the revenue query
```
python scripts/run_sql.py
```
This loads `sql/order_revenue_by_customer.sql`, executes it against `data/ecommerce.db`, and prints each customer's order count, total items, and total spend.

## Folder structure
```
project-root/
├── data/
│   ├── ecommerce.db
│   ├── order_items.csv
│   ├── orders.csv
│   ├── payments.csv
│   ├── products.csv
│   └── users.csv
├── scripts/
│   ├── generate_data.py
│   ├── ingest_sqlite.py
│   └── run_sql.py
├── sql/
│   └── order_revenue_by_customer.sql
└── README.md
```
