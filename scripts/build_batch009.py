#!/usr/bin/env python3
"""Batch 009 generator: validation/commercialisation, live-data/API, DePIN, automation, localisation, agent and build-once prototypes (OP-816..OP-827)."""
from __future__ import annotations
import csv, hashlib, io, json, zipfile
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_batch008 import write_zip, readme, svg_card, preview_html, build_app

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
EVIDENCE = PRODUCTS / "evidence"
DATE = "2026-12-29"


def pack(op, artifact, files):
    path = PRODUCTS / op / artifact
    write_zip(path, files)
    return path, artifact


def main():
    out = []
    # OP-816 validation tracker app
    cfg = {
        "title": "Product validation sprint tracker",
        "slug": "validation",
        "port": 8084,
        "db_file": "validation.db",
        "artifact": "OP-816_Product_Validation_Sprint_Tracker_App.zip",
        "tables": {
            "opportunities": ["name", "category", "buyer_persona", "cheapest_test", "test_cost", "test_hours", "validation_status", "wtp_signal", "revenue_model", "compliance_flag", "sales_channel", "notes"],
            "evidence": ["opportunity_id", "date", "evidence_type", "description", "source_url", "outcome"],
        },
        "required": {"opportunities": ["name"], "evidence": ["opportunity_id", "date"]},
        "numeric": {"opportunities": {"test_cost", "test_hours"}, "evidence": {"opportunity_id"}},
        "float_fields": {"test_cost", "test_hours"},
        "schema": "CREATE TABLE IF NOT EXISTS opportunities (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT DEFAULT '', buyer_persona TEXT DEFAULT '', cheapest_test TEXT DEFAULT '', test_cost REAL DEFAULT 0, test_hours REAL DEFAULT 0, validation_status TEXT DEFAULT 'Untested', wtp_signal TEXT DEFAULT 'None yet', revenue_model TEXT DEFAULT '', compliance_flag TEXT DEFAULT 'None', sales_channel TEXT DEFAULT '', notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS evidence (id INTEGER PRIMARY KEY AUTOINCREMENT, opportunity_id INTEGER NOT NULL, date TEXT NOT NULL, evidence_type TEXT DEFAULT '', description TEXT DEFAULT '', source_url TEXT DEFAULT '', outcome TEXT DEFAULT '');",
        "summary_body": "            return {\n                'opportunities': scalar('SELECT COUNT(*) FROM opportunities'),\n                'untested': scalar(\"SELECT COUNT(*) FROM opportunities WHERE validation_status='Untested'\"),\n                'testing': scalar(\"SELECT COUNT(*) FROM opportunities WHERE validation_status='Testing'\"),\n                'tested_no_buyer': scalar(\"SELECT COUNT(*) FROM opportunities WHERE validation_status='Tested - no buyer'\"),\n                'tested_buyer': scalar(\"SELECT COUNT(*) FROM opportunities WHERE validation_status='Tested - buyer exists'\"),\n                'launched': scalar(\"SELECT COUNT(*) FROM opportunities WHERE validation_status='Launched'\"),\n                'total_test_cost': round(scalar('SELECT COALESCE(SUM(test_cost),0) FROM opportunities'), 2),\n                'evidence_items': scalar('SELECT COUNT(*) FROM evidence'),\n            }",
        "js_modules": """const MODULES = {
  opportunities: { title: 'Opportunities', fields: [['name','Opportunity / idea','text',true],['category','Category','text'],['buyer_persona','Buyer persona','text'],['cheapest_test','Cheapest validation test','text'],['test_cost','Test cost (£)','number'],['test_hours','Test hours','number'],['validation_status','Validation status','select',false,['Untested','Testing','Tested - no buyer','Tested - buyer exists','Launched','Killed']],['wtp_signal','Willingness-to-pay signal','text'],['revenue_model','Revenue model','text'],['compliance_flag','Compliance flag','select',false,['None','KYC','Securities review','Data privacy','Legal review']],['sales_channel','Sales channel','text'],['notes','Notes','textarea']], columns: ['name','category','validation_status','test_cost','test_hours','sales_channel'], labels: {validation_status:'Status', test_cost:'Test cost £', test_hours:'Hours', sales_channel:'Channel'} },
  evidence: { title: 'Evidence', fields: [['opportunity_id','Opportunity ID','number',true],['date','Date','date',true],['evidence_type','Type','select',false,['Conversation','Landing page','Pre-order / deposit','LOI','Sale','Other']],['description','Description','text'],['source_url','Source URL','text'],['outcome','Outcome','text']], columns: ['opportunity_id','date','evidence_type','description','outcome'], labels: {opportunity_id:'Opportunity ID', evidence_type:'Type'} }
};""",
        "js_summary": """const SUMMARY_CARDS = [['opportunities','Opportunities'],['untested','Untested'],['testing','Testing'],['tested_no_buyer','Tested — no buyer'],['tested_buyer','Tested — buyer exists'],['launched','Launched'],['total_test_cost','Total test cost £'],['evidence_items','Evidence items']];""",
        "first_table": "opportunities",
        "test": """import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        o = self.db.create_record('opportunities', {'name': 'Timesheet kit', 'category': 'Business', 'cheapest_test': '10 outreach messages', 'test_cost': '20', 'test_hours': '3', 'validation_status': 'Testing'})
        self.db.create_record('evidence', {'opportunity_id': o['id'], 'date': '2026-12-29', 'evidence_type': 'Conversation', 'outcome': 'Interested, no payment yet'})
        s = self.db.summary(); self.assertEqual(s['opportunities'], 1); self.assertEqual(s['testing'], 1); self.assertEqual(s['total_test_cost'], 20.0); self.assertEqual(s['evidence_items'], 1)
        self.assertEqual(self.db.update_record('opportunities', o['id'], {'validation_status': 'Tested - buyer exists'})['validation_status'], 'Tested - buyer exists')
        self.assertTrue(self.db.delete_record('evidence', 1)); self.assertFalse(self.db.delete_record('evidence', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('opportunities', {})
        with self.assertRaises(ValueError): self.db.create_record('evidence', {'opportunity_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('opportunities', {'name': 'Test idea'})
        self.assertEqual(set(self.db.export_all()), {'opportunities', 'evidence'})
if __name__ == '__main__': unittest.main()
""",
        "first_use": "Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8084 and record an opportunity, cheapest test and evidence.",
        "check": "Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, scoring formulas and commercial gates remain outstanding.",
        "desc": "Local-first full-stack validation sprint tracker PWA prototype.",
    }
    out.append(build_app("OP-816", cfg))

    # OP-817 commercial readiness scoring pack
    folder = "op-817-readiness-scorecard"; files = {}
    files[f"{folder}/scorecard_template.csv"] = "opportunity_id,opportunity,buyer_reach_1_5,wtp_1_5,delivery_speed_1_5,compliance_risk_1_5,delivery_cost_1_5,score,validation_status,next_action\nOP-001,Example item,3,2,5,1,2,=B2*0+D2*2+E2*3+F2-G2*2-H2,Untested,Run 10 outreach messages\n"
    files[f"{folder}/scoring-guide.md"] = "# Commercial readiness scoring guide\n\nScore formula: **Buyer reach × 2 + Willingness-to-pay × 3 + Delivery speed − Compliance risk × 2 − Delivery cost**.\n\nSuggested interpretation: below 8 = park; 8–19 = validate; 20+ only when supported by real conversations/pre-orders/LOIs/sales. Scores are heuristics and not market proof.\n\n| Factor | 1 | 3 | 5 |\n|---|---|---|---|\n| Buyer reach | No route to buyers | Warm network/community | Direct access to named buyers |\n| Willingness-to-pay | No interest | Positive conversations | Pre-order/deposit/sale evidence |\n| Delivery speed | Months | Weeks | Days |\n| Compliance risk | Low | Moderate review | Regulated/high risk |\n| Delivery cost | Very high | Moderate | Near zero |\n"
    files[f"{folder}/html/scorecard.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Commercial readiness scorecard</title><style>body{font-family:system-ui;max-width:720px;margin:24px auto;padding:0 16px}label{display:block;margin:12px 0 4px;font-weight:600}input,select{width:100%;padding:8px;box-sizing:border-box}button{margin-top:16px;padding:10px 16px;border:0;border-radius:10px;background:#2f6fed;color:#fff;font-weight:700}#out{font-size:1.5rem;font-weight:800;margin-top:16px}</style></head><body><h1>Commercial readiness scorecard</h1><p>Offline scoring helper. Scores are heuristics; evidence still required.</p><label for="name">Opportunity</label><input id="name"><label for="reach">Buyer reach (1–5)</label><input id="reach" type="number" min="1" max="5" value="3"><label for="wtp">Willingness-to-pay (1–5)</label><input id="wtp" type="number" min="1" max="5" value="1"><label for="speed">Delivery speed (1–5)</label><input id="speed" type="number" min="1" max="5" value="3"><label for="risk">Compliance risk (1–5)</label><input id="risk" type="number" min="1" max="5" value="1"><label for="cost">Delivery cost (1–5)</label><input id="cost" type="number" min="1" max="5" value="2"><button id="calc" type="button">Calculate score</button><div id="out" aria-live="polite"></div><script>document.getElementById("calc").onclick=function(){var n=function(id){return Number(document.getElementById(id).value)||0};var s=n("reach")*2+n("wtp")*3+n("speed")-n("risk")*2-n("cost");document.getElementById("out").textContent="Score: "+s;};</script></body></html>'
    files[f"{folder}/README.md"] = readme("OP-817 — Commercial readiness scoring template pack", "CSV scoring sheet, HTML scorecard and scoring guide for ranking opportunities by reach, willingness-to-pay, delivery speed, compliance risk and delivery cost.", "`scorecard_template.csv`, `scoring-guide.md`, `html/scorecard.html`.", "Original heuristic template; scores are not market evidence or a sales guarantee. Validate with real conversations and payments.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-817", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-817", "OP-817_Commercial_Readiness_Scoring_Template_Pack.zip", files))

    # OP-818 AI training-data licensing readiness pack
    folder = "op-818-ai-data-licensing"; files = {}
    files[f"{folder}/templates/data-card.md"] = "# Dataset data card\n\n- Dataset name:\n- Owner(s):\n- Source / collection method:\n- Consent/lawful basis:\n- Geography / dates:\n- Format / size:\n- Fields and descriptions:\n- Preprocessing:\n- Limitations / bias:\n- PII or sensitive data: [none / describe]\n- Rights / third-party content:\n- Licence offered:\n- Retention / deletion:\n- Contact:\n"
    files[f"{folder}/templates/consent-checklist.md"] = "# Consent and rights checklist\n\n- [ ] Can you prove the dataset was collected lawfully?\n- [ ] Do consents cover AI training or licensing? (obtain legal advice)\n- [ ] Are third-party or public sources licensed for this use?\n- [ ] Are individuals identifiable or sensitive categories present?\n- [ ] Is removal/withdrawal handled?\n- [ ] Have you documented restrictions and provenance?\n- [ ] Has privacy/legal counsel reviewed before any external sharing?\n"
    files[f"{folder}/templates/buyer-outreach.md"] = "# Buyer outreach note\n\nSubject: Dataset enquiry — [domain] — [size/format]\n\nHello [name], I represent [owner] and we have a documented [domain] dataset collected under [basis]. The data card is attached. It is proposed for [non-exclusive licence / evaluation sample] only. No data is shared until a written agreement and rights check are complete. Would an evaluation sample under NDA be useful?\n"
    files[f"{folder}/schema/data-card.schema.json"] = json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "required": ["dataset_name", "owner", "lawful_basis", "fields", "licence"], "properties": {"dataset_name": {"type": "string"}, "owner": {"type": "string"}, "lawful_basis": {"type": "string"}, "fields": {"type": "array", "items": {"type": "string"}}, "licence": {"type": "string"}, "limitations": {"type": "string"}, "contains_personal_data": {"type": "boolean"}}}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-818 — AI training-data licensing readiness pack", "Rights-first templates for preparing an original or authorised dataset for potential AI-training/licensing conversations. No dataset is included.", "`templates/data-card.md`, `templates/consent-checklist.md`, `templates/buyer-outreach.md`, `schema/data-card.schema.json`.", "Templates only; not legal or privacy advice. Do not share personal, confidential or third-party data without lawful basis, consent/licence and qualified review.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-818", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-818", "OP-818_AI_Training_Data_Licensing_Readiness_Pack.zip", files))

    # OP-819 pay-per-query dataset API starter
    folder = "op-819-dataset-api-starter"; files = {}
    files[f"{folder}/api/db.py"] = '''"""SQLite metering + dataset layer for OP-819 dataset API starter (prototype)."""
from __future__ import annotations
import csv, hashlib, os, sqlite3
from pathlib import Path
DEFAULT_DATA = Path(__file__).resolve().parent / "data" / "sample.csv"
def init(path):
    con = sqlite3.connect(str(path)); con.row_factory = sqlite3.Row
    con.executescript("CREATE TABLE IF NOT EXISTS api_keys (key TEXT PRIMARY KEY, label TEXT, active INTEGER DEFAULT 1, monthly_free INTEGER DEFAULT 5); CREATE TABLE IF NOT EXISTS usage (id INTEGER PRIMARY KEY AUTOINCREMENT, api_key TEXT, dataset TEXT, ts TEXT DEFAULT CURRENT_TIMESTAMP, rows_returned INTEGER DEFAULT 0);")
    return con
def seed_key(path, key, label="demo", monthly_free=5):
    con = init(path); con.execute("INSERT OR IGNORE INTO api_keys (key,label,monthly_free) VALUES (?,?,?)", (key, label, monthly_free)); con.commit(); con.close()
def meter(path, key, dataset, rows):
    con = init(path); con.execute("INSERT INTO usage (api_key,dataset,rows_returned) VALUES (?,?,?)", (key, dataset, rows)); con.commit(); con.close()
def usage_count(path, key):
    con = init(path); n = con.execute("SELECT COUNT(*) FROM usage WHERE api_key=?", (key,)).fetchone()[0]; con.close(); return n
def query_csv(path, limit=5, contains=""):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if contains:
        needle = contains.lower(); rows = [r for r in rows if any(needle in str(v).lower() for v in r.values())]
    return rows[:max(0, min(int(limit), 100))]
'''
    files[f"{folder}/api/server.py"] = '''#!/usr/bin/env python3
"""OP-819 pay-per-query dataset API starter (Python stdlib + SQLite metering). Prototype only."""
from __future__ import annotations
import argparse, csv, json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
APP = Path(__file__).resolve().parent
sys.path.insert(0, str(APP))
import db
DB_PATH = os.environ.get("USAGE_DB", str(APP / "usage.db"))
DATA_PATH = APP / "data" / "sample.csv"
DEMO_KEY = "demo-key-change-me"

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): return
    def _json(self, status, data):
        body = json.dumps(data).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/health": return self._json(200, {"ok": True})
        if p.path in ("/", "/index.html"): return self._send_static("index.html")
        if p.path == "/v1/query":
            key = self.headers.get("X-API-Key", "")
            con = db.init(DB_PATH); row = con.execute("SELECT * FROM api_keys WHERE key=? AND active=1", (key,)).fetchone(); con.close()
            if not row: return self._json(401, {"error": "invalid or missing API key"})
            used = db.usage_count(DB_PATH, key)
            if used >= int(row["monthly_free"]): return self._json(429, {"error": "demo free quota reached"})
            q = parse_qs(p.query); limit = int((q.get("limit") or ["5"])[0]); contains = (q.get("contains") or [""])[0]
            rows = db.query_csv(DATA_PATH, limit, contains); db.meter(DB_PATH, key, "sample", len(rows))
            return self._json(200, {"dataset": "sample", "count": len(rows), "rows": rows, "demo_quota_used": used + 1})
        self._json(404, {"error": "not found"})
    def _send_static(self, name):
        f = APP / "static" / name; body = f.read_bytes(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--host", default="127.0.0.1"); ap.add_argument("--port", type=int, default=8085); a = ap.parse_args()
    db.seed_key(DB_PATH, DEMO_KEY); print("OP-819 prototype: http://%s:%d  demo key set in server.py" % (a.host, a.port))
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
if __name__ == "__main__": main()
'''
    files[f"{folder}/api/data/sample.csv"] = "id,title,kind,note\n1,Example dataset row 1,reference,Replace with your own authorised data\n2,Example dataset row 2,template,No personal or third-party data included\n3,Example dataset row 3,asset,Prototype sample only\n"
    files[f"{folder}/api/static/index.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OP-819 dataset API starter</title><style>body{font-family:system-ui;max-width:720px;margin:24px auto;padding:0 16px}code{background:#eef;padding:2px 5px;border-radius:4px}pre{background:#101827;color:#e8eefc;padding:14px;border-radius:10px;overflow:auto}</style></head><body><h1>OP-819 Dataset API starter</h1><p>Prototype: Python standard-library HTTP server + SQLite request metering. Local-only; no auth/TLS/billing integration.</p><pre>curl -H "X-API-Key: demo-key-change-me" "http://127.0.0.1:8085/v1/query?limit=2&amp;contains=example"</pre><p>Replace the sample CSV with your own authorised dataset and add production auth, rate limits, TLS and billing before public use.</p></body></html>'
    files[f"{folder}/api/tests/test_db.py"] = '''import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import db
class ApiDbTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'usage.db'; self.data = Path(self.tmp.name) / 'sample.csv'
        self.data.write_text('id,name\\n1,Alpha\\n2,Beta\\n', encoding='utf-8')
    def test_metering_and_query(self):
        db.seed_key(self.path, 'demo'); self.assertEqual(len(db.query_csv(self.data, 1, 'a')), 1)
        db.meter(self.path, 'demo', 'sample', 2); self.assertEqual(db.usage_count(self.path, 'demo'), 1)
if __name__ == '__main__': unittest.main()
'''
    files[f"{folder}/README.md"] = readme("OP-819 — Pay-per-query dataset API starter (full-stack prototype)", "Python standard-library HTTP API with SQLite request metering, API key check, sample dataset, static documentation page and tests.", "`api/server.py`, `api/db.py`, `api/data/sample.csv`, `api/static/index.html`, `api/tests/test_db.py`.", "Prototype only; no production auth, TLS, rate limits, billing or real dataset. Sample data only; do not expose to the public internet without security and legal review.")
    files[f"{folder}/api/README.md"] = "# Run OP-819 prototype\n\n`python3 api/server.py --host 127.0.0.1 --port 8085` then open http://127.0.0.1:8085. Replace `api/data/sample.csv` with authorised data. Demo key is not production auth.\n"
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-819", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-819", "OP-819_Pay_Per_Query_Dataset_API_Starter.zip", files))

    # OP-820 DePIN operations blueprint
    folder = "op-820-depin-operations"; files = {}
    files[f"{folder}/templates/operations-checklist.md"] = "# DePIN / hardware node operations checklist\n\n- [ ] Define supported hardware, network and power requirements\n- [ ] Document installation, maintenance, monitoring and escalation\n- [ ] Verify local energy, tax, insurance and regulatory obligations (seek advice)\n- [ ] Create customer scope and written risk disclosure — no yield promise\n- [ ] Define alert thresholds, incident process and backup connectivity\n- [ ] Record uptime, costs and rewards factually\n- [ ] Review provider terms and privacy/security requirements\n"
    files[f"{folder}/roi-calculator-template.csv"] = "item,quantity,unit_cost,monthly_cost,notes\nHardware,1,0,0,Enter actual quote\nElectricity (kWh),0,0,0,Use local tariff\nConnectivity,1,0,0,Monthly plan\nMaintenance hours,0,0,0,Operator time\nPlatform fees,0,0,0,Check provider terms\nExpected reward,1,0,0,Illustrative only — not a forecast\n"
    files[f"{folder}/templates/customer-agreement-scope.md"] = "# Scope note — hardware operations support\n\nSupplier: [name]. Customer: [name]. Equipment location: [site].\n\nServices: installation checklist, monitoring alerts, scheduled checks, incident escalation.\n\nOut of scope: guaranteed rewards, investment returns, tax/accounting advice, unauthorised modifications.\n\nFees: £[amount] setup + £[amount]/month. Term and cancellation: [terms].\n\nRisks: equipment failure, network change, reward variability, electricity costs. Customer should take independent advice where needed.\n"
    files[f"{folder}/risk-disclosure.md"] = "# Risk disclosure starter\n\nDePIN/compute node rewards are variable and may be zero. Hardware can fail or become obsolete. Energy, connectivity, tax, insurance, security and regulatory obligations vary by location. No income, yield or return is promised. This document is a planning template, not financial/legal/tax advice.\n"
    files[f"{folder}/README.md"] = readme("OP-820 — DePIN hardware operations blueprint pack", "Service templates for productized setup, monitoring and management of DePIN/compute nodes — focused on operational services, not yield claims.", "`templates/operations-checklist.md`, `roi-calculator-template.csv`, `templates/customer-agreement-scope.md`, `risk-disclosure.md`.", "Planning templates only; DePIN returns are volatile and may be zero. Legal, tax, energy and safety advice required; no returns guaranteed.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-820", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-820", "OP-820_DePIN_Hardware_Operations_Blueprint_Pack.zip", files))

    # OP-821 automation-template starter
    folder = "op-821-automation-template-starter"; files = {}
    files[f"{folder}/workflow.example.json"] = json.dumps({"name": "Example workflow blueprint", "version": "0.1.0", "trigger": {"type": "manual"}, "steps": [{"id": "1", "type": "input", "label": "Receive request"}, {"id": "2", "type": "transform", "description": "Validate fields against rules"}, {"id": "3", "type": "human-approval", "description": "Require approval before external action"}, {"id": "4", "type": "output", "description": "Write result to log"}], "security": {"secrets": "use environment variables or secret store", "external_action": "approval required"}}, indent=2)
    files[f"{folder}/listing-copy.md"] = "# Marketplace listing starter\n\n**Title:** [Workflow outcome] automation template\n\n**Who it is for:** [role + tool]\n\n**What it does:** [short description]\n\n**What is included:** workflow blueprint, setup guide, example input/output, licence terms.\n\n**Compatibility:** [tool/version tested] — not tested in every host.\n\n**Limitations:** requires [accounts/API keys], user is responsible for platform terms and data privacy.\n"
    files[f"{folder}/pricing-and-licence.md"] = "# Pricing and licence guide\n\n- Personal licence: single user.\n- Team licence: internal team use.\n- No resale/redistribution of source template.\n- Includes updates for [period] and support boundary: [email/scope].\n- Do not advertise as official/endorsed by any automation platform without permission.\n"
    files[f"{folder}/security-checklist.md"] = "# Automation template security checklist\n\n- [ ] No embedded credentials or API keys\n- [ ] Least-privilege tokens documented\n- [ ] Human approval before external messages/payments/deletes\n- [ ] Input validation and error handling\n- [ ] Data/privacy boundaries clear\n- [ ] Tested on synthetic data only\n- [ ] Platform terms and licence checked\n"
    files[f"{folder}/README.md"] = readme("OP-821 — Automation-template marketplace starter pack", "Blueprint, listing copy, pricing/licence guide, security checklist and JSON workflow schema for productising automation templates.", "`workflow.example.json`, `listing-copy.md`, `pricing-and-licence.md`, `security-checklist.md`.", "Original planning templates; not a finished n8n/Make/Zapier workflow. Platform terms, compatibility and security testing required.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-821", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-821", "OP-821_Automation_Template_Marketplace_Starter_Pack.zip", files))

    # OP-822 voice/activity data rights
    folder = "op-822-voice-activity-rights"; files = {}
    files[f"{folder}/templates/consent-script.md"] = "# Consent conversation starter (not legal advice)\n\nExplain: what data will be recorded, why, where stored, who may access it, whether it may be licensed to third parties, retention and how to withdraw. Do not record until the person understands and gives documented consent. Sensitive/voice/biometric rules vary by jurisdiction — seek legal privacy advice.\n"
    files[f"{folder}/rights-inventory.csv"] = "asset_id,description,capture_method,consent_evidence,third_party_content,personal_data_risk,permitted_use,retention,review_date,notes\nDATA-001,Example: synthetic demo recording,Scripted synthetic placeholder,None,None,None,Template only,None,2026-12-29,Replace with actual authorised asset\n"
    files[f"{folder}/data-card.md"] = "# Voice / activity dataset data card\n\n- Dataset ID:\n- Data owner:\n- Collection method and date range:\n- Consent records / withdrawal route:\n- Contains identifiable persons: yes/no\n- Sensitive data: yes/no\n- Third-party content: none/list\n- Permitted uses / restrictions:\n- Storage and security:\n- Retention/deletion:\n- Commercial licence status: not cleared until review\n"
    files[f"{folder}/README.md"] = readme("OP-822 — Voice and activity data licensing rights pack", "Consent script, rights inventory, data card and checklist for preparing original voice/activity data for potential licensing conversations. No personal data included.", "`templates/consent-script.md`, `rights-inventory.csv`, `data-card.md`.", "Not legal or privacy advice. Biometric/voice/activity data is sensitive; obtain jurisdiction-specific consent, privacy and rights review before collecting, sharing or licensing any data.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-822", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-822", "OP-822_Voice_and_Activity_Data_Licensing_Rights_Pack.zip", files))

    # OP-823 localisation readiness pack
    folder = "op-823-localisation-readiness"; files = {}
    files[f"{folder}/phrase-pack.csv"] = "key,en,es,fr,notes\nnav_home,Home,Inicio,Accueil,Starter phrases — native speaker review required\nnav_settings,Settings,Configuración,Paramètres,Starter phrases — native speaker review required\nsave,Save,Guardar,Enregistrer,Starter phrases — native speaker review required\ncancel,Cancel,Cancelar,Annuler,Starter phrases — native speaker review required\nprice,Price,Precio,Prix,Starter phrases — native speaker review required\ncontact,Contact,Contacto,Contact,Starter phrases — native speaker review required\n"
    files[f"{folder}/locale-checklist.md"] = "# Localisation checklist\n\n- [ ] Which locale/country, not just language?\n- [ ] Currency, date, number and address formats checked?\n- [ ] Native speaker reviewed every phrase?\n- [ ] Legal/tax/consumer text adapted by qualified adviser?\n- [ ] UI layout checked for longer translations?\n- [ ] Right-to-left or special scripts considered if needed?\n- [ ] Local payment methods and delivery checked?\n"
    files[f"{folder}/locale-metadata.json"] = json.dumps({"source_locale": "en-GB", "target_locales": ["es-ES", "fr-FR"], "currency": ["GBP", "EUR"], "date_format_examples": {"en-GB": "29/12/2026", "es-ES": "29/12/2026", "fr-FR": "29/12/2026"}, "reviewer": ""}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-823 — Localisation readiness and phrase pack", "Starter English/Spanish/French interface phrases, locale checklist and metadata JSON for planning localised digital products.", "`phrase-pack.csv`, `locale-checklist.md`, `locale-metadata.json`.", "Sample phrases only; must be reviewed by native speakers and adapted for legal/currency/date conventions before publication. Not a full translation service.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-823", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-823", "OP-823_Localisation_Readiness_and_Phrase_Pack.zip", files))

    # OP-824 autonomous agent experiment log
    folder = "op-824-agent-experiment-log"; files = {}
    files[f"{folder}/experiment-log.json"] = json.dumps({"experiments": [{"id": "EXP-001", "hypothesis": "", "role": "human reviewer", "agent_tasks": [], "permitted_tools": [], "prohibited_actions": ["external payments", "deleting data", "sending external messages without approval"], "budget_limit": 0, "human_approval_gate": "before any external action", "kill_criteria": "", "result": "", "date": ""}]}, indent=2)
    files[f"{folder}/permission-boundary-checklist.md"] = "# Agent permission boundary checklist\n\n- [ ] Human owner and reviewer named\n- [ ] Allowed tools/files explicitly listed\n- [ ] External actions (email, payments, purchases, publishing, API writes) require approval\n- [ ] No secrets in prompts or logs\n- [ ] Cost/spend limit recorded\n- [ ] Synthetic test data used\n- [ ] Stop/kill switch and rollback described\n- [ ] Legal/security review for regulated or consequential actions\n"
    files[f"{folder}/templates/experiment-log.md"] = "# Agent business experiment\n\nDate:  Hypothesis:  Scope:  Permitted tools:  Prohibited actions:  Budget cap:  Human approval gate:  Observed result:  Cost:  Decision (continue / stop):\n"
    files[f"{folder}/README.md"] = readme("OP-824 — Autonomous agent business experiment log", "JSON log and permission-boundary templates for evaluating agent-operated workflows under human approval; does not authorise autonomous external actions.", "`experiment-log.json`, `permission-boundary-checklist.md`, `templates/experiment-log.md`.", "Planning templates only. Autonomous agent/token businesses are early and risky; no external spend/action is authorised. Legal/security review required.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-824", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-824", "OP-824_Autonomous_Agent_Business_Experiment_Log.zip", files))

    # OP-825 build-once sell-many playbook
    folder = "op-825-build-once-playbook"; files = {}
    files[f"{folder}/playbook.md"] = "# Build-once, sell-many product playbook\n\n## Product types to evaluate\nBooks/PDFs, templates/spreadsheets, CAD/design assets, software/code templates, audio/sound packs, video/motion templates, courses/learning packs, plugins/extensions, stock/media licensing.\n\n## Qualification\n1. One specific buyer and pain.\n2. Digital delivery with low marginal cost.\n3. Clear rights and licence.\n4. Discoverable channel and searchable keywords.\n5. Cheapest paid validation test defined.\n6. Support boundary and refund policy.\n\n## Scaling loop\nValidate → package → publish on one channel → measure conversion → fix friction → add adjacent product → automate delivery.\n\nNo model guarantees sales; treat forecasts as hypotheses.\n"
    files[f"{folder}/channel-matrix.csv"] = "product_type,primary_channel,secondary_channel,audience_strength,fee_or_risk_note,developer_persona_fit\nTemplates/spreadsheets,Etsy,Own store/Gumroad,Search-driven buyers,Fees vary; crowded generic category,Manual or AI-automated\nNotion/import templates,Gumroad,Notion marketplaces,Creator audience,Platform terms/fees; limited discovery,Solo creator\nCAD/3D assets,Direct/own store,CAD/3D marketplaces,Niche professional buyers,Rights/compatibility checks,Manual/CAD specialist\nCode templates/scripts,Own store/GitHub,Code marketplaces,Developers,Marketplace fees/competition; support burden,Manual/AI-assisted\nEbooks/guides,Amazon KDP,Own store/Etsy,Search-driven readers,Royalty/fee terms vary,Manual/AI-assisted\nAudiobooks,ACX/Findaway,Own store,Listeners,Distribution and narration rights rules,Solo creator\nCourses,Own school/Whop,Udemy/Marketplaces,Learners,Platform pricing/promotion control; production effort,Educator\nMicro-SaaS,Own site/Stripe,Marketplaces/integrations,Recurring pain,Hosting/support/security costs,Developer/AI-assisted\nServices,Fiverr,Upwork/LinkedIn,Buyers seeking help,Marketplace fees; linear time,Manual/AI-assisted\nData/API,Direct/RapidAPI-like,Dataset marketplaces,Developers/researchers,Privacy/rights/billing/metering,Developer\n"
    files[f"{folder}/launch-checklist.json"] = json.dumps({"steps": [{"id": "buyer", "task": "Name one buyer persona and pain", "done": False}, {"id": "rights", "task": "Confirm original/authorised content and licence", "done": False}, {"id": "validate", "task": "Run cheapest validation test with real buyers", "done": False}, {"id": "package", "task": "Package product, instructions, licence and support boundary", "done": False}, {"id": "channel", "task": "Choose primary channel and check fees/terms", "done": False}, {"id": "delivery", "task": "Test payment, download and refund process", "done": False}, {"id": "measure", "task": "Track sales, refunds, support time and feedback", "done": False}]}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-825 — Build-once, sell-many product playbook", "Playbook, channel matrix and checklist for choosing and launching scalable digital products.", "`playbook.md`, `channel-matrix.csv`, `launch-checklist.json`.", "Original planning guide; no sales, reach or income are guaranteed. Check platform terms, fees, tax and rights before sale.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-825", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-825", "OP-825_Build_Once_Sell_Many_Product_Playbook.zip", files))

    # OP-826 short-form video hooks/scripts
    folder = "op-826-shortform-hooks-pack"; files = {}
    hooks = [
        "Stop doing [common task] the hard way — here is the 10-second fix.",
        "If you [buyer role], this saves you [specific time/cost].",
        "Three signs your [workflow] is costing you money.",
        "I tested [tool] on one real job — here is what happened.",
        "The template I use every week for [task].",
        "Before vs after: [process] in 30 seconds.",
        "Nobody talks about this step in [industry].",
        "Save this checklist before your next [task].",
        "One mistake to avoid when [common action].",
        "The difference between [option A] and [B] in 20 seconds.",
        "What I would do first if I started [business] today.",
        "This one-page tracker keeps [process] tidy.",
        "How to prepare for [event] without a spreadsheet maze.",
        "A simple way to explain [concept] to a client.",
        "The question to ask before paying for [service/tool].",
        "Three things I check before [decision].",
        "Why your [document] keeps getting delayed.",
        "Turn [manual task] into a repeatable checklist.",
        "What a good [deliverable] looks like in 15 seconds.",
        "The cheapest way to test a [product] idea.",
        "How to spot a [problem] early.",
        "Before you buy [product], check these three things.",
        "A tiny change that made [task] clearer.",
        "What to keep in your [project] handover pack.",
        "The two-minute weekly review for [buyer].",
        "How to organise [assets] so you can find them again.",
        "Three fields every [record] should include.",
        "The difference between a quote and a scope change.",
        "What I would automate first in a small business.",
        "Save this if you keep losing track of [task].",
    ]
    files[f"{folder}/hooks.csv"] = "id,hook,theme\n" + "\n".join(f"{i+1},\"{h.replace(chr(34), chr(39))}\",planning" for i, h in enumerate(hooks)) + "\n"
    files[f"{folder}/scripts.md"] = "# Short-form script template\n\n- **Hook (0–2s):** [choose hook]\n- **Context (2–4s):** [who this is for]\n- **Value (4–10s):** [one useful step with visual]\n- **Demo/proof (10–15s):** [screen/record or example]\n- **CTA (15–18s):** [neutral next step]\n\nKeep claims factual. Do not promise income, results or virality.\n"
    files[f"{folder}/captions.md"] = "# Caption and thumbnail starter\n\n- Caption: [hook] + one concrete detail + one CTA.\n- Thumbnail text: 2–4 plain words, high contrast, no false claims.\n- Alt text: describe the visual and on-screen text.\n- Disclosure: add #ad / affiliate / AI disclosure where applicable.\n"
    files[f"{folder}/README.md"] = readme("OP-826 — Short-form video hook, script and caption pack", "30 original hook templates, a script template, caption/thumbnail guide and planning CSV for short-form video content.", "`hooks.csv`, `scripts.md`, `captions.md`.", "Planning templates only; no guarantee of views, reach or revenue. Check platform rules, rights, disclosure and claims before publishing.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-826", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-826", "OP-826_Short_Form_Video_Hook_Script_and_Caption_Pack.zip", files))

    # OP-827 audiobook release checklist
    folder = "op-827-audiobook-release-pack"; files = {}
    files[f"{folder}/release-checklist.md"] = "# Audiobook release checklist\n\n- [ ] Confirm audio rights and narrator consent/contract\n- [ ] Check distributor rules for synthetic/AI narration disclosure\n- [ ] Review manuscript for factual, legal or sensitive issues\n- [ ] Test chapter audio quality, levels and pronunciation\n- [ ] Prepare cover, metadata, description and keywords\n- [ ] Complete tax/payment details\n- [ ] Order and review proof\n- [ ] Record ISBN/ASIN and release dates across channels\n- [ ] Plan accessibility and error-correction route\n"
    files[f"{folder}/rights-checklist.md"] = "# Narration rights and consent starter — not legal advice\n\n- Who owns the text?\n- Human narrator: contract, rate, approvals, usage term.\n- Synthetic narration: distributor disclosure, voice consent, prohibited-use review.\n- Third-party quotes/trademarks/permissions?\n- Get qualified legal advice for your jurisdiction and distributor.\n"
    files[f"{folder}/distribution-comparison.csv"] = "channel,model,notes,verify_before_use\nAmazon KDP/Audible,Marketplace royalties/retail terms,Distributor rules and royalty terms vary,Check current terms and synthetic-audio policy\nFindaway Voices/other distributors,Wide distribution,Terms vary by distributor,Verify current terms and rights\nDirect audio download,Own store/Direct,Full customer relationship but you bring traffic,Check payment/delivery/tax obligations\n"
    files[f"{folder}/metadata-template.json"] = json.dumps({"title": "", "subtitle": "", "author": "", "narrator": "", "publisher": "", "language": "en-GB", "description": "", "keywords": [], "rights": "", "ai_narration_disclosed": None, "isbn_or_asin": "", "release_date": ""}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-827 — Audiobook and AI narration release checklist pack", "Release checklist, narration-rights checklist, distribution comparison CSV and metadata JSON template.", "`release-checklist.md`, `rights-checklist.md`, `distribution-comparison.csv`, `metadata-template.json`.", "Planning templates only; not legal advice. Audiobook channels and synthetic narration rules vary and change; review distributor terms and rights with a qualified adviser.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-827", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append(pack("OP-827", "OP-827_Audiobook_and_AI_Narration_Release_Checklist_Pack.zip", files))

    # manifest
    files_meta = {}
    for path, name in out:
        data = path.read_bytes()
        with zipfile.ZipFile(path) as z:
            names = z.namelist(); bad = z.testzip()
        files_meta[str(path.relative_to(ROOT))] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(names), "zip_integrity": "PASS" if bad is None else "FAIL"}
    manifest = {"batch": "009", "date": DATE, "stage": "prototype", "scope": "Batch 009: validation/commercialisation tracker, scoring material, data/API and AI-data licensing templates, DePIN ops, automation templates, localisation, agent experiment logs, build-once playbook, short-form hooks and audiobook release pack. Structural/ZIP/DB tests only; legal/privacy/security/customer/native gates outstanding.", "files": files_meta}
    (EVIDENCE / "batch-009-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Built Batch 009:", len(files_meta))
    for k, v in files_meta.items(): print(" ", k, v["bytes"], v["member_count"])


if __name__ == "__main__":
    main()
