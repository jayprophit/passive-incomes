"""SQLite data layer for OP-881 Impact Funding and Governance Platform (prototype; records only)."""
from __future__ import annotations
import os, sqlite3
from pathlib import Path

TABLES = {'pots': ['title', 'pot_type', 'status', 'target_amount', 'currency', 'deadline', 'owner', 'risk_level', 'description'], 'pledges': ['pot_id', 'source_type', 'amount', 'currency', 'reference', 'status', 'date', 'notes'], 'contributions': ['pot_id', 'contributor', 'work_type', 'description', 'evidence_url', 'review_status', 'value_units', 'date'], 'allocations': ['pot_id', 'recipient', 'purpose', 'amount', 'status', 'date', 'evidence', 'notes'], 'proposals': ['pot_id', 'title', 'proposer', 'status', 'votes_for', 'votes_against', 'votes_abstain', 'quorum', 'conflict_declared', 'notes']}
REQUIRED = {'pots': ['title', 'pot_type'], 'pledges': ['pot_id', 'amount'], 'contributions': ['pot_id', 'contributor', 'work_type'], 'allocations': ['pot_id', 'recipient', 'amount'], 'proposals': ['title', 'proposer']}
NUMERIC = {'pots': ['target_amount'], 'pledges': ['amount', 'pot_id'], 'contributions': ['pot_id', 'value_units'], 'allocations': ['amount', 'pot_id'], 'proposals': ['pot_id', 'quorum', 'votes_abstain', 'votes_against', 'votes_for']}
FLOATS = {'pots': ['target_amount'], 'pledges': ['amount'], 'contributions': ['value_units'], 'allocations': ['amount'], 'proposals': []}
SCHEMA = """CREATE TABLE IF NOT EXISTS pots (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, pot_type TEXT NOT NULL, status TEXT DEFAULT 'Proposed', target_amount REAL DEFAULT 0, currency TEXT DEFAULT 'GBP', deadline TEXT DEFAULT '', owner TEXT DEFAULT '', risk_level TEXT DEFAULT 'Unassessed', description TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS pledges (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, source_type TEXT DEFAULT 'Record only', amount REAL NOT NULL, currency TEXT DEFAULT 'GBP', reference TEXT DEFAULT '', status TEXT DEFAULT 'Recorded', date TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS contributions (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, contributor TEXT NOT NULL, work_type TEXT NOT NULL, description TEXT DEFAULT '', evidence_url TEXT DEFAULT '', review_status TEXT DEFAULT 'Pending', value_units REAL DEFAULT 0, date TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS allocations (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER NOT NULL, recipient TEXT NOT NULL, purpose TEXT DEFAULT '', amount REAL NOT NULL, status TEXT DEFAULT 'Recorded', date TEXT DEFAULT '', evidence TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS proposals (id INTEGER PRIMARY KEY AUTOINCREMENT, pot_id INTEGER DEFAULT 0, title TEXT NOT NULL, proposer TEXT NOT NULL, status TEXT DEFAULT 'Draft', votes_for INTEGER DEFAULT 0, votes_against INTEGER DEFAULT 0, votes_abstain INTEGER DEFAULT 0, quorum INTEGER DEFAULT 0, conflict_declared TEXT DEFAULT 'No', notes TEXT DEFAULT '')"""

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / "impact.db"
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
    def create_record(self, table, data):
        clean = self._clean(table, data)
        cols = ",".join(clean); ph = ",".join("?" for _ in clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({cols}) VALUES ({ph})", list(clean.values()))
            rid = cur.lastrowid; con.commit()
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
            cur = con.execute(f"UPDATE {table} SET {assigns} WHERE id=?", list(fields.values()) + [record_id]); con.commit()
            if cur.rowcount == 0: return None
        return self.get_record(table, record_id)
    def delete_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            cur = con.execute(f"DELETE FROM {table} WHERE id=?", (record_id,)); con.commit()
        return cur.rowcount > 0
    def export_all(self):
        return {t: self.list_records(t) for t in TABLES}

    def summary(self):
        with self._connect() as con:
            def one(sql):
                row=con.execute(sql).fetchone(); return row[0] if row and row[0] is not None else 0
            pledges=round(one('SELECT COALESCE(SUM(amount),0) FROM pledges'),2)
            allocations=round(one('SELECT COALESCE(SUM(amount),0) FROM allocations'),2)
            return {'pots':one('SELECT COUNT(*) FROM pots'),'open_pots':one("SELECT COUNT(*) FROM pots WHERE status NOT IN ('Completed','Cancelled')"),'pledges_recorded':round(pledges,2),'allocations_recorded':round(allocations,2),'unallocated_record':max(round(pledges-allocations,2),0),'allocations_exceed_pledges_flag':allocations>pledges and pledges>0,'contributions':one('SELECT COUNT(*) FROM contributions'),'pending_contributions':one("SELECT COUNT(*) FROM contributions WHERE review_status='Pending'"),'proposals':one('SELECT COUNT(*) FROM proposals'),'open_proposals':one("SELECT COUNT(*) FROM proposals WHERE status IN ('Draft','Voting')"),'records_only':True}

META = {'pots': {'label': 'Funding pots', 'fields': [('title', 'Title'), ('pot_type', 'Pot type (R&D / Charity / Community / Education)'), ('status', 'Status'), ('target_amount', 'Target amount'), ('currency', 'Currency'), ('deadline', 'Deadline'), ('owner', 'Owner'), ('risk_level', 'Risk level'), ('description', 'Description')]}, 'pledges': {'label': 'Pledges / mock vouchers / donation records', 'fields': [('pot_id', 'Pot ID'), ('source_type', 'Source type'), ('amount', 'Amount'), ('currency', 'Currency'), ('reference', 'Reference'), ('status', 'Status'), ('date', 'Date'), ('notes', 'Notes')]}, 'contributions': {'label': 'Contribution evidence', 'fields': [('pot_id', 'Pot ID'), ('contributor', 'Contributor'), ('work_type', 'Work type'), ('description', 'Description'), ('evidence_url', 'Evidence URL / reference'), ('review_status', 'Review status'), ('value_units', 'Value units'), ('date', 'Date')]}, 'allocations': {'label': 'Charity / fund allocations (records only)', 'fields': [('pot_id', 'Pot ID'), ('recipient', 'Recipient'), ('purpose', 'Purpose'), ('amount', 'Amount'), ('status', 'Status'), ('date', 'Date'), ('evidence', 'Evidence reference'), ('notes', 'Notes')]}, 'proposals': {'label': 'Governance proposals (simulation)', 'fields': [('pot_id', 'Linked pot ID'), ('title', 'Title'), ('proposer', 'Proposer'), ('status', 'Status'), ('votes_for', 'Votes for'), ('votes_against', 'Votes against'), ('votes_abstain', 'Abstain'), ('quorum', 'Quorum'), ('conflict_declared', 'Conflict declared (Yes/No)'), ('notes', 'Notes')]}}
APP_ID = 'OP-881'
APP_TITLE = 'Impact Funding and Governance Platform'
APP_DESCRIPTION = 'Non-custodial records for community R&D pots, mock voucher/donation pledges, contribution evidence, allocations and proposal voting.'
BOUNDARIES = ['Records only: no custody, payments, vouchers, charity transfers, investments, tokens, wallets or binding DAO votes.', 'Not financial, investment, tax, legal or charity advice.', 'Charity, voucher, privacy, employment and consumer-law review required before real use.']
