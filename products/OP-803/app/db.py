"""SQLite data layer for OP-803 Appointment and booking manager (prototype)."""
from __future__ import annotations
import os, sqlite3
from datetime import date
from pathlib import Path

TABLES = {'services': ['name', 'duration_min', 'price', 'notes'], 'clients': ['name', 'email', 'phone', 'notes'], 'bookings': ['client_id', 'service_id', 'date', 'time', 'status', 'notes']}
REQUIRED = {'services': ['name'], 'clients': ['name'], 'bookings': ['client_id', 'service_id', 'date']}
NUMERIC = {'services': {'duration_min', 'price'}, 'clients': set(), 'bookings': {'service_id', 'client_id'}}
SCHEMA = "CREATE TABLE IF NOT EXISTS services (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, duration_min INTEGER DEFAULT 30, price REAL DEFAULT 0, notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS clients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT DEFAULT '', phone TEXT DEFAULT '', notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, service_id INTEGER NOT NULL, date TEXT NOT NULL, time TEXT DEFAULT '', status TEXT DEFAULT 'Booked', notes TEXT DEFAULT '');"

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / 'bookings.db'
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
                    try: val = float(val) if col in {"price", "amount"} else int(float(val))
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
                try: fields[col] = float(fields[col]) if col in {"price", "amount"} else int(float(fields[col]))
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
                'clients': scalar('SELECT COUNT(*) FROM clients'),
                'services': scalar('SELECT COUNT(*) FROM services'),
                'bookings': scalar('SELECT COUNT(*) FROM bookings'),
                'bookings_upcoming': scalar("SELECT COUNT(*) FROM bookings WHERE date >= ? AND status='Booked'", (today,)),
                'bookings_cancelled': scalar("SELECT COUNT(*) FROM bookings WHERE status='Cancelled'"),
                'booked_value': round(scalar("SELECT COALESCE(SUM(s.price),0) FROM bookings b LEFT JOIN services s ON s.id=b.service_id WHERE b.status='Booked'"), 2),
            }
    def export_all(self):
        return {t: self.list_records(t) for t in TABLES}
