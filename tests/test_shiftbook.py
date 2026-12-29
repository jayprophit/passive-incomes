"""Check the contractor's portable file, calculation engine, package outputs and actual SQLite service."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from http.client import HTTPConnection
from io import StringIO
from pathlib import Path
from threading import Thread
import csv
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/"products/OP-190/app"
sys.path[:0] = [str(APP), str(ROOT/"scripts")]
import ledger
import reports
import build_shiftbook
from server import create
from audit_product_quality import screen_archive


def sample():
    return json.loads((APP/"example.json").read_text())


class PayTests(unittest.TestCase):
    def test_new_year_night_break_and_planned_exclusion(self):
        rows = ledger.validate(sample())
        self.assertEqual(ledger.totals(rows), dict(worked=2, minutes=1230, ot=270, gross=38250,
                                                   planned=1, forecast=18700, miles10=239, fuel=3200))
        self.assertEqual(rows[0]["gross"], 23850)
        self.assertEqual(rows[0]["ot"], 210)
        self.assertEqual(rows[1]["gross"], 14400)

    def test_round_gross_once_including_half_pence(self):
        for rate in (1, 30, 1675, 1983, 999999):
            for minutes in (1, 59, 60, 480, 481, 690, 1439):
                for factor in (100, 125, 150, 200, 500):
                    base = Decimal(rate) * min(480, minutes)
                    extra = Decimal(rate) * max(0, minutes-480) * factor / 100
                    expected = ((base+extra)/60).quantize(Decimal(1), rounding=ROUND_HALF_UP)
                    self.assertEqual(ledger.pay(rate, minutes, 480, factor), expected)

    def test_invalid_entries_and_documents(self):
        for field, value in (("id",""), ("date","2026-02-29"), ("date","2027-13-04"),
                             ("rate",0), ("rate", True), ("rate",1.1), ("after",17), ("after",-1),
                             ("breakMin",720), ("end","19:00"), ("start","24:00"), ("site"," "),
                             ("site","x\ny"), ("kind","unknown"), ("state","paid"), ("miles10",-1),
                             ("fuel",-1), ("factor",501), ("unexpected",0)):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                d = sample()
                d["shifts"][0][field] = value
                ledger.validate(d)
        for doc in (None, {}, {"version": True, "shifts":[]}, {"version":1,"shifts":[None]*3001}):
            with self.assertRaises(ValueError):
                ledger.validate(doc)
        with self.assertRaises(ValueError):
            ledger.decode(b"x"*(ledger.MAX_BYTES+1))

    def test_overlapping_midnight_and_back_to_back(self):
        d = sample()
        d["shifts"][1]["start"] = "06:59"
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            ledger.validate(d)
        d["shifts"][1]["start"] = "07:00"
        self.assertEqual(len(ledger.validate(d)), 3)
        d["shifts"][1]["id"] = d["shifts"][0]["id"]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            ledger.validate(d)

    def test_period_boundaries_and_leap_day(self):
        for day, unit, expected in [
            ("2027-01-01", "week", "2026-12-28"), ("2024-02-29", "month", "2024-02-01"),
            ("2026-03-31", "quarter", "2026-01-01"), ("2026-04-01", "quarter", "2026-04-01"),
            ("2026-04-30", "four", "2026-01-01"), ("2026-05-01", "four", "2026-05-01"),
            ("2026-08-31", "four", "2026-05-01"), ("2026-09-01", "four", "2026-09-01"),
            ("2027-12-31", "year", "2027-01-01")]:
            self.assertEqual(ledger.period(date.fromisoformat(day), unit), expected)

    def test_all_13_reports_with_known_answers(self):
        rows = ledger.validate(sample())
        cases = {176:(0,"change_gbp","26.50"),177:(0,"finish","05:00"),178:(1,"planned_gbp","187.00"),
                 179:(1,"paid_min","690"),180:(0,"premium_gbp","31.50"),181:(0,"gross_gbp","382.50"),
                 182:(1,"month_starting","2027-01-01"),183:(0,"quarter_starting","2026-10-01"),
                 184:(0,"four_starting","2026-09-01"),185:(0,"year_starting","2026-01-01"),
                 188:(1,"cumulative_miles","23.9"),189:(0,"cumulative_fuel_gbp","32.00"),
                 197:(0,"gap_since_previous_min","3600")}
        self.assertEqual(set(reports.REPORTS), set(cases))
        for code, (row, col, answer) in cases.items():
            with self.subTest(code=code):
                header, *table = list(reports.output(code, rows, 2000))
                self.assertEqual(str(table[row][header.index(col)]), answer)
        self.assertEqual(len(list(reports.output(189, rows))), 2)
        self.assertEqual(len(list(reports.output(177, rows))), 7)
        for code in range(181, 186):
            _, *table = list(reports.output(code, rows))
            self.assertEqual(sum(Decimal(r[4]) for r in table), Decimal("382.50"))
            self.assertEqual(sum(Decimal(r[6]) for r in table), Decimal("187.00"))

    def test_csv_labels_and_empty_reports(self):
        for s in ("=test", "+5", "-7", "@first", "  =1+2", "＋2"):
            self.assertEqual(reports.quote(s), "'"+s)
        for code in reports.REPORTS:
            self.assertEqual(len(list(reports.output(code, [], 1000))), 1)

    def test_browser_engine_matches_python_reports(self):
        # Run the actual pure functions from the shipped HTML in Node, without a fake browser.
        html = (APP/"Shiftbook.html").read_text()
        code = html[html.index("const pad="):html.index("const key=document")]
        code += html[html.index("const requireValue="):html.index("async function request(")]
        code += html[html.index("function csvCell("):html.index("$('export').onclick")]
        code += """
const source=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const rows=validate(source);
const out={};for(const number of [176,177,178,179,180,181,182,183,184,185,188,189,197]){
  out[number]=report(number,rows,2000).map(row=>row.map(String));
}
for(const entry of [{date:'2027-02-29'},{start:'19:61'},{breakMin:720},{factor:50},{rate:0},{after:7}]){
  let invalid=false;
  try{calculate({...source.shifts[0],...entry})}catch{invalid=true}
  if(!invalid)throw Error('bad input accepted');
}
if(!csvCell(' =2+2').startsWith('"\\''))throw Error('CSV');
process.stdout.write(JSON.stringify(out));
"""
        p = subprocess.run(["node","-e",code], input=json.dumps(sample()), text=True, capture_output=True, timeout=15)
        self.assertEqual(p.returncode, 0, p.stderr)
        results = json.loads(p.stdout)
        for n in reports.REPORTS:
            expected = [list(map(str,r)) for r in reports.output(n, ledger.validate(sample()), 2000)]
            self.assertEqual(results[str(n)], expected, n)

    def test_zip_identity_and_extracted_commands(self):
        build_shiftbook.build(check=True)
        files = json.loads(build_shiftbook.MANIFEST.read_text())["files"]
        self.assertEqual(len(files), 14)
        for name in files:
            n = int(Path(name).parent.name[3:])
            with self.subTest(code=n), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(screen_archive((ROOT/name).read_bytes(), ".zip")["blockers"], [])
                with zipfile.ZipFile(ROOT/name) as z:
                    self.assertEqual(z.read("LICENSE.txt"), (ROOT/"LICENSE").read_bytes())
                    z.extractall(tmp)
                if n == 190:
                    self.assertEqual((Path(tmp)/"Shiftbook.html").read_bytes(), (APP/"Shiftbook.html").read_bytes())
                    continue
                cmd = [sys.executable,"report.py","example.json"]
                if n == 176:
                    cmd += ["--rate","20"]
                result = subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=10)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(result.stdout,(Path(tmp)/"expected.csv").read_text())
                self.assertTrue(list(csv.DictReader(StringIO(result.stdout))))
                if n == 176:
                    bad = subprocess.run(cmd[:-1]+["NaN"],cwd=tmp,capture_output=True,timeout=10)
                    self.assertNotEqual(bad.returncode,0)


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name)/"test.sqlite3"
        self.server = create(self.db)
        thread = Thread(target=lambda:self.server.serve_forever(poll_interval=0.02), daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method="GET", body=None, route="/api/book", **headers):
        conn = HTTPConnection(self.server.host, timeout=5)
        try:
            hdr = {"X-Shiftbook-Key":self.server.key, "Origin":"http://"+self.server.host,
                   "Content-Type":"application/json","If-Match":"0",**headers}
            conn.request(method,route,body,hdr)
            r = conn.getresponse()
            data = r.read()
            return r.status, json.loads(data) if route=="/api/book" else data
        finally:
            conn.close()

    def test_local_service_and_disk_persistence(self):
        status, html = self.call(route="/")
        self.assertEqual(status,200)
        self.assertIn(self.server.key.encode(),html)
        self.assertEqual(self.call()[1]["book"]["shifts"],[])
        status, response = self.call("PUT",json.dumps(sample()))
        self.assertEqual((status,response["revision"],response["totals"]["gross"]), (200,1,38250))
        self.assertEqual(self.call()[1]["book"],sample())
        from server import read
        with create(self.db) as reopened:
            self.assertNotEqual(self.server.key,reopened.key)
            rev, raw = read(reopened.db)
            self.assertEqual((rev,json.loads(raw)),(1,sample()))

    def test_invalid_write_and_stale_revision_preserve_data(self):
        raw = json.dumps(sample())
        self.assertEqual(self.call("PUT",raw)[0],200)
        for bad in (b"null",b"{}",b"not-json",b"\xff"):
            self.assertEqual(self.call("PUT",bad,**{"If-Match":"1"})[0],400)
        self.assertEqual(self.call("PUT",'{"version":1,"shifts":[]}')[0],409)
        self.assertEqual(self.call()[1]["book"],sample())

    def test_require_origin_host_and_session(self):
        for header in ({"Origin":"https://example.org"},{"Host":"invalid.example"},{"X-Shiftbook-Key":""}):
            self.assertEqual(self.call("PUT",json.dumps(sample()),**header)[0],403)
        self.assertEqual(self.call(**{"X-Shiftbook-Key":"invalid"})[0],403)
        self.assertEqual(self.call("PUT",b"{}",**{"Content-Type":"text/plain"})[0],400)
        self.assertEqual(self.call("PUT",b"{}",**{"Content-Length":str(ledger.MAX_BYTES+1)})[0],413)
        self.assertEqual(self.call()[1]["revision"],0)

    def test_two_writers_only_one_can_commit(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _:self.call("PUT",json.dumps(sample()))[0],range(2)))
        self.assertEqual(sorted(results),[200,409])
        self.assertEqual(self.call()[1]["revision"],1)
