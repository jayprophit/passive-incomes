#!/usr/bin/env python3
"""Validated restore of an app JSON export into SQLite (stdlib only).

Usage:
  python3 restore.py backup.json --yes [--db path/to/app.db]

This REPLACES all rows in each table present in the export. Make a backup first.
Unknown tables/columns, malformed rows or non-JSON input are rejected before
replacement in a transaction.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))
import db as dbmod  # noqa: E402


def _db_path() -> Path:
    env = os.environ.get("APP_DB")
    if env:
        return Path(env)
    for value in vars(dbmod).values():
        if isinstance(value, type) and hasattr(value, "export_all") and hasattr(value, "create_record"):
            return Path(value().path)
    raise RuntimeError("Could not determine database path")


def restore_export(data, db_path, tables, *, allow_unknown=False):
    """Validate and replace table contents from an export dict. Returns row counts."""
    if not isinstance(data, dict):
        raise ValueError("export must be a JSON object of tables")
    if not allow_unknown:
        unknown = set(data) - set(tables)
        if unknown:
            raise ValueError("unknown table(s): " + ", ".join(sorted(unknown)))
    con = sqlite3.connect(str(db_path))
    try:
        with con:
            for table, rows in data.items():
                if table not in tables:
                    raise ValueError("unknown table: " + str(table))
                if not isinstance(rows, list):
                    raise ValueError(f"table {table} must be a list")
                allowed = ["id"] + list(tables[table])
                con.execute(f"DELETE FROM {table}")
                for row in rows:
                    if not isinstance(row, dict):
                        raise ValueError(f"row in {table} must be an object")
                    bad = set(row) - set(allowed)
                    if bad:
                        raise ValueError(f"unknown column(s) in {table}: {sorted(bad)}")
                    keys = [k for k in allowed if k in row]
                    if not keys:
                        continue
                    placeholders = ",".join("?" for _ in keys)
                    con.execute(f"INSERT INTO {table} ({','.join(keys)}) VALUES ({placeholders})", [row[k] for k in keys])
        return {table: len(rows) for table, rows in data.items()}
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Restore a Passive Incomes app JSON export (REPLACES current data)")
    ap.add_argument("backup", help="JSON file produced by /api/export")
    ap.add_argument("--db", default=None, help="SQLite database path (default: app database / APP_DB)")
    ap.add_argument("--yes", action="store_true", help="confirm replacing current table contents")
    args = ap.parse_args(argv)
    if not args.yes:
        print("Refusing to replace data without --yes. Make a backup first.", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args.backup).read_text(encoding="utf-8"))
    except Exception as exc:
        print("Invalid backup JSON:", exc, file=sys.stderr)
        return 1
    db_path = Path(args.db) if args.db else _db_path()
    # Ensure schema exists before replacement.
    db_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if args.db:
            con = sqlite3.connect(str(db_path)); con.executescript(dbmod.SCHEMA); con.close()
        else:
            # trigger db initialisation through class constructor if available
            for value in vars(dbmod).values():
                if isinstance(value, type) and hasattr(value, "export_all") and hasattr(value, "create_record"):
                    value(db_path); break
        counts = restore_export(data, db_path, dbmod.TABLES)
    except Exception as exc:
        print("Restore failed:", exc, file=sys.stderr)
        return 1
    print("Restored:", ", ".join(f"{k}={v}" for k, v in counts.items()), "->", db_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
