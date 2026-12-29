"""SQLite data layer for OP-043 Online invoice management (prototype)."""
from __future__ import annotations

import os
import sqlite3
from datetime import date
from pathlib import Path

TABLES = {
    "clients": ["name", "email", "phone", "address", "tax_ref", "notes"],
    "invoices": ["invoice_no", "client_id", "issue_date", "due_date", "description", "amount", "notes"],
    "payments": ["invoice_id", "date", "amount", "method", "notes"],
}
REQUIRED = {
    "clients": ["name"],
    "invoices": ["invoice_no", "client_id", "issue_date", "amount"],
    "payments": ["invoice_id", "date", "amount"],
}
NUMERIC = {
    "clients": set(),
    "invoices": {"client_id", "amount"},
    "payments": {"invoice_id", "amount"},
}
MONEY = {"invoices": {"amount"}, "payments": {"amount"}}

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL, email TEXT DEFAULT '', phone TEXT DEFAULT '', address TEXT DEFAULT '', tax_ref TEXT DEFAULT '', notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS invoices (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_no TEXT NOT NULL, client_id INTEGER NOT NULL, issue_date TEXT NOT NULL, due_date TEXT DEFAULT '',
  description TEXT DEFAULT '', amount REAL NOT NULL, notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_id INTEGER NOT NULL, date TEXT NOT NULL, amount REAL NOT NULL, method TEXT DEFAULT '', notes TEXT DEFAULT ''
);
"""


class InvoiceDB:
    def __init__(self, path: str | os.PathLike | None = None):
        default = Path(__file__).resolve().parent / "data" / "invoices.db"
        self.path = Path(path) if path else Path(os.environ.get("APP_DB", default))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.executescript(SCHEMA)

    def _connect(self):
        con = sqlite3.connect(str(self.path), timeout=10)
        con.row_factory = sqlite3.Row
        return con

    @staticmethod
    def _check_table(table: str):
        if table not in TABLES:
            raise ValueError("unknown table")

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
        out = {}
        for col in TABLES[table]:
            if col in data and data[col] not in (None, ""):
                val = data[col]
                if col in NUMERIC[table]:
                    try:
                        val = float(val) if col in MONEY.get(table, set()) else int(float(val))
                    except (TypeError, ValueError):
                        raise ValueError(f"{col} must be numeric")
                out[col] = val
        for req in REQUIRED[table]:
            if req not in out or out[req] in (None, ""):
                raise ValueError(f"{req} is required")
        return out

    def create_record(self, table: str, data: dict):
        clean = self._clean(table, data)
        cols = ",".join(clean)
        placeholders = ",".join("?" for _ in clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", list(clean.values()))
            rid = cur.lastrowid
            con.commit()
        return self.get_record(table, rid)

    def update_record(self, table: str, record_id: int, data: dict):
        self._check_table(table)
        fields = {k: v for k, v in data.items() if k in TABLES[table]}
        if not fields:
            raise ValueError("no valid fields to update")
        for col in NUMERIC[table]:
            if col in fields and fields[col] not in (None, ""):
                try:
                    fields[col] = float(fields[col]) if col in MONEY.get(table, set()) else int(float(fields[col]))
                except (TypeError, ValueError):
                    raise ValueError(f"{col} must be numeric")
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

    def invoices_enriched(self):
        """Invoices with client name, amount paid and derived status."""
        today = date.today().isoformat()
        with self._connect() as con:
            rows = con.execute("""
                SELECT i.*, c.name AS client_name,
                  COALESCE((SELECT ROUND(SUM(p.amount),2) FROM payments p WHERE p.invoice_id=i.id),0) AS paid,
                  ROUND(i.amount - COALESCE((SELECT SUM(p.amount) FROM payments p WHERE p.invoice_id=i.id),0),2) AS outstanding
                FROM invoices i LEFT JOIN clients c ON c.id=i.client_id ORDER BY i.id DESC
            """).fetchall()
        out = []
        for row in rows:
            d = dict(row)
            if d["outstanding"] <= 0.005:
                status = "Paid"
            elif d["due_date"] and d["due_date"] < today:
                status = "Overdue"
            elif d["paid"] > 0:
                status = "Part-paid"
            else:
                status = "Outstanding"
            d["status"] = status
            out.append(d)
        return out

    def summary(self) -> dict:
        today = date.today().isoformat()
        inv = self.invoices_enriched()
        with self._connect() as con:
            clients = con.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
            payments = con.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
        total_invoiced = round(sum(i["amount"] for i in inv), 2)
        total_paid = round(sum(i["paid"] for i in inv), 2)
        total_outstanding = round(sum(max(0, i["outstanding"]) for i in inv), 2)
        return {
            "clients": clients,
            "invoices": len(inv),
            "payments": payments,
            "total_invoiced": total_invoiced,
            "total_paid": total_paid,
            "total_outstanding": total_outstanding,
            "invoices_overdue": sum(1 for i in inv if i["status"] == "Overdue"),
            "invoices_outstanding": sum(1 for i in inv if i["outstanding"] > 0.005),
        }

    def export_all(self) -> dict:
        return {t: self.list_records(t) for t in TABLES}
