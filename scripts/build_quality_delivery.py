#!/usr/bin/env python3
"""Create versioned distribution editions from exact, unchanged spreadsheet bytes.
No workbook authoring, native spreadsheet execution, customer data or actual sale.
"""
from __future__ import annotations
import csv,hashlib,json,zipfile,io
from pathlib import Path
from build_batch004 import archive,ROOT
def sheet(inputs,expected):return {"inputs":inputs,"expected":expected}
EXAMPLES={
"OP-001":{"Timesheet":sheet({"B10":"2026-12-01","C10":"DEMO-01","D10":"08:00","E10":"17:00","F10":30,"G10":16,"H10":1.5,"I10":24,"B11":"2026-12-02","C11":"DEMO-02","D11":"20:00","E11":"02:00","F11":30,"G11":16,"H11":0,"I11":24},{"J10":8.5,"K10":7,"L10":148,"M10":"OK","J11":5.5,"K11":5.5,"L11":88,"M11":"OK","C5":236,"F5":14,"I5":0})},
"OP-002":{"Cash ledger":sheet({"B10":"2026-12-01","C10":"Service","D10":"DEMO-IN","E10":"Income","F10":200,"B11":"2026-12-02","C11":"Supplies","D11":"DEMO-OUT","E11":"Expense","F11":45},{"G10":200,"H10":0,"I10":200,"J10":"OK","G11":0,"H11":45,"I11":-45,"J11":"OK","C5":200,"E5":45,"G5":155,"I5":0})},
"OP-003":{"Invoice register":sheet({"C6":"2026-12-10","B10":"DEMO-I1","C10":"Example client A","D10":"2026-12-01","E10":"2026-12-05","F10":120,"G10":20,"B11":"DEMO-I2","C11":"Example client B","D11":"2026-12-01","E11":"2026-12-15","F11":80,"G11":80},{"H10":100,"J10":"Overdue","H11":0,"J11":"Paid","C5":200,"E5":100,"G5":100,"I5":0}),
"Invoice draft":sheet({"B10":"Example service","C10":2,"D10":15},{"E10":30,"F10":"OK"})},
"OP-004":{"Forecast":sheet({"C5":1000,"C6":"2026-12-01","C10":500,"D10":300,"E10":400,"F10":250},{"G10":200,"H10":1200,"I10":"OK","J10":150,"F5":"","I5":""})},
"OP-008":{"Job register":sheet({"C5":"2026-12-10","F5":7,"B10":"DEMO-J1","C10":"Example customer","D10":"Example site","E10":"Administrative review","F10":"Reviewer","G10":"2026-12-01","H10":"2026-12-12","I10":"Planned","J10":250},{"L10":"OK","M10":"Due soon","I5":250,"L5":0}),
"Action register":sheet({"C5":"2026-12-10","F5":7,"B10":"DEMO-A1","C10":"DEMO-J1","D10":"Review example record","E10":"Reviewer","F10":"2026-12-08","G10":"Open","H10":"Synthetic only"},{"I10":"OK","J10":"Linked","K10":"Overdue","I5":1})},
"OP-101":{"Mileage":sheet({"C5":0.4,"B10":"DEMO-T1","C10":"2026-12-01","D10":"DEMO-V1","E10":"Example journey","F10":"Business","G10":1000,"H10":1030,"B11":"DEMO-T2","C11":"2026-12-02","D11":"DEMO-V1","E11":"Example personal trip","F11":"Personal","G11":1030,"H11":1050},{"I10":30,"J10":30,"K10":12,"L10":"OK","I11":20,"J11":0,"K11":0,"L11":"OK","F5":30,"I5":12,"L5":0}),
"Vehicle costs":sheet({"B10":"DEMO-E1","C10":"2026-12-01","D10":"DEMO-V1","E10":"Fuel","F10":"Example supplier","G10":30,"H10":45,"B11":"DEMO-E2","C11":"2026-12-02","D11":"DEMO-V1","E11":"Parking","F11":"Example parking","H11":5},{"I10":1.5,"J10":45,"K10":"OK","J11":0,"K11":"OK","C5":50,"F5":45,"I5":0})},
"OP-103":{"Training register":sheet({"C5":"2026-12-10","F5":7,"B10":"DEMO-R1","C10":"DEMO-P1","D10":"Example course","F10":"2026-11-01","G10":"Dated","H10":"2026-12-08","I10":"Not checked","J10":"Review record"},{"K10":"OK","L10":"Overdue","M10":"Evidence to check","I5":1,"L5":1})},
"OP-104":{"Asset register":sheet({"C5":"2026-12-10","F5":7,"B10":"DEMO-A1","C10":"Example equipment","D10":"Tool","E10":"Example custodian","F10":"Example store","G10":"2026-12-01","H10":100,"I10":"2026-12-08","J10":"Active","B11":"DEMO-A2","C11":"Retired item","G11":"2026-12-01","H11":50,"J11":"Retired"},{"L10":"OK","M10":"Overdue","L11":"OK","M11":"Closed","I5":100,"L5":1})}
}
NOTES={
"OP-001":"Gross pay is not net pay, payroll or tax. Equal start/end is zero. Enter a real date and time, not text; verify overtime rules against your own agreement.",
"OP-002":"Enter actual cash once. Income/expenditure is not taxable profit or accrual accounting.",
"OP-003":"This is a draft and register, not a qualified statutory invoice. Verify applicable requirements before issuing. Overdue status uses the as-of date.",
"OP-004":"Opening cash and recognised income are separate inputs. The year-end outputs remain blank until the twelve-month record is complete.",
"OP-008":"Record and review job/action evidence. This is not safety planning, site authorisation or regulatory certification.",
"OP-101":"The chosen mileage rate is arbitrary for this example; actual spend and mileage estimates cannot be added as if independent costs. No tax claim.",
"OP-103":"An expiry date and evidence marker do not prove competence, licence authenticity or authorisation to work.",
"OP-104":"Purchase cost is not current value; service reminders do not establish equipment safety or inspection compliance.",
"OP-010":"Use the four workbooks separately. Do not add recorded invoice totals to cash receipts again; record each event once. No integrated accounting system.",
"OP-011":"Use the five workbooks separately and keep consistent job/person/vehicle/asset labels. No automatic integration, safety or competency certification."
}
BUNDLES={"OP-010":["OP-001","OP-002","OP-003","OP-004"],"OP-011":["OP-001","OP-008","OP-101","OP-103","OP-104"]}
def read_registry():
    with (ROOT/"registry/built-products.csv").open(encoding="utf-8-sig",newline="") as f:return {r["Item ID"]:r for r in csv.DictReader(f)}
def artifact(row):
    prefix="https://github.com/jayprophit/passive-incomes/blob/main/"
    if not row["Artifact or app URL"].startswith(prefix):raise ValueError("Not a local artifact")
    rel=row["Artifact or app URL"][len(prefix):];p=(ROOT/rel).resolve()
    if not p.is_relative_to(ROOT/"products"/row["Item ID"]):raise ValueError("Unexpected product path")
    return p
def sha(b):return hashlib.sha256(b).hexdigest()
def guide(oid,children,registry):
    lines=[f"# {registry[oid]['Opportunity']} — delivery edition 0.2","","This distribution edition preserves the original workbook bytes. All demo labels and inputs are synthetic. It adds a copy of the licence, worked examples and a repeatable first-use check; no business data, customer transaction or workbook modification.","","## First use","","1. Extract to a private local folder and make a working copy of each workbook.","2. Open the indicated worksheet. Enter only the listed input cells; dates and times must be genuine spreadsheet dates/times. Never overwrite formulas.","3. Compare the listed formula cells against the expected values. A blank expected result means the worksheet should display blank, not zero.","4. If any outputs differ, retain the observation and check the target spreadsheet application, input type and formula settings before relying on the file.","5. Remove the synthetic records from your working copy before entering actual data. Keep sensitive data outside public repositories.",""]
    for child in children:
        lines.extend([f"## {child} — {registry[child]['Opportunity']}","","Workbook: `"+artifact(registry[child]).name+"`","",NOTES[child],""])
        for name,data in EXAMPLES[child].items():
            lines.extend([f"### {name}","","Enter these cells in a clean copy:", "", "| Cell | Value |","|---|---|"])
            lines.extend(f"| {k} | {v} |" for k,v in data["inputs"].items())
            lines.extend(["","Compare these results (independently calculated example expectations; native Excel acceptance outstanding):","","| Cell | Expected |","|---|---|"])
            lines.extend(f"| {k} | {v if v!='' else '(blank)'} |" for k,v in data["expected"].items());lines.append("")
    lines.extend(["## Boundaries","",NOTES[oid],"The original workbook has its own previous validation evidence. These synthetic examples are a separate manual acceptance procedure, not a claim that native Excel, customer suitability or commercial delivery passed.","","Licence: LICENSE.txt (full repository MIT licence). The public original remains available.",""])
    return "\n".join(lines)
def build():
    registry=read_registry();license=(ROOT/"LICENSE").read_bytes();out={}
    for oid in sorted(set(EXAMPLES)|set(BUNDLES)):
        children=BUNDLES.get(oid,[oid]);p=artifact(registry[oid]);files={"LICENSE.txt":license,"START_HERE.md":guide(oid,children,registry),"examples.json":json.dumps({x:EXAMPLES[x] for x in children},indent=2)+"\n"}
        components={}
        for child in children:
            t=artifact(registry[child]);b=t.read_bytes();files[t.name]=b;components[t.name]={"path":str(t.relative_to(ROOT)),"sha256":sha(b),"bytes":len(b)}
        if oid in BUNDLES:
            with zipfile.ZipFile(p) as z:
                assert all(z.read(n)==files[n] for n in components),"Original bundle component drift"
        data=archive(files);target=ROOT/"products"/oid/"delivery"/f"{oid}_Delivery_Edition_v0.2.zip";target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        out[oid]={"path":str(target.relative_to(ROOT)),"sha256":sha(data),"bytes":len(data),"original_artifact":str(p.relative_to(ROOT)),"original_sha256":sha(p.read_bytes()),"components":components,"scope":"Versioned packaging and worked examples only; original workbook bytes unchanged."}
    target=ROOT/"products/evidence/batch-006-delivery-editions.json"
    target.write_text(json.dumps({"batch":"006","date":"2026-12-29","edition_count":len(out),"editions":out,"commercial_status":"prototype; no native Excel or actual commercial delivery assertion"},indent=2)+"\n")
    print(f"PASS: {len(out)} versioned delivery editions; {len(EXAMPLES)} unique original workbooks retained")
if __name__=="__main__":build()
