# ecommerce-prediction

An Olist pilot for predicting 30-day repurchases using 90 days of order
history and testing a five-category popularity baseline.

## Reproduce the experiments

Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
Put the orders, customers, order items, and products CSVs alongside the
scripts in a fresh working folder. Run these commands from that folder.
Start with a fresh database because the imports append to existing tables.

    sqlite3 -bail olist.db < build_database.sql
    sqlite3 -bail olist.db < build_snapshots.sql
    python3 -m venv .venv
    .venv/bin/python -m pip install scikit-learn==1.10.0
    .venv/bin/python evaluate_model.py
    sqlite3 -bail olist.db < evaluate_recommendations.sql

The repurchase model trains on the June 1 snapshot and tests on July 1.
The recommendation baseline ranks categories using orders before July 1
and checks the list against purchases by July repeat buyers.

See [results.md](results.md) for the recorded outputs and limitations.
