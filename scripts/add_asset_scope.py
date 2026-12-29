"""Append the 2026-12-29 investment, property and entrepreneurial product scope.

This creates new commercial tool opportunities, not an investment recommendation.
The original source CSV is read only; existing IDs are never recycled.
"""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/source/Commercial_Portfolio_All_Entries.csv"
DEST = ROOT / "data/extensions/2026-12-29-asset-investment-property-business.csv"

# IDs are permanent. Prices are proposed product prices, not prices of assets,
# capital requirements, investment returns, cost forecasts or appraisals.
OPPORTUNITIES = [
    (743, "Bond and gilt cash-flow scenario calculator", "Fixed income", "5", "25", "Investors and finance learners", "Compare hypothetical coupon and principal cash flows using entered terms; no recommendations or live prices."),
    (744, "Shares and equities transaction ledger", "Listed equities", "5", "30", "Individual investors and researchers", "Record share purchases, sales, fees, quantities and corporate-action notes; reconcile units independently."),
    (745, "ETF, index and investment fund comparison worksheet", "Pooled funds", "5", "25", "Finance learners and researchers", "Compare user-entered fund charges, exposures, currencies and source dates without ranking investments."),
    (746, "Bond maturity ladder and reinvestment planner", "Fixed income", "8", "30", "Finance researchers", "Map hypothetical maturity dates and cash receipts; scenarios only, no yield or reinvestment guarantees."),
    (747, "Fixed-income duration and interest-rate sensitivity sandbox", "Fixed income", "10", "40", "Financial education and researchers", "Teach estimated price sensitivity for user-entered bond cash flows with explicit model limitations."),
    (748, "Cash savings and deposit interest scenario calculator", "Cash and deposits", "5", "15", "Households and financial learners", "Calculate hypothetical interest using user-entered rate, term and compounding; not a recommendation or provider comparison."),
    (749, "Investment income and distribution calendar", "Investment administration", "5", "25", "Income portfolio recordkeepers", "Record expected and received distributions, coupon dates and currencies; distinguish estimates from actual receipts."),
    (750, "Investment transaction evidence and cost-basis export", "Investment administration", "10", "50", "Investors and accountants", "Organise trade confirmations, quantities, fees and transaction history; no statutory tax calculation."),
    (751, "Pension contribution and retirement scenario explorer", "Retirement research", "5", "30", "Financial education and long-horizon researchers", "Use editable contributions and hypothetical growth assumptions; show uncertainty and exclude personalised retirement guidance."),
    (752, "Investment wrapper and account contribution register", "Investment administration", "5", "25", "Individuals and recordkeepers", "Track account contributions and user-entered limits and dates; do not assume statutory limits or eligibility."),
    (753, "Property acquisition and rental cash-flow scenario calculator", "Direct property", "10", "50", "Property researchers and small landlords", "Model entered purchase, setup, rent, mortgage cash payments, vacancy and operating costs; not an appraisal or purchase recommendation."),
    (754, "Mortgage amortisation and repayment scenario explorer", "Property finance", "5", "30", "Property researchers and financial learners", "Compare entered principal, rates and terms; no lender recommendations or affordability determination."),
    (755, "Rental void, operating cost and occupancy scenario planner", "Property operations", "10", "30", "Rental property administrators", "Model occupancy and expense scenarios using entered assumptions; not a rental return forecast."),
    (756, "Property refurbishment budget and staged cash tracker", "Property operations", "10", "50", "Property project owners and contractors", "Track quotes, planned and actual spending, contingencies and stage payment evidence; no technical or safety certification."),
    (757, "Property acquisition evidence and due-diligence checklist", "Property operations", "10", "35", "Property researchers", "Collect inspection, ownership, finance and document evidence; professional legal and technical checks remain necessary."),
    (758, "Startup unit economics and break-even scenario calculator", "Entrepreneurship", "10", "50", "Founders and small business owners", "Calculate contribution per unit and break-even units from editable assumptions; not a revenue forecast."),
    (759, "Startup launch budget and runway scenario worksheet", "Entrepreneurship", "10", "40", "Founders and small businesses", "Record actuals and user-entered monthly budget assumptions; show when scenario cash is exhausted."),
    (760, "Business acquisition and due-diligence evidence register", "Business ownership", "15", "75", "Entrepreneurs and business researchers", "Collect business acquisition evidence and unresolved assumptions; not legal guidance or due-diligence sign-off."),
    (761, "Founder equity and cap-table dilution scenario sandbox", "Business ownership", "10", "50", "Founders and financial learning teams", "Model hypothetical share counts and dilution using user-entered terms; no equity issuance or valuation advice."),
    (762, "Business valuation assumptions and sensitivity worksheet", "Business ownership", "15", "75", "Business researchers and founders", "Compare clearly labelled hypothetical valuation assumptions; not an appraisal, fairness opinion or purchase recommendation."),
    (763, "Franchise and licensing business scenario planner", "Business ownership", "10", "50", "Entrepreneurs and commercial researchers", "Model entered fees, royalties, operating expenses and unit sales; no franchise recommendation."),
    (764, "Precious metals and collectible asset inventory", "Physical wealth assets", "5", "30", "Collectors and asset recordkeepers", "Track descriptions, acquisition cost, condition, provenance and user-entered valuations; not an authenticity certificate."),
    (765, "Commodity and alternative asset exposure research register", "Alternative assets", "10", "40", "Finance learners and researchers", "Record exposure type, units, source dates and risk notes; no trading signals or financial execution."),
    (766, "Private equity and venture capital deal research register", "Private investments", "15", "60", "Entrepreneurs and investment researchers", "Organise deal assumptions, round terms, evidence and unresolved risks; no solicitation or investment recommendation."),
    (767, "Business model and monetisation experiment tracker", "Entrepreneurship", "10", "40", "Founders and product teams", "Capture hypotheses, pilots, measured conversion, unit economics, and decisions with evidence."),
]

BUSINESS = {"Entrepreneurship", "Business ownership"}
PROPERTY = {"Direct property", "Property finance", "Property operations"}

def build():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    assert len(rows) == 921
    out = []
    for i, (n, title, group, low, high, customers, scope) in enumerate(OPPORTUNITIES, 1):
        business = group in BUSINESS
        prop = group in PROPERTY
        row = {k: "" for k in fields}
        row.update({
            "Order": str(921+i), "Entry / product / service": title,
            "Record type": "Opportunity / component", "Opportunity ID or reference": f"OP-{n}",
            "Price low (£)": low, "Price high (£)": high, "Billing unit / model": "per toolkit / licence",
            "Development estimate": "1–5 days", "Launch estimate": "3–10 days after validation",
            "Adoption scenario after launch": "3–18 months (unvalidated scenario)",
            "Launch phase": "W1 Digital products",
            "Division / field": "Business technology",
            "Origin / canonical owner": "Passive Incomes — new original product",
            "Commercial status": "Not started", "Readiness / evidence": "New opportunity; readiness not established",
            "Target customers": customers,
            "Market segment": "Small business productivity" if business else "Professional administration" if prop else "Financial administration and research",
            "Market opportunity / scope": scope,
            "Pros / advantages": "Reusable recordkeeping or educational workflow; low-distribution-cost digital asset; user-editable assumptions",
            "Cons / risks": "Competitive free tools; limited demand evidence; incorrect or outdated inputs may mislead; professional validation where appropriate",
            "Competitive alternatives": "Spreadsheets, specialist research tools, administrative software and professional services; specific competitors not researched",
            "Market cap": "N/A — no listed equity",
            "Product-specific market size": "Not researched; see sizing inputs",
            "Market sizing input status": "Missing assumptions",
            "Sector evidence IDs": "",
            "First revenue route": "First purchase at launch",
            "Market validation action": "Interview intended users; compare existing alternatives; test accuracy and usability against independent examples; validate willingness to pay",
            "Next action": "Specify narrow product; define evidence and limitations; build and test a blank-input prototype",
            "Release gate / requirements": "Functional accuracy; rights and privacy; no personalised financial or legal advice; customer and delivery validation; professional/regulatory checks if applicable",
            "Source entry ID": f"SRC-EXT-20261229-{i:03}",
            "Original discussion / provenance": "2026-12-29 user-directed expansion: investments, bonds, shares/equities, property, business and entrepreneurship",
            "Trace resolution": "New granular opportunity",
        })
        out.append(row)
    DEST.parent.mkdir(exist_ok=True)
    with DEST.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)
    print(f"{len(out)} new opportunity records: OP-{OPPORTUNITIES[0][0]}–OP-{OPPORTUNITIES[-1][0]}")

if __name__ == "__main__":
    build()
