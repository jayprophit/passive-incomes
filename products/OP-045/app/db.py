"""SQLite data layer for OP-045 Contractor management application (prototype)."""
from __future__ import annotations

import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path

TABLES = {
    "workers": ["name", "role", "team", "phone", "active"],
    "training": ["worker_id", "course", "completed", "expires", "notes"],
    "assets": ["name", "category", "serial", "purchase_date", "purchase_cost", "status", "location", "next_service", "notes"],
    "mileage": ["date", "driver", "journey", "purpose", "miles", "rate", "cost", "notes"],
    "site_diary": ["date", "site", "supervisor", "weather", "workers", "summary", "issues", "signed_off"],
}
REQUIRED = {
    "workers": ["name"],
    "training": ["worker_id", "course"],
    "assets": ["name"],
    "mileage": ["date", "miles"],
    "site_diary": ["date", "site"],
}
NUMERIC = {"training": {"worker_id"}, "assets": {"purchase_cost"}, "mileage": {"miles", "rate", "cost"}, "site_diary": {"workers", "signed_off"}, "workers": {"active"}}

SCHEMA = """
CREATE TABLE IF NOT EXISTS workers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL, role TEXT DEFAULT '', team TEXT DEFAULT '', phone TEXT DEFAULT '', active INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS training (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  worker_id INTEGER, course TEXT NOT NULL, completed TEXT DEFAULT '', expires TEXT DEFAULT '', notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS assets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL, category TEXT DEFAULT '', serial TEXT DEFAULT '', purchase_date TEXT DEFAULT '',
  purchase_cost REAL DEFAULT 0, status TEXT DEFAULT 'In use', location TEXT DEFAULT '', next_service TEXT DEFAULT '', notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS mileage (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT NOT NULL, driver TEXT DEFAULT '', journey TEXT DEFAULT '', purpose TEXT DEFAULT '',
  miles REAL DEFAULT 0, rate REAL DEFAULT 0.45, cost REAL DEFAULT 0, notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS site_diary (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT NOT NULL, site TEXT NOT NULL, supervisor TEXT DEFAULT '', weather TEXT DEFAULT '', workers INTEGER DEFAULT 0,
  summary TEXT DEFAULT '', issues TEXT DEFAULT '', signed_off INTEGER DEFAULT 0
);
"""


def _today() -> date:
    return date.today()


class ContractorDB:
    def __init__(self, path: str | os.PathLike | None = None):
        default = Path(__file__).resolve().parent / "data" / "contractor.db"
        self.path = Path(path) if path else Path(os.environ.get("APP_DB", default))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self):
        con = sqlite3.connect(str(self.path), timeout=10)
        con.row_factory = sqlite3.Row
        return con

    def _init(self):
        with self._connect() as con:
            con.executescript(SCHEMA)

    def list_records(self, table: str):
        self._check_table(table)
        with self._connect() as con:
            rows = con.execute(f"SELECT * FROM {table} ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

    def get_record(self, table: str, record_id: int):
        self._check_table(table)
        with self._connect() as con:
            row = con.execute(f"SELECT * FROM {table} WHERE id=?", (record_id,)).fetchone()
        return dict(row) if row else None

    def _clean(self, table, data):
        self._check_table(table)
        cols = TABLES[table]
        out = {}
        for col in cols:
            if col in data and data[col] not in (None, ""):
                val = data[col]
                if col in NUMERIC[table]:
                    try:
                        val = float(val) if col in {"miles", "rate", "cost", "purchase_cost"} else int(float(val))
                    except (TypeError, ValueError):
                        raise ValueError(f"{col} must be numeric")
                elif col in {"active", "signed_off"}:
                    val = 1 if str(val).lower() in {"1", "true", "yes", "on"} else 0
                out[col] = val
        for req in REQUIRED[table]:
            if req not in out or out[req] in (None, ""):
                raise ValueError(f"{req} is required")
        if table == "mileage" and "cost" not in out:
            out["cost"] = round(float(out.get("miles", 0)) * float(out.get("rate", 0.45)), 2)
        return out

    def create_record(self, table: str, data: dict):
        clean = self._clean(table, data)
        placeholders = ",".join("?" for _ in clean)
        cols = ",".join(clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", list(clean.values()))
            new_id = cur.lastrowid
            con.commit()
        return self.get_record(table, new_id)

    def update_record(self, table: str, record_id: int, data: dict):
        self._check_table(table)
        cols = TABLES[table]
        fields = {k: v for k, v in data.items() if k in cols}
        if not fields:
            raise ValueError("no valid fields to update")
        # Do not require all required fields on partial update; validate only supplied ones
        for req in REQUIRED[table]:
            if req in fields and fields[req] in (None, ""):
                raise ValueError(f"{req} is required")
        assignments = ",".join(f"{k}=?" for k in fields)
        with self._connect() as con:
            cur = con.execute(f"UPDATE {table} SET {assignments} WHERE id=?", list(fields.values()) + [record_id])
            con.commit()
            if cur.rowcount == 0:
                return None
        return self.get_record(table, record_id)

    def delete_record(self, table: str, record_id: int) -> bool:
        self._check_table(table)
        with self._connect() as con:
            cur = con.execute(f"DELETE FROM {table} WHERE id=?", (record_id,))
            con.commit()
        return cur.rowcount > 0

    @staticmethod
    def _check_table(table: str):
        if table not in TABLES:
            raise ValueError("unknown table")

    def summary(self) -> dict:
        today = _today().isoformat()
        soon = (_today() + timedelta(days=30)).isoformat()
        with self._connect() as con:
            def scalar(sql, params=()):
                row = con.execute(sql, params).fetchone()
                return row[0] if row and row[0] is not None else 0
            return {
                "workers": scalar("SELECT COUNT(*) FROM workers"),
                "workers_active": scalar("SELECT COUNT(*) FROM workers WHERE active=1"),
                "training_records": scalar("SELECT COUNT(*) FROM training"),
                "training_expiring_soon": scalar("SELECT COUNT(*) FROM training WHERE expires IS NOT NULL AND expires != '' AND expires >= ? AND expires <= ?", (today, soon)),
                "training_expired": scalar("SELECT COUNT(*) FROM training WHERE expires IS NOT NULL AND expires != '' AND expires < ?", (today,)),
                "assets": scalar("SELECT COUNT(*) FROM assets"),
                "assets_due_service": scalar("SELECT COUNT(*) FROM assets WHERE next_service IS NOT NULL AND next_service != '' AND next_service <= ?", (soon,)),
                "mileage_entries": scalar("SELECT COUNT(*) FROM mileage"),
                "mileage_total_miles": round(scalar("SELECT COALESCE(SUM(miles),0) FROM mileage"), 1),
                "mileage_total_cost": round(scalar("SELECT COALESCE(SUM(cost),0) FROM mileage"), 2),
                "site_diary_entries": scalar("SELECT COUNT(*) FROM site_diary"),
                "site_diary_unsigned": scalar("SELECT COUNT(*) FROM site_diary WHERE signed_off=0"),
            }

    def export_all(self) -> dict:
        return {t: self.list_records(t) for t in TABLES}


if __name__ == "__main__":
    # tiny demo without a server
    import json, tempfile
    with tempfile.TemporaryDirectory() as d:
        db = ContractorDB(Path(d) / "demo.db")
        db.create_record("workers", {"name": "Demo worker", "role": "Site supervisor"})
        print(json.dumps(db.summary(), indent=2))
