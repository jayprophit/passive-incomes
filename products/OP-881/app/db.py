"""SQLite data layer for OP-881 Impact Funding and Governance Platform (prototype; records only)."""
from __future__ import annotations
import os, sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.1"

TABLES = {'pots': ['title', 'pot_type', 'status', 'target_amount', 'currency', 'deadline', 'owner', 'risk_level', 'description'], 'pledges': ['pot_id', 'source_type', 'amount', 'currency', 'reference', 'status', 'date', 'notes'], 'contributions': ['pot_id', 'contributor', 'work_type', 'description', 'evidence_url', 'review_status', 'value_units', 'date'], 'allocations': ['pot_id', 'recipient', 'purpose', 'amount', 'status', 'date', 'evidence', 'notes'], 'proposals': ['pot_id', 'title', 'proposer', 'status', 'votes_for', 'votes_against', 'votes_abstain', 'quorum', 'conflict_declared', 'notes'], 'audit_events': ['action', 'table_name', 'record_id', 'actor', 'details', 'created_at']}
REQUIRED = {'pots': ['title', 'pot_type'], 'pledges': ['pot_id', 'amount'], 'contributions': ['pot_id', 'contributor', 'work_type'], 'allocations': ['pot_id', 'recipient', 'amount'], 'proposals': ['title', 'proposer'], 'audit_events': []}
NUMERIC = {'pots': ['target_amount'], 'pledges': ['amount', 'pot_id'], 'contributions': ['pot_id', 'value_units'], 'allocations': ['amount', 'pot_id'], 'proposals': ['pot_id', 'quorum', 'votes_abstain', 'votes_against', 'votes_for'], 'audit_events': ['record_id']}
FLOATS = {'pots': ['target_amount'], 'pledges': ['amount'], 'contributions': ['value_units'], 'allocations': ['amount'], 'proposals': [], 'audit_events': []}
SCHEMA = """CREATE TABLE IF NOT EXISTS pots (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, pot_type TEXT NOT NULL, status TEXT DEFAULT 'Proposed', target_amount REAL DEFAULT 0, currency TEXT DEFAULT 'GBP', deadline TEXT DEFAULT '', owner TEXT DEFAULT '', risk_level TEXT DEFAULT 'Unassessed', description TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS pledges (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, source_type TEXT DEFAULT 'Record only', amount REAL NOT NULL, currency TEXT DEFAULT 'GBP', reference TEXT DEFAULT '', status TEXT DEFAULT 'Recorded', date TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS contributions (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, contributor TEXT NOT NULL, work_type TEXT NOT NULL, description TEXT DEFAULT '', evidence_url TEXT DEFAULT '', review_status TEXT DEFAULT 'Pending', value_units REAL DEFAULT 0, date TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS allocations (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, recipient TEXT NOT NULL, purpose TEXT DEFAULT '', amount REAL NOT NULL, status TEXT DEFAULT 'Recorded', date TEXT DEFAULT '', evidence TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS proposals (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER DEFAULT 0, title TEXT NOT NULL, proposer TEXT NOT NULL, status TEXT DEFAULT 'Draft', votes_for INTEGER DEFAULT 0, votes_against INTEGER DEFAULT 0, votes_abstain INTEGER DEFAULT 0, quorum INTEGER DEFAULT 0, conflict_declared TEXT DEFAULT 'No', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS audit_events (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, table_name TEXT NOT NULL, record_id INTEGER DEFAULT 0, actor TEXT DEFAULT 'local-prototype', details TEXT DEFAULT '', created_at TEXT DEFAULT '')"""

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / "impact.db"
        self.path = Path(path) if path else Path(os.environ.get("APP_DB", default))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.executescript(SCHEMA)
    def _connect(self):
        """Return a context manager that commits/rolls back and always closes the connection."""
        class _Conn:
            def __init__(self, path):
                self.con = sqlite3.connect(str(path), timeout=10)
                self.con.row_factory = sqlite3.Row
            def __enter__(self):
                return self.con
            def __exit__(self, exc_type, exc, tb):
                try:
                    if exc_type is None: self.con.commit()
                    else: self.con.rollback()
                finally:
                    self.con.close()
                return False
        return _Conn(self.path)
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
        if not isinstance(data, dict): raise ValueError("JSON object required")
        out = {}
        for col in TABLES[table]:
            if col in data and data[col] not in (None, ""):
                val = data[col]
                if col in NUMERIC[table]:
                    try: val = float(val) if col in FLOATS[table] else int(float(val))
                    except (TypeError, ValueError): raise ValueError(f"{col} must be numeric")
                if isinstance(val, str): val = val.strip()
                out[col] = val
        for req in REQUIRED[table]:
            if req not in out or out[req] in (None, ""): raise ValueError(f"{req} is required")
        return out
    def _audit(self, con, action, table, rid, details=''):
        con.execute("INSERT INTO audit_events (action,table_name,record_id,actor,details,created_at) VALUES (?,?,?,?,?,?)",
                    (action, table, int(rid or 0), 'local-prototype', details[:1000], datetime.now(timezone.utc).isoformat(timespec='seconds')))
    def create_record(self, table, data):
        clean = self._clean(table, data)
        cols = ",".join(clean); ph = ",".join("?" for _ in clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({ph})", list(clean.values()))
            rid = cur.lastrowid
            self._audit(con, 'CREATE', table, rid, 'fields=' + ','.join(clean.keys()))
            con.commit()
        return self.get_record(table, rid)
    def update_record(self, table, record_id, data):
        self._check_table(table)
        if not isinstance(data, dict): raise ValueError("JSON object required")
        fields = {}
        for col in TABLES[table]:
            if col in data:
                val = data[col]
                if val in (None, ""): fields[col] = ""
                else:
                    if col in NUMERIC[table]:
                        try: val = float(val) if col in FLOATS[table] else int(float(val))
                        except (TypeError, ValueError): raise ValueError(f"{col} must be numeric")
                    if isinstance(val, str): val = val.strip()
                    fields[col] = val
        if not fields: raise ValueError("no valid fields to update")
        for req in REQUIRED[table]:
            if req in fields and fields[req] in (None, ""): raise ValueError(f"{req} is required")
        assigns = ",".join(f"{k}=?" for k in fields)
        with self._connect() as con:
            cur = con.execute(f"UPDATE {table} SET {assigns} WHERE id=?", list(fields.values()) + [record_id])
            if cur.rowcount == 0: return None
            self._audit(con, 'UPDATE', table, record_id, 'fields=' + ','.join(fields.keys()))
            con.commit()
        return self.get_record(table, record_id)
    def delete_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            cur = con.execute(f"DELETE FROM {table} WHERE id=?", (record_id,))
            if cur.rowcount > 0: self._audit(con, 'DELETE', table, record_id, 'deleted')
            con.commit()
        return cur.rowcount > 0
    def _prepare_import(self, table, rows):
        self._check_table(table)
        if table in READ_ONLY: raise ValueError("read-only table")
        if not isinstance(rows, list): raise ValueError("rows must be a list")
        if len(rows) > 500: raise ValueError("maximum 500 rows per import")
        cleaned=[]; errors=[]
        for idx, row in enumerate(rows, start=1):
            try: cleaned.append(self._clean(table, row))
            except ValueError as exc: errors.append({"row": idx, "error": str(exc)})
        return cleaned, errors
    def validate_import(self, table, rows):
        cleaned, errors = self._prepare_import(table, rows)
        return {"table": table, "total": len(rows), "valid": len(cleaned), "invalid": len(errors), "errors": errors, "preview": cleaned[:5], "can_commit": len(errors) == 0 and len(rows) > 0}
    def import_records(self, table, rows):
        cleaned, errors = self._prepare_import(table, rows)
        report = {"table": table, "total": len(rows), "valid": len(cleaned), "invalid": len(errors), "errors": errors, "preview": cleaned[:5], "can_commit": len(errors) == 0 and len(rows) > 0}
        if errors or not cleaned: return report
        ids = []
        with self._connect() as con:
            for clean in cleaned:
                cols = ",".join(clean); ph = ",".join("?" for _ in clean)
                cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({ph})", list(clean.values()))
                ids.append(cur.lastrowid)
            self._audit(con, "IMPORT", table, 0, f"rows={len(ids)} first_id={ids[0]}")
        report["imported"] = len(ids); report["ids"] = ids
        return report
    def log_event(self, action, details=''):
        with self._connect() as con:
            self._audit(con, action, 'system', 0, details)
        return True
    def export_all(self):
        return {t: self.list_records(t) for t in TABLES}

    def summary(self):
        with self._connect() as con:
            def one(sql):
                row=con.execute(sql).fetchone(); return row[0] if row and row[0] is not None else 0
            pledges=round(one('SELECT COALESCE(SUM(amount),0) FROM pledges'),2)
            allocations=round(one('SELECT COALESCE(SUM(amount),0) FROM allocations'),2)
            return {'schema_version':SCHEMA_VERSION,'pots':one('SELECT COUNT(*) FROM pots'),'open_pots':one("SELECT COUNT(*) FROM pots WHERE status NOT IN ('Completed','Cancelled')"),'pledges_recorded':round(pledges,2),'allocations_recorded':round(allocations,2),'unallocated_record':max(round(pledges-allocations,2),0),'allocations_exceed_pledges_flag':allocations>pledges and pledges>0,'contributions':one('SELECT COUNT(*) FROM contributions'),'pending_contributions':one("SELECT COUNT(*) FROM contributions WHERE review_status='Pending'"),'proposals':one('SELECT COUNT(*) FROM proposals'),'open_proposals':one("SELECT COUNT(*) FROM proposals WHERE status IN ('Draft','Voting')"),'audit_events':one('SELECT COUNT(*) FROM audit_events'),'records_only':True}

META = {'pots': {'label': 'Funding pots', 'fields': [('title', 'Title'), ('pot_type', 'Pot type (R&D / Charity / Community / Education)'), ('status', 'Status'), ('target_amount', 'Target amount'), ('currency', 'Currency'), ('deadline', 'Deadline'), ('owner', 'Owner'), ('risk_level', 'Risk level'), ('description', 'Description')]}, 'pledges': {'label': 'Pledges / mock vouchers / donation records', 'fields': [('pot_id', 'Pot ID'), ('source_type', 'Source type'), ('amount', 'Amount'), ('currency', 'Currency'), ('reference', 'Reference'), ('status', 'Status'), ('date', 'Date'), ('notes', 'Notes')]}, 'contributions': {'label': 'Contribution evidence', 'fields': [('pot_id', 'Pot ID'), ('contributor', 'Contributor'), ('work_type', 'Work type'), ('description', 'Description'), ('evidence_url', 'Evidence URL / reference'), ('review_status', 'Review status'), ('value_units', 'Value units'), ('date', 'Date')]}, 'allocations': {'label': 'Charity / fund allocations (records only)', 'fields': [('pot_id', 'Pot ID'), ('recipient', 'Recipient'), ('purpose', 'Purpose'), ('amount', 'Amount'), ('status', 'Status'), ('date', 'Date'), ('evidence', 'Evidence reference'), ('notes', 'Notes')]}, 'proposals': {'label': 'Governance proposals (simulation)', 'fields': [('pot_id', 'Linked pot ID'), ('title', 'Title'), ('proposer', 'Proposer'), ('status', 'Status'), ('votes_for', 'Votes for'), ('votes_against', 'Votes against'), ('votes_abstain', 'Abstain'), ('quorum', 'Quorum'), ('conflict_declared', 'Conflict declared (Yes/No)'), ('notes', 'Notes')]}}
READ_ONLY = {'audit_events'}
META['audit_events'] = {'label': 'Audit log (append-only)', 'read_only': True, 'fields': [('action', 'Action'), ('table_name', 'Table'), ('record_id', 'Record ID'), ('actor', 'Actor'), ('details', 'Details'), ('created_at', 'Created at')]}
APP_ID = 'OP-881'
APP_TITLE = 'Impact Funding and Governance Platform'
APP_DESCRIPTION = 'Non-custodial records for community R&D pots, mock voucher/donation pledges, contribution evidence, allocations and proposal voting.'
BOUNDARIES = ['Records only: no custody, payments, vouchers, charity transfers, investments, tokens, wallets or binding DAO votes.', 'Not financial, investment, tax, legal or charity advice.', 'Charity, voucher, privacy, employment and consumer-law review required before real use.']
