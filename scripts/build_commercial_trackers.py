#!/usr/bin/env python3
"""Build commercial validation CSV + readiness workbook from catalogue/registry."""
from __future__ import annotations
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "passive-incomes-catalog.csv"
OUT_CSV = ROOT / "data" / "commercial-validation-tracker.csv"
OUT_XLSX = ROOT / "data" / "commercial-readiness-tracker.xlsx"
FIELDS = ["opportunity_id","opportunity","division","build_status","artifact_url","price_low_gbp","price_high_gbp","billing_model","target_customers","cheapest_validation_test","test_cost_estimate_gbp","test_hours_estimate","validation_stage","conversations_count","pre_orders_or_deposits","loi_count","sales_count","total_revenue_gbp","evidence_links","buyer_reach_1_5","willingness_to_pay_1_5","delivery_speed_1_5","compliance_risk_1_5","delivery_cost_1_5","readiness_score","decision","owner","next_action","last_reviewed","notes"]
STAGE = {"prototype": "Artifact built — validation not started", "spec": "Spec drafted — validation not started", "idea": "Untested / idea"}
TEST = {
    "prototype": "Demo prototype to 10 target buyers; ask for pre-order/deposit or paid pilot; log exact evidence.",
    "spec": "Interview 10 target buyers about current spend; test LOI or deposit before building.",
    "idea": "20 outreach messages + 10 buyer conversations; offer landing page/pre-order before building.",
}
def main():
    rows = list(csv.DictReader(CAT.open(encoding="utf-8-sig", newline="")))
    out = []
    for r in rows:
        st = r.get("Build status", "idea").strip() or "idea"
        oid = r.get("Opportunity ID or reference", "")
        out.append({
            "opportunity_id": oid, "opportunity": r.get("Entry / product / service", ""), "division": r.get("Division / field", ""),
            "build_status": st, "artifact_url": r.get("Artifact or app URL", ""), "price_low_gbp": r.get("Price low (£)", ""), "price_high_gbp": r.get("Price high (£)", ""),
            "billing_model": r.get("Billing unit / model", ""), "target_customers": r.get("Target customers", ""),
            "cheapest_validation_test": TEST.get(st, TEST["idea"]), "test_cost_estimate_gbp": "0-50", "test_hours_estimate": "4-10",
            "validation_stage": STAGE.get(st, "Untested / idea"), "conversations_count": "0", "pre_orders_or_deposits": "0", "loi_count": "0", "sales_count": "0", "total_revenue_gbp": "0",
            "evidence_links": "", "buyer_reach_1_5": "", "willingness_to_pay_1_5": "", "delivery_speed_1_5": "", "compliance_risk_1_5": "", "delivery_cost_1_5": "",
            "readiness_score": "", "decision": "", "owner": "", "next_action": r.get("Market validation action", "") or r.get("Next action", ""), "last_reviewed": "",
            "notes": "Evidence placeholders only — replace with actual observations; never fabricate."
        })
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(out)
    write_xlsx(out)
    print(f"wrote {OUT_CSV.relative_to(ROOT)} ({len(out)} rows) and {OUT_XLSX.relative_to(ROOT)}")

def write_xlsx(rows):
    try:
        sys.path.insert(0, str(ROOT.parent / "pylib"))
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
        from datetime import datetime
    except Exception as e:
        print("openpyxl unavailable; skipped xlsx:", e); return
    wb = Workbook(); ws = wb.active; ws.title = "Validation Tracker"
    ws.append(FIELDS)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78"); c.alignment = Alignment(wrap_text=True, vertical="top")
    hdr = {name: i + 1 for i, name in enumerate(FIELDS)}
    for r in rows:
        d = [r.get(f, "") for f in FIELDS]
        ws.append(d)
    # score formula in readiness_score col
    scol = hdr["readiness_score"]
    for row in range(2, len(rows) + 2):
        cols = [get_column_letter(hdr[k]) for k in ("buyer_reach_1_5","willingness_to_pay_1_5","delivery_speed_1_5","compliance_risk_1_5","delivery_cost_1_5")]
        b, w, s, risk, cost = cols
        ws.cell(row=row, column=scol).value = f'=IF(COUNT({b}{row}:{w}{row})<2,"",IF(COUNT({b}{row}:{cost}{row})=5,{b}{row}*2+{w}{row}*3+{s}{row}-{risk}{row}*2-{cost}{row},""))'
    ws.freeze_panes = "C2"; ws.auto_filter.ref = f"A1:{get_column_letter(len(FIELDS))}{len(rows)+1}"
    widths = {"opportunity_id": 12, "opportunity": 38, "division": 20, "build_status": 12, "artifact_url": 40, "target_customers": 32, "cheapest_validation_test": 40, "validation_stage": 26, "next_action": 40, "notes": 38, "billing_model": 14}
    for f, w in widths.items(): ws.column_dimensions[get_column_letter(hdr[f])].width = w
    ws2 = wb.create_sheet("Evidence Log")
    ws2.append(["date","opportunity_id","evidence_type","contact_or_source","description","exact_outcome","amount_gbp","evidence_link","next_step"])
    ws3 = wb.create_sheet("Scorecard")
    ws3["A1"] = "Commercial readiness scorecard (heuristic — not market proof)"; ws3["A1"].font = Font(bold=True, size=14)
    ws3["A3"] = "Formula"; ws3["B3"] = "Buyer reach × 2 + Willingness-to-pay × 3 + Delivery speed − Compliance risk × 2 − Delivery cost"
    ws3["A5"] = "Input"; ws3["B5"] = "Score (1–5)"; ws3["C5"] = "Notes"
    for i, label in enumerate(["Buyer reach","Willingness-to-pay (paid evidence)","Delivery speed","Compliance risk (5 = highest risk)","Delivery cost (5 = highest cost)"], start=6):
        ws3.cell(row=i, column=1, value=label); ws3.cell(row=i, column=3, value="")
    ws3["A11"] = "Readiness score"; ws3["B11"] = "=IF(COUNT(B6:B10)=5,B6*2+B7*3+B8-B9*2-B10,\"\")"
    for c in ("A5","B5","C5","A11"): ws3[c].font = Font(bold=True)
    ws3["A13"] = "Interpretation guide: below 8 park; 8–19 validate; 20+ only with real conversations/pre-orders/LOIs/sales evidence."
    ws3["A14"] = "Never fabricate evidence. Scores are heuristics; see commercial/validation-system/README.md."
    ws3.column_dimensions["A"].width = 40; ws3.column_dimensions["B"].width = 18; ws3.column_dimensions["C"].width = 50
    ws4 = wb.create_sheet("Decision Rules")
    ws4.append(["Rule","Default"])
    for a, b in [
        ("Sprint length","14 days"),("Outreach messages","20"),("Buyer conversations","10"),("Continue if","At least 1 real paid commitment or signed LOI with repeated willingness-to-pay evidence"),
        ("Fix/park if","Positive conversations but no paid commitment, or unresolved delivery/compliance blocker"),
        ("Kill if","15+ genuine buyer conversations with no paid signal, price below delivery cost, or legal/ethical blocker"),
        ("Released status","Requires real customer evidence, support/delivery checks and required legal/compliance review"),
        ("Evidence integrity","Never fabricate sales, testimonials, tests, customers or market data"),
        ("Disclaimer","Not legal, tax or financial advice"),
    ]: ws4.append([a, b])
    ws4.column_dimensions["A"].width = 22; ws4.column_dimensions["B"].width = 95
    for sheet in wb.worksheets:
        for c in sheet[1]:
            if sheet.title in ("Decision Rules",):
                c.font = Font(bold=True)
    wb.properties.creator = "jayprophit/passive-incomes"; wb.properties.title = "Commercial readiness tracker"; wb.properties.created = datetime(2026, 12, 29); wb.properties.modified = datetime(2026, 12, 29)
    wb.save(OUT_XLSX)

if __name__ == "__main__":
    main()
