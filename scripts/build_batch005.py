#!/usr/bin/env python3
"""Complete prototype coverage for the 53 append-only commercial opportunities.
Original offline scenario tools and cross-linked editable record systems only.
No orders, messages, live investment, payment, third-party content or external requests.
"""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from build_batch004 import ROOT,archive,md,js,csvtext,calculator,case,K,RECORDS_VALIDATOR
PACKAGES={}
def add(oid,name,description,files):
    assert oid not in PACKAGES and "README.md" in files
    PACKAGES[oid]=(name,description,{**files,"LICENSE.txt":(ROOT/"LICENSE").read_text()})
def calc(oid,name,title,desc,fields,outputs,body,cases,limit):
    add(oid,name,desc,calculator(title,desc,fields,outputs,K+body,cases,limit))
FIN="Illustrative user-supplied assumptions only; no live market data, financial recommendation, transaction, tax calculation, or forecast."
calc("OP-745","Fund_Fee_Comparison","Fund fee comparison","Compare fee-only effects on two hypothetical constant-return scenarios.",[("start","Starting amount (£)",10000),("gross","Hypothetical annual gross return (%)",5),("feeA","Annual fee A (%)",0.2),("feeB","Annual fee B (%)",0.8),("years","Years",10)],[("a","Illustrative value A (£)"),("b","Illustrative value B (£)"),("difference","A less B (£)")],
"function calculate(d){finite(d);if(d.start<0||d.gross<=-100||d.gross>100||d.feeA<0||d.feeA>100||d.feeB<0||d.feeB>100||!Number.isInteger(d.years)||d.years<0||d.years>100)throw Error('Invalid scenario');let a=d.start*((1+d.gross/100)*(1-d.feeA/100))**d.years,b=d.start*((1+d.gross/100)*(1-d.feeB/100))**d.years;return {a,b,difference:a-b}}",[case(dict(start=100,gross=0,feeA=0,feeB=10,years=1),dict(a=100,b=90,difference=10)),case(dict(start=100,gross=5,feeA=0,feeB=0,years=2),dict(a=110.25,b=110.25,difference=0)),case(dict(start=-1,gross=0,feeA=0,feeB=0,years=1),error=True)],FIN+" Model assumes annual fees applied after gross return; excludes timing, spreads, tracking difference, taxes and fund characteristics. Compare actual fund documents separately.")
calc("OP-747","Fixed_Income_Sensitivity","Duration sensitivity","Explore the linear price sensitivity implied by user-supplied modified duration and yield change.",[("value","Starting hypothetical value (£)",1000),("duration","Modified duration (years)",5),("shift","Yield shift (percentage points)",1)],[("changePct","Approximate change (%)"),("change","Approximate change (£)"),("scenario","Linear illustrative value (£)")],
"function calculate(d){finite(d);if(d.value<0||d.duration<0||d.duration>100||Math.abs(d.shift)>10)throw Error('Invalid approximation inputs');let changePct=-d.duration*d.shift,change=d.value*changePct/100;if(d.value+change<0)throw Error('Linear approximation outside usable range');return {changePct,change,scenario:d.value+change}}",[case(dict(value=1000,duration=5,shift=1),dict(changePct=-5,change=-50,scenario=950)),case(dict(value=1000,duration=5,shift=-1),dict(changePct=5,change=50,scenario=1050)),case(dict(value=1000,duration=100,shift=5),error=True)],FIN+" First-order approximation only; not a pricing engine. Does not capture convexity, changing duration, credit, liquidity, coupons or large shocks.")
calc("OP-751","Retirement_Savings_Scenario","Retirement contribution scenario","Explore a hypothetical savings balance, two monthly contribution sources and inflation-adjusted value.",[("start","Starting balance (£)",2000),("personal","Personal contribution per month (£)",100),("other","Other contribution per month (£)",50),("returnRate","Nominal annual growth assumption (%)",4),("inflation","Annual inflation assumption (%)",2),("months","Months",240)],[("contributions","Total starting balance and contributions (£)"),("nominal","Illustrative nominal balance (£)"),("real","Illustrative value at start-date purchasing power (£)")],
"function calculate(d){finite(d);if(Math.min(d.start,d.personal,d.other)<0||d.returnRate<=-100||d.returnRate>100||d.inflation<=-100||d.inflation>100||!Number.isInteger(d.months)||d.months<0||d.months>1200)throw Error('Invalid scenario');let nominal=d.start,monthly=(1+d.returnRate/100)**(1/12)-1;for(let i=0;i<d.months;i++)nominal=nominal*(1+monthly)+d.personal+d.other;let real=nominal/((1+d.inflation/100)**(d.months/12));if(!Number.isFinite(nominal)||!Number.isFinite(real))throw Error('Numeric limit');return {contributions:d.start+(d.personal+d.other)*d.months,nominal,real}}",[case(dict(start=100,personal=10,other=5,returnRate=0,inflation=0,months=12),dict(contributions=280,nominal=280,real=280)),case(dict(start=100,personal=0,other=0,returnRate=0,inflation=10,months=12),dict(contributions=100,nominal=100,real=100/1.1)),case(dict(start=100,personal=-1,other=0,returnRate=0,inflation=0,months=12),error=True)],FIN+" No pension eligibility, relief, withdrawal or benefits rules are modelled. Growth and inflation are held constant.")
calc("OP-755","Rental_Occupancy_Scenario","Rental occupancy and voids","Compare gross rent and cash expenses under a hypothetical occupancy rate.",[("rent","Monthly rent at full occupancy (£)",1000),("occupancy","Occupancy (%)",90),("monthlyFixed","Monthly fixed operating cash costs (£)",250),("monthlyOccupied","Monthly occupied-only cash costs (£)",50),("annualOther","Other annual costs (£)",600)],[("occupied","Illustrative occupied months"),("gross","Annual gross rental cash (£)"),("costs","Annual included cash costs (£)"),("net","Annual cash before omitted costs and tax (£)")],
"function calculate(d){finite(d);if(Object.values(d).some(x=>x<0)||d.occupancy>100)throw Error('Invalid inputs');let occupied=12*d.occupancy/100,gross=occupied*d.rent,costs=12*d.monthlyFixed+occupied*d.monthlyOccupied+d.annualOther;return {occupied,gross,costs,net:gross-costs}}",[case(dict(rent=1000,occupancy=50,monthlyFixed=100,monthlyOccupied=50,annualOther=100),dict(occupied=6,gross=6000,costs=1600,net=4400)),case(dict(rent=1000,occupancy=0,monthlyFixed=100,monthlyOccupied=50,annualOther=0),dict(occupied=0,gross=0,costs=1200,net=-1200)),case(dict(rent=10,occupancy=120,monthlyFixed=0,monthlyOccupied=0,annualOther=0),error=True)],FIN+" Excludes any costs not entered, including financing, major works and obligations. Does not determine legal compliance or achievable rent.")
calc("OP-761","Founder_Equity_Dilution","Founder equity dilution scenario","Explore simple illustrative ownership changes from a hypothetical new share issue.",[("existing","Existing shares",1000),("founder","Shares held by one founder",700),("newShares","New shares issued",250)],[("total","Total shares after issue"),("before","Founder before (%)"),("after","Founder after (%)"),("change","Change (percentage points)")],
"function calculate(d){finite(d);if(!Object.values(d).every(Number.isSafeInteger)||d.existing<=0||d.founder<0||d.founder>d.existing||d.newShares<0||!Number.isSafeInteger(d.existing+d.newShares))throw Error('Invalid share counts');let total=d.existing+d.newShares,before=100*d.founder/d.existing,after=100*d.founder/total;return {total,before,after,change:after-before}}",[case(dict(existing=1000,founder=700,newShares=250),dict(total=1250,before=70,after=56,change=-14)),case(dict(existing=4,founder=4,newShares=0),dict(total=4,before=100,after=100,change=0)),case(dict(existing=100,founder=110,newShares=0),error=True)],FIN+" One ordinary-share class only; ignores option pools, preferences, financing terms and legal documents.")
calc("OP-762","Business_Valuation_Sensitivity","Business valuation assumptions","Evaluate illustrative enterprise value ranges from user-entered annual adjusted earnings and hypothetical multiples.",[("earnings","Annual adjusted earnings (£)",20000),("low","Lower assumed multiple",2),("high","Upper assumed multiple",4),("cash","Illustrative surplus cash (£)",5000),("debt","Illustrative debt (£)",10000)],[("lowEV","Low enterprise value (£)"),("highEV","High enterprise value (£)"),("lowEquity","Low equity sensitivity (£)"),("highEquity","High equity sensitivity (£)")],
"function calculate(d){finite(d);if(Object.values(d).some(x=>x<0)||d.high<d.low)throw Error('Use ordered nonnegative assumptions');let lowEV=d.earnings*d.low,highEV=d.earnings*d.high;return {lowEV,highEV,lowEquity:lowEV+d.cash-d.debt,highEquity:highEV+d.cash-d.debt}}",[case(dict(earnings=20000,low=2,high=4,cash=5000,debt=10000),dict(lowEV=40000,highEV=80000,lowEquity=35000,highEquity=75000)),case(dict(earnings=0,low=0,high=0,cash=0,debt=200),dict(lowEV=0,highEV=0,lowEquity=-200,highEquity=-200)),case(dict(earnings=100,low=4,high=2,cash=0,debt=0),error=True)],FIN+" The entered multiples are assumptions, not market comparable evidence or a valuation opinion; cash/debt adjustments are simplified.")
calc("OP-763","Franchise_Licensing_Economics","Franchise or licensing economics","Explore illustrative annual business contribution after assumed royalties, variable costs and fees.",[("sales","Annual gross sales (£)",60000),("variable","Variable operating costs (%)",35),("royalty","Sales-based royalty (%)",6),("fixed","Annual fixed costs (£)",20000),("setup","One-off setup costs (£)",5000)],[("royalties","Illustrative royalties (£)"),("operating","Operating contribution before omitted costs/tax (£)"),("firstYear","First-year contribution after setup (£)"),("effectiveMargin","Operating contribution margin (%)")],
"function calculate(d){finite(d);if(Object.values(d).some(x=>x<0)||d.variable>100||d.royalty>100)throw Error('Invalid assumptions');let royalties=d.sales*d.royalty/100,operating=d.sales*(1-d.variable/100)-royalties-d.fixed;return {royalties,operating,firstYear:operating-d.setup,effectiveMargin:d.sales?100*operating/d.sales:0}}",[case(dict(sales=10000,variable=40,royalty=10,fixed=2000,setup=1000),dict(royalties=1000,operating=3000,firstYear=2000,effectiveMargin=30)),case(dict(sales=0,variable=0,royalty=0,fixed=200,setup=50),dict(royalties=0,operating=-200,firstYear=-250,effectiveMargin=0)),case(dict(sales=100,variable=101,royalty=0,fixed=0,setup=0),error=True)],FIN+" Zero sales displays zero margin as a placeholder. Verify actual contract, fees, rights and operating costs independently.")
# Original data systems. Each pack has distinct schema, synthetic worked record, explicit
# domain workflow, checkable references and a configurable, Decimal-based report.
REPORT=md('''
    """Read validated local CSVs and generate deterministic grouped counts/totals."""
    import csv,json,sys
    from collections import Counter
    from decimal import Decimal
    from pathlib import Path
    from validate import validate
    def report(folder):
        folder=Path(folder)
        validate(folder)
        specs=json.loads(Path(__file__).with_name("report-spec.json").read_text())
        result={}
        for spec in specs:
            with (folder/spec["table"]).open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
            groups={}
            for r in rows:
                key=tuple(r[k].strip() for k in spec["group"])
                if any(not v for v in key):raise ValueError("Missing report grouping value")
                value=Decimal(1)
                for column in spec.get("multiply",[]):
                    if not r[column].strip():raise ValueError("Missing report metric value "+column)
                    value*=Decimal(r[column])
                for column in spec.get("subtract",[]):
                    if not r[column].strip():raise ValueError("Missing report metric value "+column)
                    value-=Decimal(r[column])
                groups[key]=groups.get(key,Decimal(0))+value
            result[spec["name"]]=[{"group":list(k),"value":format(v,"f")} for k,v in sorted(groups.items())]
        return result
    if __name__=="__main__":
        if len(sys.argv)!=2:raise SystemExit("Usage: python report.py <folder>")
        try: print(json.dumps(report(sys.argv[1]),indent=2))
        except (OSError,KeyError,ValueError,ArithmeticError) as e:raise SystemExit(str(e))
    ''')
def T(id,fields,sample,refs=None):
    return {"id":id,"fields":dict(fields),"sample":sample,"refs":refs or {}}
def S(name,table,group,multiply=(),subtract=()):
    return {"name":name,"table":table,"group":group,"multiply":list(multiply),"subtract":list(subtract)}
def records(oid,name,desc,workflow,tables,reports,extra=None):
    units="Reports are descriptive; grouped monetary columns must use a single explicit currency per group. Empty data yields empty groups. Keep actual customer, financial and contract records outside public repositories."
    schema={k:{x:y for x,y in v.items() if x!="sample"} for k,v in tables.items()}
    # Domain-specific integrity rules are checked in addition to referential integrity.
    extra_checks={
        "OP-792":'''    for row in tables["tests.csv"][0]:
        if not row["Sample_size"] or not row["Observed_success"] or Decimal(row["Observed_success"])>Decimal(row["Sample_size"]):
            raise ValueError("Observed success must not exceed sample size")
''',
        "OP-778":'''    segments={r["Segment_ID"]:r for r in tables["segments.csv"][0]}
    for row in tables["campaigns.csv"][0]:
        if row["State"]=="approved":
            segment=segments[row["Segment_ID"]]
            if segment["Review_state"]!="reviewed" or not segment["Permission_evidence"].strip() or not segment["Suppression_evidence"].strip() or not row["Review_evidence"].strip():
                raise ValueError("Approved record requires permission, suppression and human-review evidence")
''',
        "OP-783":'''    for row in tables["orders.csv"][0]:
        if row["State"] in {"dispatched","delivered"} and not row["Evidence"].strip():raise ValueError("Delivery state requires evidence")
''',
        "OP-749":'''    for row in tables["distributions.csv"][0]:
        if row["State"] in {"partial","received"} and not row["Evidence"].strip():raise ValueError("Received state requires evidence")
'''}
    validator=RECORDS_VALIDATOR.replace('    return {k:len(v[0]) for k,v in tables.items()}',extra_checks.get(oid,"")+'    return {k:len(v[0]) for k,v in tables.items()}')
    files={"README.md":f"# {name.replace('_',' ')}\n\n{desc}\n\n## Workflow\n\n{workflow}\n\n## Use locally\n- Copy templates/ to a private work folder; keep the exact column names.\n- The synthetic examples are in example/.\n- Run `python validate.py example` and `python report.py example`. Reports check IDs, valid dates, nonnegative numeric fields and references; these are not authenticity or regulatory checks.\n- {units}\n- CSV is data. Import text fields as text in spreadsheets; do not evaluate formulas from untrusted rows.\n","schema.json":js(schema),"validate.py":validator,"report-spec.json":js(reports),"report.py":REPORT}
    for k,v in tables.items():
        files["templates/"+k]=csvtext(list(v["fields"]));files["example/"+k]=csvtext(list(v["fields"]),v["sample"])
    files.update(extra or {});add(oid,name,desc,files)
R="required"; TXT="text";D="date";M="money";C="count"
def E(*v):return "enum:"+"|".join(v)
records("OP-746","Bond_Maturity_Ladder","Bond maturity and redemption planning register.","Record each hypothetical holding separately, with its currency and actual stated maturity. Group by currency and maturity date. Redemption face value is conditional on the issuer and instrument terms; this does not forecast return or recommend instruments.",{
 "issuers.csv":T("Issuer_ID",[("Issuer_ID",R),("Name",R),("Evidence",TXT)],[["I1","Example issuer","Hypothetical"]]),
 "holdings.csv":T("Holding_ID",[("Holding_ID",R),("Issuer_ID",R),("Currency",R),("Maturity",D),("Face_value",M),("Units",C),("Status",E("scenario","review","closed"))],[["H1","I1","GBP","2028-12-01","100","5","scenario"]],{"Issuer_ID":"issuers.csv"})},
 [S("nominal_redemption_by_currency_date","holdings.csv",["Currency","Maturity"],["Face_value","Units"])])
records("OP-749","Distribution_Income_Calendar","Distribution and income calendar with declared and received amounts separately.","Record expected distributions as estimates and enter receipt evidence only when actually received. Review timing and currency; this is not a prediction of future dividends or payments.",{
 "assets.csv":T("Asset_ID",[("Asset_ID",R),("Label",R),("Evidence",TXT)],[["A1","Example holding",""]]),
 "distributions.csv":T("Income_ID",[("Income_ID",R),("Asset_ID",R),("Currency",R),("Due",D),("Expected",M),("Received",M),("State",E("expected","partial","received","cancelled")),("Evidence",TXT)],[["I1","A1","GBP","2027-01-15","15","0","expected",""]],{"Asset_ID":"assets.csv"})},
 [S("expected_by_due_date","distributions.csv",["Currency","Due"],["Expected"]),S("received_by_due_date","distributions.csv",["Currency","Due"],["Received"])])
records("OP-750","Investment_Transaction_Evidence","Investment transaction and evidence inventory with descriptive gross consideration.","Record purchases and sales separately from fees, retain source evidence, and export validated records. Gross consideration is quantity times stated unit price; the tool deliberately does not calculate tax basis, gain, pooling or jurisdiction-specific rules.",{
 "assets.csv":T("Asset_ID",[("Asset_ID",R),("Label",R),("Identifier",TXT)],[["A1","Example asset","SYNTHETIC"]]),
 "trades.csv":T("Trade_ID",[("Trade_ID",R),("Asset_ID",R),("Date",D),("Direction",E("buy","sell")),("Currency",R),("Quantity",M),("Unit_price",M),("Fee",M),("Evidence",TXT)],[["T1","A1","2026-12-29","buy","GBP","2.5","10","1","Synthetic receipt"]],{"Asset_ID":"assets.csv"})},
 [S("gross_consideration","trades.csv",["Currency","Direction"],["Quantity","Unit_price"]),S("recorded_fees","trades.csv",["Currency","Direction"],["Fee"])])
records("OP-752","Account_Contribution_Register","Investment-account and contribution administration records.","Enter account labels and contribution records with the reporting period you choose. Amounts are recordkeeping only; the tool does not determine allowances, eligibility or tax treatment.",{
 "accounts.csv":T("Account_ID",[("Account_ID",R),("Label",R),("Wrapper_description",TXT),("Reviewer",TXT)],[["AC1","Example account","User-defined",""]]),
 "contributions.csv":T("Contribution_ID",[("Contribution_ID",R),("Account_ID",R),("Date",D),("Period",R),("Currency",R),("Amount",M),("Source",TXT),("Evidence",TXT)],[["C1","AC1","2026-12-29","2026-example","GBP","50","Synthetic",""]],{"Account_ID":"accounts.csv"})},
 [S("contribution_by_account_period_currency","contributions.csv",["Account_ID","Period","Currency"],["Amount"])])
records("OP-756","Property_Refurbishment_Budget","Refurbishment tasks, contractor quotes and actual cash records.","Break work into cost items, compare quote and recorded cash totals, record acceptance evidence and flag changes for independent review. Not a structural design, building safety or compliance checklist.",{
 "projects.csv":T("Project_ID",[("Project_ID",R),("Label",R),("Scope",TXT)],[["P1","Example room","Cosmetic scenario"]]),
 "costs.csv":T("Cost_ID",[("Cost_ID",R),("Project_ID",R),("Work_item",R),("Currency",R),("Budget",M),("Quoted",M),("Paid",M),("State",E("planned","quoted","approved","complete")),("Evidence",TXT)],[["C1","P1","Paint","GBP","200","180","0","quoted","Synthetic quote"]],{"Project_ID":"projects.csv"})},
 [S("budget","costs.csv",["Project_ID","Currency"],["Budget"]),S("quotes","costs.csv",["Project_ID","Currency"],["Quoted"]),S("paid","costs.csv",["Project_ID","Currency"],["Paid"])])
records("OP-757","Property_Due_Diligence_Evidence","Property acquisition evidence and independent-review tracking.","Record the questions you need answered, responsible professional, documentary evidence and status. This is a neutral evidence organiser, not property, legal, financial or safety advice; unresolved issues are not cleared by the tool.",{
 "properties.csv":T("Property_ID",[("Property_ID",R),("Label",R),("Type",TXT)],[["P1","Synthetic property","Example"]]),
 "reviews.csv":T("Review_ID",[("Review_ID",R),("Property_ID",R),("Area",R),("Question",R),("Reviewer",TXT),("Evidence",TXT),("Status",E("not_started","pending","reviewed","unresolved"))],[["R1","P1","Condition","What independent advice is needed?","","","pending"]],{"Property_ID":"properties.csv"})},
 [S("evidence_status_by_area","reviews.csv",["Property_ID","Area","Status"])],
 {"review-prompts.md":"# Evidence prompts\n- Identify documents and actual independent reviewers.\n- Ask what remains unknown about title, condition, operating costs, restrictions, funding and transaction scope.\n- Record unresolved matters explicitly; no automated accept/reject decision.\n"})
records("OP-760","Business_Acquisition_Evidence","Business acquisition due-diligence evidence register.","Use a candidate ID, review questions, evidence and unresolved items. Do not upload confidential target documents to a public repository. Verify actual valuation, ownership, contract and risk information with qualified reviewers.",{
 "candidates.csv":T("Candidate_ID",[("Candidate_ID",R),("Label",R),("Stage",E("research","review","inactive"))],[["B1","Synthetic business","research"]]),
 "evidence.csv":T("Evidence_ID",[("Evidence_ID",R),("Candidate_ID",R),("Area",R),("Question",R),("Document_reference",TXT),("Reviewer",TXT),("State",E("missing","pending","reviewed","unresolved"))],[["E1","B1","Financial statements","Which source statements exist?","","","missing"]],{"Candidate_ID":"candidates.csv"})},
 [S("evidence_completion_by_area","evidence.csv",["Candidate_ID","Area","State"])])
records("OP-764","Collectible_Asset_Inventory","Collectible and precious-material inventory and provenance log.","Track item identity, provenance claims, storage and explicitly recorded purchase values. Do not treat appraisals or user descriptions as authenticated; the report is recorded cost, not market value or advice.",{
 "items.csv":T("Item_ID",[("Item_ID",R),("Category",R),("Description",R),("Provenance",TXT),("Verification",E("unknown","pending","reviewed"))],[["I1","Collectible","Synthetic item","","pending"]]),
 "costs.csv":T("Cost_ID",[("Cost_ID",R),("Item_ID",R),("Currency",R),("Amount",M),("Cost_type",E("purchase","storage","maintenance","other")),("Evidence",TXT)],[["C1","I1","GBP","20","purchase","Synthetic"]],{"Item_ID":"items.csv"})},
 [S("recorded_cost_by_currency_type","costs.csv",["Currency","Cost_type"],["Amount"])])
records("OP-765","Alternative_Exposure_Research","Commodity and alternative-asset exposure research register.","Document a thesis as a hypothesis, supporting evidence and explicit unresolved risks. Do not calculate prices, direct trading or recommend products. Record exposure as user-supplied descriptive data, not live holdings.",{
 "research.csv":T("Research_ID",[("Research_ID",R),("Category",R),("Hypothesis",R),("Sources",TXT),("State",E("idea","review","inactive"))],[["R1","Commodity","Research an example exposure","","idea"]]),
 "risks.csv":T("Risk_ID",[("Risk_ID",R),("Research_ID",R),("Topic",R),("Evidence",TXT),("State",E("unknown","pending","reviewed"))],[["K1","R1","Liquidity","","unknown"]],{"Research_ID":"research.csv"})},
 [S("research_risks","risks.csv",["Research_ID","Topic","State"])])
records("OP-766","Private_Investment_Research","Private equity and venture deal research evidence tracker.","Record candidate and independent diligence evidence. All figures, if entered, are explicitly user supplied; report recorded review status only. No offer solicitation, transaction, valuation or recommendation.",{
 "deals.csv":T("Deal_ID",[("Deal_ID",R),("Label",R),("Stage",E("research","review","inactive")),("Source",TXT)],[["D1","Synthetic venture","research",""]]),
 "questions.csv":T("Question_ID",[("Question_ID",R),("Deal_ID",R),("Area",R),("Question",R),("Evidence",TXT),("State",E("open","pending","reviewed"))],[["Q1","D1","Governance","Which rights are documented?","","open"]],{"Deal_ID":"deals.csv"})},
 [S("questions_by_deal_state","questions.csv",["Deal_ID","State"])])
records("OP-767","Monetisation_Experiment_Tracker","Business-model hypothesis and observed result manager.","Define outcome criteria before a test. Record actual sample size and evidence, not expected sales. Use separate experiment IDs for distinct offers and decide whether to continue, iterate or stop after reviewing observations.",{
 "experiments.csv":T("Experiment_ID",[("Experiment_ID",R),("Offer",R),("Hypothesis",R),("Success_criterion",R),("State",E("planned","running","complete","stopped"))],[["X1","Example template","Buyers request demo","Two trial requests","planned"]]),
 "results.csv":T("Result_ID",[("Result_ID",R),("Experiment_ID",R),("Observed_date",D),("Outcome",R),("Count",C),("Evidence",TXT)],[["R1","X1","2026-12-29","Trial requests","0","Synthetic placeholder"]],{"Experiment_ID":"experiments.csv"})},
 [S("observed_outcomes","results.csv",["Experiment_ID","Outcome"],["Count"])])
# Creator and online businesses.
records("OP-777","Evergreen_Content_Briefs","Original search-oriented content brief and refresh tracker.","Describe audience questions, evidence and update triggers. Avoid keyword stuffing, unsupported performance claims or copied content. Record sources and verify claims before publishing.",{
 "briefs.csv":T("Brief_ID",[("Brief_ID",R),("Audience",R),("Question",R),("Intent",TXT),("Draft_title",R),("State",E("idea","draft","review","published"))],[["B1","Independent creators","How can I package a template?","Learn","Template packaging guide","idea"]]),
 "sections.csv":T("Section_ID",[("Section_ID",R),("Brief_ID",R),("Heading",R),("Evidence",TXT),("State",E("draft","review","ready"))],[["S1","B1","Define version and scope","","draft"]],{"Brief_ID":"briefs.csv"})},
 [S("brief_completion","sections.csv",["Brief_ID","State"])],
 {"brief-template.md":"# Content brief\nAudience question; intended practical result; original angle; sections; evidence for each claim; original or permitted assets; links; accessibility; review date; correction/refresh trigger.\n"})
records("OP-778","Permission_Email_Operations","Permission-based email campaign preparation records.","Use non-identifying local audience segment IDs, evidence of applicable permission review, planned issue, suppression checks and review status. This tool does not import contacts, assign legal permissions or send mail; obtain proper compliance review before real campaigns.",{
 "segments.csv":T("Segment_ID",[("Segment_ID",R),("Label",R),("Permission_evidence",TXT),("Review_state",E("pending","reviewed","restricted")),("Suppression_evidence",TXT)],[["S1","Synthetic test cohort","","pending",""]]),
 "campaigns.csv":T("Campaign_ID",[("Campaign_ID",R),("Segment_ID",R),("Subject",R),("Planned_date",D),("State",E("draft","review","approved","cancelled")),("Review_evidence",TXT)],[["C1","S1","Example update","2026-12-30","draft",""]],{"Segment_ID":"segments.csv"})},
 [S("campaign_review_status","campaigns.csv",["Segment_ID","State"])],
 {"preflight.md":"# Human preflight\nConfirm actual lawful contact permission, suppression handling, recipient privacy, content approval, unsubscribe route, sender identity and measured test delivery. Record evidence; never send from this local tool.\n"})
records("OP-779","Community_Membership_Operations","Membership tier, cohort and event operations manager.","Keep community event and support responsibilities linked to tier or cohort IDs; track status and aggregate participation. Do not store real member contact data in a public repo.",{
 "tiers.csv":T("Tier_ID",[("Tier_ID",R),("Label",R),("Benefits",TXT),("Currency",R),("Proposed_price",M)],[["T1","Example tier","Monthly Q&A","GBP","5"]]),
 "events.csv":T("Event_ID",[("Event_ID",R),("Tier_ID",R),("Topic",R),("Date",D),("Attendance",C),("State",E("planned","complete","cancelled"))],[["E1","T1","Example Q&A","2027-01-10","0","planned"]],{"Tier_ID":"tiers.csv"})},
 [S("attendance_by_tier_state","events.csv",["Tier_ID","State"],["Attendance"])])
records("OP-781","Course_Production_Licensing","Online course module, lesson and licensing review register.","Set measurable learning outcomes, original or permitted lesson assets, review exercises and accessibility, then confirm distribution rights. No accreditation, hosted LMS or actual licence grant is included.",{
 "modules.csv":T("Module_ID",[("Module_ID",R),("Title",R),("Learning_outcome",R),("State",E("planned","draft","review","ready"))],[["M1","Introduction","Describe one evidence-based workflow","planned"]]),
 "lessons.csv":T("Lesson_ID",[("Lesson_ID",R),("Module_ID",R),("Title",R),("Minutes",C),("Rights",E("unknown","pending","reviewed","restricted")),("Assessment",TXT)],[["L1","M1","Original example","15","pending","Describe one step"]],{"Module_ID":"modules.csv"})},
 [S("planned_minutes_by_module_rights","lessons.csv",["Module_ID","Rights"],["Minutes"])],
 {"lesson-template.md":"# Lesson template\nAudience; outcome; prerequisites; original explanation and worked example; exercise; answer feedback; alternative accessible format; sources and rights; review record.\n"})
records("OP-782","Print_On_Demand_Operations","Print-on-demand design SKU, supplier quote and sample-review register.","Use original/cleared art, record supplier quote assumptions and sample checks, then compare actual landed costs before a product is offered. No supplier account, physical sample, order or trademark clearance is included.",{
 "designs.csv":T("SKU",[("SKU",R),("Design_name",R),("Rights_review",E("pending","reviewed","restricted")),("File_reference",TXT)],[["SKU1","Original geometric design","pending",""]]),
 "quotes.csv":T("Quote_ID",[("Quote_ID",R),("SKU",R),("Supplier",R),("Currency",R),("Units",C),("Unit_cost",M),("Freight",M),("State",E("estimate","sample_pending","reviewed"))],[["Q1","SKU1","Synthetic supplier","GBP","2","6","4","estimate"]],{"SKU":"designs.csv"})},
 [S("quoted_item_cost","quotes.csv",["SKU","Currency"],["Units","Unit_cost"]),S("quoted_freight","quotes.csv",["SKU","Currency"],["Freight"])],
 {"sample-review.md":"# Physical sample review\nVersion and specimen ID; material; finish; colour; dimensions; packaging; supplier terms; artwork rights; actual delivery and return evidence; observed defects. Do not mark qualified before testing a real sample.\n"})
records("OP-783","Supplier_Fulfilled_Ecommerce","Supplier fulfilled ecommerce SKU and synthetic order workflow tracker.","Record explicit supplier responsibility and tracked delivery evidence. Use synthetic orders for rehearsal, never submit a real order or store customer addresses/payment details in this local kit.",{
 "suppliers.csv":T("Supplier_ID",[("Supplier_ID",R),("Label",R),("Review_state",E("pending","reviewed","inactive")),("Evidence",TXT)],[["S1","Synthetic supplier","pending",""]]),
 "orders.csv":T("Order_ID",[("Order_ID",R),("Supplier_ID",R),("SKU",R),("Currency",R),("Units",C),("Unit_cost",M),("State",E("synthetic","pending","dispatched","delivered","issue")),("Evidence",TXT)],[["TEST1","S1","SKU1","GBP","1","10","synthetic",""]],{"Supplier_ID":"suppliers.csv"})},
 [S("order_count_by_state","orders.csv",["Supplier_ID","State"]),S("recorded_supplier_cost","orders.csv",["Currency","State"],["Units","Unit_cost"])])
records("OP-788","Domain_Website_Asset_Register","Website and domain inventory with renewal and cost records.","Use domain labels and nonsecret ownership evidence; record renewal dates and entered costs. Never store registrar passwords, transfer codes or recovery secrets. No domain search, purchase, transfer or renewal is performed.",{
 "assets.csv":T("Asset_ID",[("Asset_ID",R),("Domain",R),("Purpose",TXT),("Ownership_evidence",TXT),("State",E("research","owned","retired"))],[["A1","example.invalid","Synthetic only","","research"]]),
 "renewals.csv":T("Renewal_ID",[("Renewal_ID",R),("Asset_ID",R),("Due",D),("Currency",R),("Estimated_cost",M),("State",E("planned","verified","complete"))],[["R1","A1","2027-12-29","GBP","12","planned"]],{"Asset_ID":"assets.csv"})},
 [S("estimated_cost_by_due_currency","renewals.csv",["Due","Currency"],["Estimated_cost"])])
records("OP-789","Royalty_Income_Statement","Royalty and licensing income statement reconciliation register.","Record licence reference, reported amount, deductions, receipts and source evidence in the original currency. Gross, deductions and receipts are separate totals; no tax, contract enforcement or royalty entitlement determination.",{
 "licences.csv":T("Licence_ID",[("Licence_ID",R),("Asset",R),("Contract_reference",TXT),("State",E("proposed","review","active","ended"))],[["L1","Synthetic template","","proposed"]]),
 "statements.csv":T("Statement_ID",[("Statement_ID",R),("Licence_ID",R),("Period",R),("Currency",R),("Gross",M),("Deductions",M),("Received",M),("Evidence",TXT)],[["S1","L1","2026-12","GBP","50","5","0","Synthetic statement"]],{"Licence_ID":"licences.csv"})},
 [S("gross","statements.csv",["Licence_ID","Currency","Period"],["Gross"]),S("deductions","statements.csv",["Licence_ID","Currency","Period"],["Deductions"]),S("cash_received","statements.csv",["Licence_ID","Currency","Period"],["Received"])])
records("OP-790","Digital_Agency_Delivery_Pack","Digital agency productised service, case and delivery evidence pack.","Define service scope, deliverable, exclusions and proposed price. Use a test client label and retain acceptance evidence in a private environment; do not represent synthetic orders as paying clients.",{
 "services.csv":T("Service_ID",[("Service_ID",R),("Name",R),("Deliverable",R),("Exclusions",TXT),("Currency",R),("Proposed_fee",M)],[["S1","Landing page review","One written review","No deployment","GBP","75"]]),
 "work.csv":T("Work_ID",[("Work_ID",R),("Service_ID",R),("Case_label",R),("Due",D),("State",E("proposed","in_progress","review","accepted")),("Evidence",TXT)],[["W1","S1","Synthetic case","2027-01-02","proposed",""]],{"Service_ID":"services.csv"})},
 [S("delivery_states","work.csv",["Service_ID","State"])],
 {"statement-of-work-outline.md":"# Scope outline\nClient-approved objective; exact deliverables; exclusions; required inputs; timetable; proposed fee and change control; testing; acceptance; rights; support boundary; actual approvals. Not a binding contract.\n"})
records("OP-791","Business_SOP_Delegation","Online business operating procedure and delegation evidence library.","Create versioned procedures, roles, boundaries and actual oversight. Keep high-risk or financial actions outside automated authority; document evidence and escalation, rather than silently granting approval.",{
 "procedures.csv":T("Procedure_ID",[("Procedure_ID",R),("Title",R),("Version",R),("Owner_role",R),("State",E("draft","review","approved","retired"))],[["P1","Validate a product ZIP","0.1","Product reviewer","draft"]]),
 "steps.csv":T("Step_ID",[("Step_ID",R),("Procedure_ID",R),("Action",R),("Allowed_role",R),("Evidence_required",TXT),("State",E("draft","review","approved"))],[["S1","P1","Compare declared hash","Reviewer","Hash comparison log","draft"]],{"Procedure_ID":"procedures.csv"})},
 [S("step_review_status","steps.csv",["Procedure_ID","State"])],
 {"sop-template.md":"# SOP template\nTrigger; objective; authorised input; role and boundaries; steps with evidence; stop/escalation conditions; exception handling; testing; review/version history. Drafts cannot approve themselves.\n"})
records("OP-792","Product_Launch_Validation","Online product launch experiment and decision manager.","Define offer, scope, planned cohort and measurable success before showing a demo. Record real observations and review failure or uncertainty; do not mark sales or authorisation based on samples.",{
 "offers.csv":T("Offer_ID",[("Offer_ID",R),("Product",R),("Hypothesis",R),("State",E("draft","testing","review","stopped"))],[["O1","Example pack","Relevant buyers request sample","draft"]]),
 "tests.csv":T("Test_ID",[("Test_ID",R),("Offer_ID",R),("Test_type",R),("Sample_size",C),("Observed_success",C),("Evidence",TXT),("Decision",E("pending","iterate","advance","stop"))],[["T1","O1","Synthetic walkthrough","0","0","","pending"]],{"Offer_ID":"offers.csv"})},
 [S("test_sample_size","tests.csv",["Offer_ID","Test_type"],["Sample_size"]),S("test_observed_success","tests.csv",["Offer_ID","Test_type"],["Observed_success"])])
records("OP-793","Digital_Asset_Commercial_Rights","Digital product licensing scope and evidence review pack.","Inventory actual sources, permission claims, intended use and human review. The recorded decision is not legal permission; never copy protected assets or assume commercial rights from a checked box.",{
 "assets.csv":T("Asset_ID",[("Asset_ID",R),("Title",R),("Source",TXT),("Declared_licence",TXT),("Evidence",TXT)],[["A1","Synthetic icon","Original example","MIT-example",""]]),
 "reviews.csv":T("Review_ID",[("Review_ID",R),("Asset_ID",R),("Intended_use",R),("Reviewer",TXT),("Decision",E("pending","reviewed","restricted")),("Evidence",TXT)],[["R1","A1","Commercial demo","","pending",""]],{"Asset_ID":"assets.csv"})},
 [S("rights_review_status","reviews.csv",["Asset_ID","Decision"])],
 {"rights-review-outline.md":"# Review prompts\nOwnership and source; exact licence or permission; attribution; downstream distribution; modification; privacy and third-party rights; supporting evidence; reviewer; date; restrictions; unresolved questions. This is evidence administration, not legal advice.\n"})
# Local content repurposing: excerpts only from author-authorised text. Preserve paragraph
# boundaries, no semantic invention, no network. Human approval before any publication.
REPURPOSE=md(r'''
    """Create an outline and bounded excerpt from local user-authorised plain text."""
    import argparse,re,json
    from pathlib import Path
    def prepare(text,max_chars=180):
        if not isinstance(text,str) or not (20<=max_chars<=2000):raise ValueError("Invalid text or excerpt limit")
        paragraphs=[p.strip() for p in re.split(r"\n\s*\n",text) if p.strip()]
        if not paragraphs:raise ValueError("Provide text")
        outline=[]
        for i,p in enumerate(paragraphs,1):
            first=p.splitlines()[0].strip()
            outline.append({"paragraph":i,"heading":first[:100]})
        flat=" ".join(text.split())
        excerpt=flat if len(flat)<=max_chars else flat[:max_chars-1].rsplit(" ",1)[0]+"…"
        return {"outline":outline,"excerpt":excerpt,"approval":"pending","source_character_count":len(text)}
    if __name__=="__main__":
        p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("output",type=Path);p.add_argument("--max-chars",type=int,default=180);a=p.parse_args()
        if a.source.resolve()==a.output.resolve():p.error("output must not overwrite source")
        a.output.write_text(json.dumps(prepare(a.source.read_text(encoding="utf-8"),a.max_chars),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    ''')
REPTEST=md(r'''
    import unittest
    from repurpose import prepare
    class T(unittest.TestCase):
        def test_outline(self):self.assertEqual(len(prepare("Title\nText.\n\nSecond paragraph.")["outline"]),2)
        def test_excerpt(self):self.assertLessEqual(len(prepare("Example sentence. "*40,40)["excerpt"]),40)
        def test_approval(self):self.assertEqual(prepare("Original example")["approval"],"pending")
        def test_empty(self):
            with self.assertRaises(ValueError):prepare("  ")
        def test_bad_limit(self):
            with self.assertRaises(ValueError):prepare("Example",3)
    if __name__=="__main__":unittest.main()
    ''')
add("OP-795","Local_Content_Repurposing","Local original-content outline/excerpt tool with approval checklist.",{"README.md":"# Local content repurposing\nUse only text you own or are authorised to transform. Run `python repurpose.py example.txt draft.json --max-chars 120`. The tool extracts a bounded excerpt and paragraph outline, does not invent claims or publish anything. Review source rights, accuracy, context, channel fit and accessibility before authorising a draft. Run `python -m unittest -v test_repurpose.py`.\n","repurpose.py":REPURPOSE,"test_repurpose.py":REPTEST,"example.txt":"Product packaging\nChoose one clear outcome and keep the editable source.\n\nReview\nTest the download and record limitations before release.\n","publishing-review.md":"# Publishing review\nOriginal source version and rights; excerpt meaning and context; fact check; accessibility; attribution; human approval; channel; actual publication receipt. No automatic posting.\n"})
def build():
    out={}
    for oid,(name,description,files) in PACKAGES.items():
        folder=ROOT/"products"/oid;folder.mkdir(parents=True,exist_ok=True);p=folder/(oid+"_"+name+".zip");p.write_bytes(archive(files))
        out[oid]={"path":str(p.relative_to(ROOT)),"description":description,"members":sorted(files),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    return out
if __name__=="__main__":print(js(build()),end="")
