"""SQLite data layer for OP-828 Crypto and fiat portfolio ledger (prototype)."""
from __future__ import annotations
import os, sqlite3
from datetime import date
from pathlib import Path

TABLES = {'assets': ['symbol', 'name', 'asset_type', 'quantity', 'cost_basis_fiat', 'manual_price_fiat', 'currency', 'notes'], 'transactions': ['asset_id', 'date', 'tx_type', 'quantity', 'price_fiat', 'fee_fiat', 'source', 'notes']}
REQUIRED = {'assets': ['symbol'], 'transactions': ['asset_id', 'date']}
NUMERIC = {'assets': {'quantity', 'manual_price_fiat', 'cost_basis_fiat'}, 'transactions': {'quantity', 'price_fiat', 'fee_fiat', 'asset_id'}}
FLOATS = {'fee_fiat', 'quantity', 'price_fiat', 'manual_price_fiat', 'cost_basis_fiat'}
SCHEMA = "CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL, name TEXT DEFAULT '', asset_type TEXT DEFAULT 'Crypto', quantity REAL DEFAULT 0, cost_basis_fiat REAL DEFAULT 0, manual_price_fiat REAL DEFAULT 0, currency TEXT DEFAULT 'GBP', notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, asset_id INTEGER NOT NULL, date TEXT NOT NULL, tx_type TEXT DEFAULT 'Buy', quantity REAL DEFAULT 0, price_fiat REAL DEFAULT 0, fee_fiat REAL DEFAULT 0, source TEXT DEFAULT '', notes TEXT DEFAULT '');"

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / 'portfolio.db'
        self.path = Path(path) if path else Path(os.environ.get("APP_DB", default))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.executescript(SCHEMA)
    def _connect(self):
        con = sqlite3.connect(str(self.path), timeout=10)
        con.row_factory = sqlite3.Row
        return con
    @staticmethod
    def _check_table(table):
        if table not in TABLES: raise ValueError("unknown table")
    def list_records(self, table):
        self._check_table(table)
        with self._connect() as con:
            return [dict(r) for r in con.execute(f"SELECT * FROM {table} ORDER BY id DESC").fetchall()]
    def get_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            row = con.execute(f"SELECT * FROM {table} WHERE id=?", (record_id,)).fetchone()
        return dict(row) if row else None
    def _clean(self, table, data):
        self._check_table(table)
        out = {}
        for col in TABLES[table]:
            if col in data and data[col] not in (None, ""):
                val = data[col]
                if col in NUMERIC[table]:
                    try: val = float(val) if col in FLOATS else int(float(val))
                    except (TypeError, ValueError): raise ValueError(f"{col} must be numeric")
                out[col] = val
        for req in REQUIRED[table]:
            if req not in out or out[req] in (None, ""): raise ValueError(f"{req} is required")
        return out
    def create_record(self, table, data):
        clean = self._clean(table, data)
        cols = ",".join(clean); ph = ",".join("?" for _ in clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({ph})", list(clean.values()))
            rid = cur.lastrowid; con.commit()
        return self.get_record(table, rid)
    def update_record(self, table, record_id, data):
        self._check_table(table)
        fields = {k: v for k, v in data.items() if k in TABLES[table]}
        if not fields: raise ValueError("no valid fields to update")
        for col in NUMERIC[table]:
            if col in fields and fields[col] not in (None, ""):
                try: fields[col] = float(fields[col]) if col in FLOATS else int(float(fields[col]))
                except (TypeError, ValueError): raise ValueError(f"{col} must be numeric")
        for req in REQUIRED[table]:
            if req in fields and fields[req] in (None, ""): raise ValueError(f"{req} is required")
        assigns = ",".join(f"{k}=?" for k in fields)
        with self._connect() as con:
            cur = con.execute(f"UPDATE {table} SET {assigns} WHERE id=?", list(fields.values()) + [record_id])
            con.commit()
            if cur.rowcount == 0: return None
        return self.get_record(table, record_id)
    def delete_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            cur = con.execute(f"DELETE FROM {table} WHERE id=?", (record_id,)); con.commit()
        return cur.rowcount > 0
    def summary(self):
        today = date.today().isoformat()
        with self._connect() as con:
            def scalar(sql, params=()):
                row = con.execute(sql, params).fetchone()
                return row[0] if row and row[0] is not None else 0
            return {
                'assets': scalar('SELECT COUNT(*) FROM assets'),
                'transactions': scalar('SELECT COUNT(*) FROM transactions'),
                'total_cost_basis': round(scalar('SELECT COALESCE(SUM(cost_basis_fiat),0) FROM assets'), 2),
                'manual_market_value': round(scalar('SELECT COALESCE(SUM(quantity * manual_price_fiat),0) FROM assets'), 2),
                'crypto_assets': scalar("SELECT COUNT(*) FROM assets WHERE asset_type='Crypto'"),
                'fiat_assets': scalar("SELECT COUNT(*) FROM assets WHERE asset_type='Fiat'"),
                'total_fees': round(scalar('SELECT COALESCE(SUM(fee_fiat),0) FROM transactions'), 2),
                'income_events': scalar("SELECT COUNT(*) FROM transactions WHERE tx_type IN ('Staking','Mining','Income','Airdrop')"),
            }
    def export_all(self):
        return {t: self.list_records(t) for t in TABLES}
