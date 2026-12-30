"""SQLite data layer for OP-882 Rewards, Allocation and Compliance Console (prototype; records only)."""
from __future__ import annotations
import os, sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.1"

TABLES = {'assumptions': ['name', 'value', 'unit', 'notes'], 'cost_stages': ['stage', 'start_age', 'end_age', 'annual_cost', 'one_time_cost', 'notes'], 'reward_rules': ['module', 'activity', 'basis', 'rate', 'cap', 'active', 'notes'], 'ledger_events': ['event_type', 'module', 'amount', 'reference', 'date', 'notes'], 'risk_items': ['area', 'risk', 'severity', 'status', 'owner', 'mitigation', 'evidence'], 'audit_events': ['action', 'table_name', 'record_id', 'actor', 'details', 'created_at']}
REQUIRED = {'assumptions': ['name'], 'cost_stages': ['stage'], 'reward_rules': ['module', 'activity'], 'ledger_events': ['event_type', 'module', 'amount'], 'risk_items': ['area', 'risk', 'severity'], 'audit_events': []}
NUMERIC = {'assumptions': ['value'], 'cost_stages': ['annual_cost', 'end_age', 'one_time_cost', 'start_age'], 'reward_rules': ['cap', 'rate'], 'ledger_events': ['amount'], 'risk_items': [], 'audit_events': ['record_id']}
FLOATS = {'assumptions': ['value'], 'cost_stages': ['annual_cost', 'one_time_cost'], 'reward_rules': ['cap', 'rate'], 'ledger_events': ['amount'], 'risk_items': [], 'audit_events': []}
SCHEMA = """CREATE TABLE IF NOT EXISTS assumptions (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, value REAL DEFAULT 0, unit TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS cost_stages (id INTEGER PRIMARY KEY AUTOINCREMENT, stage TEXT NOT NULL, start_age REAL DEFAULT 0, end_age REAL DEFAULT 0, annual_cost REAL DEFAULT 0, one_time_cost REAL DEFAULT 0, notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS reward_rules (id INTEGER PRIMARY KEY AUTOINCREMENT, module TEXT NOT NULL, activity TEXT NOT NULL, basis TEXT DEFAULT '', rate REAL DEFAULT 0, cap REAL DEFAULT 0, active TEXT DEFAULT 'Yes', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS ledger_events (id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL, module TEXT NOT NULL, amount REAL NOT NULL, reference TEXT DEFAULT '', date TEXT DEFAULT '', notes TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS risk_items (id INTEGER PRIMARY KEY AUTOINCREMENT, area TEXT NOT NULL, risk TEXT NOT NULL, severity TEXT NOT NULL, status TEXT DEFAULT 'Open', owner TEXT DEFAULT '', mitigation TEXT DEFAULT '', evidence TEXT DEFAULT '');CREATE TABLE IF NOT EXISTS audit_events (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, table_name TEXT NOT NULL, record_id INTEGER DEFAULT 0, actor TEXT DEFAULT 'local-prototype', details TEXT DEFAULT '', created_at TEXT DEFAULT '')"""

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / "rewards.db"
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

    def _assumption(self, name, default=0.0):
        with self._connect() as con:
            row=con.execute('SELECT value FROM assumptions WHERE name=? ORDER BY id DESC LIMIT 1',(name,)).fetchone()
            return float(row[0]) if row and row[0] is not None else default
    def summary(self):
        with self._connect() as con:
            stages=[dict(r) for r in con.execute('SELECT * FROM cost_stages').fetchall()]
            events=[dict(r) for r in con.execute('SELECT event_type, COALESCE(SUM(amount),0) AS total FROM ledger_events GROUP BY event_type').fetchall()]
            def one(sql):
                row=con.execute(sql).fetchone(); return row[0] if row and row[0] is not None else 0
            counts={'reward_rules':one('SELECT COUNT(*) FROM reward_rules'),'active_reward_rules':one("SELECT COUNT(*) FROM reward_rules WHERE active='Yes'"),'ledger_events':one('SELECT COUNT(*) FROM ledger_events'),'risk_items':one('SELECT COUNT(*) FROM risk_items'),'open_high_risks':one("SELECT COUNT(*) FROM risk_items WHERE status='Open' AND severity IN ('High','Critical')"),'audit_events':one('SELECT COUNT(*) FROM audit_events')}
        infl=float(self._assumption('lifetime_inflation',0.0))
        total_today=0.0; total_infl=0.0
        for s in stages:
            years=max(float(s['end_age'] or 0)-float(s['start_age'] or 0),0)
            stage=years*float(s['annual_cost'] or 0)+float(s['one_time_cost'] or 0)
            mid=(float(s['start_age'] or 0)+float(s['end_age'] or 0))/2
            total_today+=stage; total_infl+=stage*((1+infl)**mid if infl>=0 else 1)
        by_event={r['event_type']:round(float(r['total']),2) for r in events}
        rewards=by_event.get('Reward',0.0); revenue=by_event.get('Revenue',0.0); operating=by_event.get('OperatingCost',0.0)
        sinks=by_event.get('Sink',0.0); reserve=by_event.get('ConversionReserve',0.0)
        gross_sinks=abs(sinks); gross_reserve=abs(reserve)
        max_share=float(self._assumption('max_reward_share',0.35)); share=(rewards/revenue) if revenue>0 else 0.0
        current_pop=float(self._assumption('current_population',8000000000.0)); planning_pop=float(self._assumption('planning_population',10000000000.0))
        return {'schema_version':SCHEMA_VERSION,'cost_stages':len(stages),'lifetime_cost_today':round(total_today,2),'lifetime_cost_inflated_scenario':round(total_infl,2),'global_current_population_arithmetic':round(total_today*current_pop,2) if current_pop else 0.0,'global_planning_population_arithmetic':round(total_today*planning_pop,2) if planning_pop else 0.0,'reward_rules':counts['reward_rules'],'active_reward_rules':counts['active_reward_rules'],'ledger_events':counts['ledger_events'],'rewards_recorded':rewards,'sinks_recorded':gross_sinks,'conversion_reserve_recorded':gross_reserve,'revenue_recorded':revenue,'operating_cost_recorded':abs(operating),'net_treasury_projection':round(revenue-abs(operating)-rewards+gross_sinks-gross_reserve,2),'reward_share':round(share,4),'reward_guardrail':('WITHIN' if share<=max_share else 'REVIEW'),'risk_items':counts['risk_items'],'open_high_risks':counts['open_high_risks'],'audit_events':counts['audit_events'],'records_only':True}

META = {'assumptions': {'label': 'Scenario assumptions', 'fields': [('name', 'Name'), ('value', 'Value'), ('unit', 'Unit'), ('notes', 'Notes')]}, 'cost_stages': {'label': 'Lifetime cost stages', 'fields': [('stage', 'Stage'), ('start_age', 'Start age'), ('end_age', 'End age'), ('annual_cost', 'Annual cost today'), ('one_time_cost', 'One-time cost today'), ('notes', 'Notes')]}, 'reward_rules': {'label': 'Reward policy rules', 'fields': [('module', 'Module'), ('activity', 'Activity'), ('basis', 'Basis / metric'), ('rate', 'Rate'), ('cap', 'Cap'), ('active', 'Active (Yes/No)'), ('notes', 'Notes')]}, 'ledger_events': {'label': 'Reward / treasury events (synthetic)', 'fields': [('event_type', 'Event type (Reward / Sink / ConversionReserve / Revenue / OperatingCost)'), ('module', 'Module'), ('amount', 'Amount'), ('reference', 'Reference'), ('date', 'Date'), ('notes', 'Notes')]}, 'risk_items': {'label': 'Risk, claims and compliance register', 'fields': [('area', 'Area'), ('risk', 'Risk / claim'), ('severity', 'Severity'), ('status', 'Status'), ('owner', 'Owner'), ('mitigation', 'Mitigation / control'), ('evidence', 'Evidence / verification status')]}}
READ_ONLY = {'audit_events'}
META['audit_events'] = {'label': 'Audit log (append-only)', 'read_only': True, 'fields': [('action', 'Action'), ('table_name', 'Table'), ('record_id', 'Record ID'), ('actor', 'Actor'), ('details', 'Details'), ('created_at', 'Created at')]}
APP_ID = 'OP-882'
APP_TITLE = 'Rewards, Allocation and Compliance Console'
APP_DESCRIPTION = 'Synthetic scenario records and arithmetic for lifetime/global allocation, reward rules, treasury events and risk/compliance claims.'
BOUNDARIES = ['Records and arithmetic only: no tokens, wallets, custody, payouts, conversion, investment advice, legal advice or compliance certification.', 'Synthetic assumptions are not forecasts or economic validation.', 'High-risk reward, financial, privacy and AI claims require qualified review.']
