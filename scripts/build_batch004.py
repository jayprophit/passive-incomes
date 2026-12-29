#!/usr/bin/env python3
"""Original creator, web, education and finance prototypes; no external services."""
from __future__ import annotations
import csv, hashlib, html, inspect, io, json, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGES={}
def md(s):return inspect.cleandoc(s)+"\n"
def js(v):return json.dumps(v,ensure_ascii=False,indent=2)+"\n"
def csvtext(fields, records=()):
    out=io.StringIO(newline="");w=csv.writer(out,lineterminator="\n");w.writerow(fields);w.writerows(records);return out.getvalue()
def add(oid,name,desc,files):
    assert oid not in PACKAGES and "README.md" in files
    PACKAGES[oid]=(name,desc,{**files,"LICENSE.txt":(ROOT/"LICENSE").read_text()})
def archive(files):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path,v in sorted(files.items()):
            info=zipfile.ZipInfo(path,date_time=(2026,12,29,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=0o100644<<16
            z.writestr(info,v.encode("utf-8") if isinstance(v,str) else v,compresslevel=9)
    return buf.getvalue()
STYLE="""*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,sans-serif;color:#182a33;background:#f4f7f4}main{max-width:820px;margin:0 auto;padding:32px 24px}h1{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.1;margin:0 0 1rem}h2{font-size:1.3rem}a{color:#0c5e58}section,article,.panel{background:white;border:1px solid #d5e2dc;border-radius:12px;padding:22px;margin:16px 0}label{display:block;font-weight:600;margin:12px 0 6px}input,textarea,select{width:100%;padding:10px;border:1px solid #839c94;border-radius:6px;font:inherit;color:inherit;background:white}button,.button{background:#0d6259;color:white;border:0;border-radius:7px;padding:12px 18px;font:inherit;font-weight:600;cursor:pointer;text-decoration:none;display:inline-block}button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #c08434;outline-offset:3px}dl{display:grid;grid-template-columns:1fr 1fr;gap:8px}dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;font-weight:700}dt{color:#39554b}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:12px}.muted{color:#49635a}small{color:#39554b}@media print{body{background:white}main{padding:0}section,article{break-inside:avoid;border:1px solid #999}button,.button{display:none}}"""
def page(title,body,script="",css=""):
    return '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>'+STYLE+css+'</style></head><body><main>'+body+'</main>'+script+'</body></html>\n'
# 1. Original worked revision sheets; answers are generated and checked in verifier.
worksheet=[("Place value", "What is the value of the digit 7 in 4,731?", "700"),
 ("Addition","248 + 376","624"),("Subtraction","903 − 458","445"),
 ("Multiplication","23 × 14","322"),("Division","216 ÷ 12","18"),
 ("Fractions","3/8 + 1/8 (simplify)","1/2"),("Decimals","4.75 + 2.6","7.35"),
 ("Measurement","Convert 2.4 metres to centimetres.","240 cm"),
 ("Area","A rectangle is 8 cm by 5 cm. Find its area.","40 cm²"),
 ("Money","A notebook costs £2.40. What change do you get from £10 after buying three?","£2.80"),
 ("Time","A lesson starts at 09:35 and lasts 45 minutes. When does it end?","10:20"),
 ("Reasoning","A box has 24 counters. One third are blue. How many are NOT blue?","16")]
wbody='<h1>Everyday maths practice</h1><p>Name: __________________ Date: __________</p><p>Show your working. Try all questions before opening the answer sheet.</p>'
for i,(topic,q,a) in enumerate(worksheet,1):wbody+=f'<section><h2>{i}. {html.escape(topic)}</h2><p>{html.escape(q)}</p><p>Working: __________________________________________________</p><p>Answer: ____________________</p></section>'
abody='<h1>Answer key</h1><ol>'+''.join('<li>'+html.escape(a)+'</li>' for _,_,a in worksheet)+'</ol><p>Use the topic names to choose what to revisit. This pack is informal practice, not an accredited assessment.</p>'
add("OP-013","Everyday_Maths_Workbook","Twelve original, printable maths problems and answer key.",{"README.md":"# Everyday maths practice\nOpen worksheets.html and print. Answer key is separate; use a pencil for working. Intended as basic practice rather than an assessment.\n","worksheets.html":page("Everyday maths practice",wbody),"answer-key.html":page("Answer key",abody),"questions.json":js([{"topic":t,"question":q,"answer":a} for t,q,a in worksheet])})
# 2. Short original digital publication with practical examples.
chapters=[
("Start with a buyer","Describe a buyer in one sentence: 'A small team that manually reconciles weekly tasks.' Ask them what they do today, what goes wrong, how often, and what an improvement is worth. Do not ask people whether a hypothetical product sounds nice; ask for examples of actual work."),
("Define the smallest useful result","Choose one repeatable outcome, not an entire platform. Specify input, output, time saved and common failure. Example: reconcile one CSV against a second CSV and report missing records. Exclude live integrations until a human can verify the result."),
("Design a testable offer","Write the scope, sample output, format, support boundary and proposed price. Show a realistic demonstration with synthetic data. Separate launch estimates from observed willingness to pay. If customers want a different result, record the evidence before expanding."),
("Check costs and assumptions","Revenue is not profit. Record payment fees, hosting, support time, refund provision and fulfilment cost. If price is £15 and variable cost £3, contribution per sale is £12 before fixed costs; 20 sales contribute £240 before fixed costs."),
("Make delivery reproducible","Use a stable product ID, version, README, example inputs and a hash. Test extraction on a clean system. Provide clear input formats, error messages and a support contact. Do not publish credentials, private material or third-party material without permission."),
("Run a small demand experiment","Set one measurable hypothesis: 'At least two of ten relevant prospects request a trial after seeing a demonstration.' Record the sample, selection method, time period and outcome. Avoid claiming broad demand from a small convenience sample."),
("Review and improve","If no one trialled it, investigate whether the offer, distribution or actual problem was wrong. If trials succeeded but no one paid, look at buyer authority, trust, price and procurement friction. Keep evidence rather than replacing a failure with a success story."),
("Maintain a reusable asset","Keep the original source, product version, test evidence, change log, documentation and rights records together. Create new variants only if their scope differs. A product can be sold repeatedly, but support, acquisition and maintenance still require work.")]
body='<h1>Build a small digital product</h1><p>A practical field guide for first-time independent creators.</p>'+''.join('<section><h2>'+html.escape(t)+'</h2><p>'+html.escape(c)+'</p></section>' for t,c in chapters)
add("OP-014","Small_Digital_Product_Field_Guide","Original eight-section printable field guide with a validation worksheet.",{"README.md":"# Small digital product field guide\nOpen guide.html; print to PDF using your browser if desired. Markdown source is editable. This is general business education, not revenue promises or legal advice.\n","guide.html":page("Small digital product field guide",body),"guide.md":"# Build a small digital product\n\n"+"\n\n".join("## "+t+"\n\n"+c for t,c in chapters)+"\n","experiment-worksheet.csv":csvtext(["Experiment_ID","Buyer","Hypothesis","Sample","Offer","Proposed_price_GBP","Actual_outcome","Evidence","Decision"])})
# 3. Reference toolkit with plain CSV example and independently computed outputs.
formulas=[("SUM","=SUM(B2:B5)","Total four values",100),("AVERAGE","=AVERAGE(B2:B5)","Arithmetic mean",25),("MIN","=MIN(B2:B5)","Smallest",10),("MAX","=MAX(B2:B5)","Largest",40),("COUNT","=COUNT(B2:B5)","Count numeric values",4),("COUNTIF",'=COUNTIF(B2:B5,">20")',"Count above 20",2),("IF",'=IF(B2>=20,"Review","OK")',"Conditional label","OK"),("SUMIF",'=SUMIF(A2:A5,"A",B2:B5)',"Total category A",40),("ROUND","=ROUND(B2/3,2)","Round quotient",3.33),("IFERROR",'=IFERROR(B2/0,"No result")',"Handle a division error","No result")]
formula_doc=["# Formula reference","Enter the sample data in cells A1:B5. Copy the examples into separate cells. These are common English-language Excel-compatible formulas; separators and function names may differ by locale. The expected outputs are independently calculated examples, not native spreadsheet execution.","| Function | Formula (copy without backticks) | Purpose | Expected |","|---|---|---|---|"]
formula_doc.extend(f'| {f} | `{v}` | {purpose} | {e} |' for f,v,purpose,e in formulas)
add("OP-016","Spreadsheet_Formula_Reference","Ten formula examples, reusable sample data and expected results.",{"README.md":"# Formula reference toolkit\nImport sample-data.csv into a blank workbook and follow reference.md. No macros or live links. Native spreadsheet execution is not qualified.\n","reference.md":"\n".join(formula_doc)+"\n","sample-data.csv":csvtext(["Category","Amount"],[["A",10],["B",20],["A",30],["B",40]]),"examples.json":js([dict(function=f,formula=v,expected=e) for f,v,_,e in formulas])})
git_guide=md("""# Safe Git workflow for small projects
    These examples use a disposable local repository, not a production remote.
    1. Create a directory and run `git init`. Use `git status` before editing.
    2. Add a short README, inspect `git diff --no-index /dev/null README.md` (exit 1 means differences), then `git add README.md`.
    3. Run `git diff --cached` and create a commit with `git commit -m "Add README"`.
    4. Run `git branch review-example`, then `git switch review-example`. Edit README and run `git diff`, test, stage, commit.
    5. Compare using `git log --oneline --all` and `git diff HEAD~1 HEAD`. If a test failed, correct the file and make another commit rather than obscuring evidence.
    6. A remote publication or deletion requires a verified destination and appropriate authority. Do not add tokens, private logs or customer files. Do not force-push shared history casually.
    ## Review record
    Candidate revision; changed paths; test command; expected and observed output; residual risks; reviewers; authorisation; final published revision.
    """)
add("OP-019","Git_Engineering_Reference","Original local Git workflow guide and review record.",{"README.md":"# Git engineering reference\nRead workflow.md and rehearse only in a disposable repository. Use review-record.csv for a candidate change.\n","workflow.md":git_guide,"review-record.csv":csvtext(["Candidate","File","Test_command","Expected","Observed","Result","Reviewer","Residual_risk","Publication_revision"])})
# Generic cross-linked records with real validation; no execution of the recorded operations.
RECORDS_VALIDATOR=md('''
    """Validate exact CSV schemas, IDs, reference links and basic field bounds."""
    import csv, json, sys
    from datetime import date
    from decimal import Decimal, InvalidOperation
    from pathlib import Path
    def validate(folder, schema_file=None):
        folder=Path(folder); schema=json.loads(Path(schema_file or Path(__file__).with_name("schema.json")).read_text()); tables={}
        for name, spec in schema.items():
            with (folder/name).open(encoding="utf-8",newline="") as f:
                reader=csv.DictReader(f)
                if reader.fieldnames!=list(spec["fields"]):raise ValueError(f"{name}: schema mismatch")
                rows=list(reader)
            ids=set()
            for n,row in enumerate(rows,2):
                if None in row or any(v is None for v in row.values()):raise ValueError(f"{name}:{n}: invalid row width")
                for key,kind in spec["fields"].items():
                    v=row[key].strip()
                    if not v and (key==spec["id"] or kind.startswith("required")):raise ValueError(f"{name}:{n}: missing {key}")
                    if not v:continue
                    if kind=="date":date.fromisoformat(v)
                    if kind=="money" or kind=="count":
                        try:x=Decimal(v)
                        except InvalidOperation:raise ValueError(f"{name}:{n}: invalid number {key}")
                        if not x.is_finite() or x<0 or (kind=="count" and x!=x.to_integral_value()):raise ValueError(f"{name}:{n}: invalid number {key}")
                    if kind.startswith("enum:") and v not in kind[5:].split("|"):raise ValueError(f"{name}:{n}: invalid {key}")
                key=row[spec["id"]].strip()
                if key in ids:raise ValueError(f"{name}:{n}: duplicate ID")
                ids.add(key)
            tables[name]=(rows,ids)
        for name,spec in schema.items():
            for row in tables[name][0]:
                for key,target in spec.get("refs",{}).items():
                    value=row[key].strip()
                    if not value or value not in tables[target][1]:raise ValueError(f"{name}: unresolved {key}: {value}")
        return {k:len(v[0]) for k,v in tables.items()}
    if __name__=="__main__":
        if len(sys.argv)!=2:raise SystemExit("Usage: python validate.py <folder>")
        try:print(json.dumps(validate(sys.argv[1]),sort_keys=True))
        except (OSError,KeyError,ValueError) as e:raise SystemExit(str(e))
    ''')
def tbl(id,fields,sample,refs=None):
    return dict(id=id,fields=dict(fields),refs=refs or {},sample=sample)
def pack_records(oid,name,desc,workflow,tables,extra=None):
    schema={k:{x:y for x,y in v.items() if x!="sample"} for k,v in tables.items()}
    files={"README.md":f"# {name.replace('_',' ')}\n\n{desc}\n\n{workflow}\n\nStart with blank CSVs in templates/. Synthetic linked examples are in example/. Run `python validate.py example` or point to the directory containing your edited files. CSVs are data, not trusted executable formulas; use a text-safe import mode for external inputs. Never include private client records in a public repository.\n","schema.json":js(schema),"validate.py":RECORDS_VALIDATOR}
    for k,t in tables.items():
        files["templates/"+k]=csvtext(list(t["fields"]));files["example/"+k]=csvtext(list(t["fields"]),t["sample"])
    files.update(extra or {});add(oid,name,desc,files)
pack_records("OP-089","Business_Project_Import_Templates","Linked project and task records for import into a compatible workspace.","Import projects first, then tasks. Create relations manually using Project_ID. This provides neutral CSV data, not a hosted Notion workspace or native integration.",{
 "projects.csv":tbl("Project_ID",[("Project_ID","required"),("Title","required"),("Goal","text"),("Start","date"),("End","date"),("State","enum:planned|active|done")],[["P1","Demo website","Publish a synthetic demo","2026-12-01","2026-12-10","active"]]),
 "tasks.csv":tbl("Task_ID",[("Task_ID","required"),("Project_ID","required"),("Task","required"),("Due","date"),("State","enum:todo|doing|done")],[["T1","P1","Draft test cases","2026-12-05","todo"]],{"Project_ID":"projects.csv"})})
# Printable planner: no user data sent or persisted.
planner='<h1>Weekly work planner</h1><p>Week beginning: __________________</p><section><h2>Three outcomes</h2><ol><li>________________________________</li><li>________________________________</li><li>________________________________</li></ol></section>'
for day in ("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"):
    planner+=f'<section><h2>{day}</h2><p>Priority: _______________________________________</p><p>Actions: ________________________________________</p><p>Evidence or result: _______________________________</p></section>'
planner+='<section><h2>Review</h2><p>What moved forward? __________________________________</p><p>What needs attention next week? ________________________</p></section>'
add("OP-091","Weekly_Printable_Planner","Original printable weekly planner with outcome and review pages.",{"README.md":"# Weekly planner\nOpen planner.html, then print or save to PDF. Nothing is transmitted or stored. Use a pen or annotate a saved local copy.\n","planner.html":page("Weekly planner",planner)})
# Landing page original, no subscription or messaging; demo button scrolls to content.
landing=page("Fieldnote — product landing page",'''<header><strong>FIELDNOTE</strong><nav aria-label="Site"><a href="#features">Features</a> · <a href="#preview">Preview</a></nav></header><section><p class="muted">A practical project journal</p><h1>Keep the work that matters in view.</h1><p>Capture one goal, measure progress and record the decisions behind it. A calm starting point for an independent project.</p><a class="button" href="#preview">Explore the journal</a></section><div class="grid" id="features"><article><h2>Plan</h2><p>Choose a clear result and write the next action.</p></article><article><h2>Build</h2><p>Keep decisions and evidence in one record.</p></article><article><h2>Review</h2><p>Use the weekly checkpoint to improve.</p></article></div><section id="preview"><h2>Sample journal</h2><dl><dt>Goal</dt><dd>Prototype a checklist</dd><dt>Progress</dt><dd>2 of 3 tasks</dd><dt>Next action</dt><dd>Test export</dd></dl><p>This is an original mock product; the template does not include checkout or tracking.</p></section><footer><small>Local demonstration. Replace copy and links before publication.</small></footer>''',css="header{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;align-items:center}header strong{letter-spacing:.12em}nav{font-size:.9rem}main>section:first-of-type{padding:42px 28px;background:#e2f1e8;border:0}main>section:first-of-type h1{max-width:630px}")
add("OP-092","Original_Landing_Page_Kit","Responsive, standalone original landing page with accessible navigation.",{"README.md":"# Fieldnote template\nOpen index.html locally. Edit sample content, colours, and navigation. It is a static demonstration; no payment, analytics, website publishing or customer collection.\n","index.html":landing})
# Accessible UI snippets: actual simple interactions, no framework.
ui_body='''<h1>Fieldnote components</h1><p>Responsive CSS primitives and accessible native controls.</p><section><h2>Metric card</h2><div class="grid"><article><small>Open items</small><h2>8</h2><p class="muted">3 awaiting review</p></article><article><small>Completed</small><h2>12</h2><p class="muted">This example only</p></article></div></section><section><h2>Disclosure</h2><details><summary>Show project information</summary><p>Use native details and summary for a simple collapsible panel.</p></details></section><section><h2>Form layout</h2><form id="example"><label for="title">Task name</label><input id="title" required maxlength="100"><button type="submit">Preview task</button></form><p aria-live="polite" id="message"></p></section><section><h2>Responsive data list</h2><dl><dt>Version</dt><dd>0.1</dd><dt>Status</dt><dd>Prototype</dd></dl></section>'''
ui_script='<script>document.querySelector("#example").addEventListener("submit",e=>{e.preventDefault();document.querySelector("#message").textContent="Preview: "+document.querySelector("#title").value;});</script>'
add("OP-094","Original_UI_Component_Starter","Original CSS cards, grid, form, disclosure and definition list examples.",{"README.md":"# UI component starter\nOpen demo.html. Copy styles.css and use native HTML elements. No dependencies or network. Check your target browser, contrast, keyboard and assistive technology before shipping.\n","styles.css":STYLE,"demo.html":page("UI component starter",ui_body,ui_script)})
# calculators: standalone HTML, same exact kernel also exercised in a separate Node module.
def calculator(title,desc,fields,outputs,kernel,cases,limit):
    labels=''.join(f'<label for="{i}">{html.escape(label)}</label><input id="{i}" type="number" step="any" value="{v}" required>' for i,label,v in fields)
    result=''.join(f'<dt>{html.escape(label)}</dt><dd id="{i}">—</dd>' for i,label in outputs)
    input_ids=[x[0] for x in fields]; out_ids=[x[0] for x in outputs]
    script=kernel+'\nconst fields='+json.dumps(input_ids)+', outputs='+json.dumps(out_ids)+''';
    function render(e){if(e)e.preventDefault();const message=document.getElementById("status");try{const d=Object.fromEntries(fields.map(k=>{let v=document.getElementById(k).value;if(v.trim()==="")throw Error("Complete all fields");return [k,Number(v)]}));const r=calculate(d);for(const k of outputs){if(!Number.isFinite(r[k]))throw Error("Result exceeds numeric limits");document.getElementById(k).textContent=r[k].toLocaleString("en-GB",{maximumFractionDigits:2});}message.textContent="Illustrative results updated."}catch(e){outputs.forEach(k=>document.getElementById(k).textContent="—");message.textContent=e.message;}}
    document.getElementById("calc").addEventListener("submit",render);render();'''
    script='<script>'+script+'</script>'
    body=f'<h1>{html.escape(title)}</h1><p>{html.escape(desc)}</p><section><form id="calc">{labels}<p><button type="submit">Calculate</button></p></form></section><section><h2>Scenario results</h2><dl>{result}</dl><p id="status" aria-live="polite"></p><small>{html.escape(limit)}</small></section>'
    return {"README.md":f"# {title}\n{desc}\n\nOpen index.html locally, enter your own illustrative assumptions and calculate. {limit}\n\nRun `node test.cjs` for kernel test cases.\n","index.html":page(title,body,script),"model.cjs":kernel+"\nmodule.exports={calculate};\n","cases.json":js(cases),"test.cjs":md('''
      const assert=require("node:assert/strict"), fs=require("node:fs"), {calculate}=require("./model.cjs");
      let cases=JSON.parse(fs.readFileSync("cases.json","utf8"));
      for(const c of cases){if(c.error){assert.throws(()=>calculate(c.input));continue}const r=calculate(c.input);for(const [k,v] of Object.entries(c.expected))assert.ok(Math.abs(r[k]-v)<=1e-7*Math.max(1,Math.abs(v)), k+": "+r[k]+" != "+v);}
      console.log(cases.length+" scenario cases passed");
      ''')}
def case(input,expected=None,error=False):
    return {"input":input,**({"error":True} if error else {"expected":expected})}
K="function finite(d){if(!Object.values(d).every(Number.isFinite))throw Error('Enter finite numbers');}\n"
add("OP-099","Engineering_Unit_Conversion","Offline length, area and volume conversion calculator.",calculator("Unit conversion","Convert metre-based illustrative dimensions.",[("length","Length (m)",2),("area","Area (m²)",4),("volume","Volume (m³)",0.5)],[("mm","Millimetres"),("ft","Feet"),("cm2","Square centimetres"),("litres","Litres")],K+"function calculate(d){finite(d);if(Math.min(d.length,d.area,d.volume)<0)throw Error('Use nonnegative dimensions');return {mm:d.length*1000,ft:d.length/0.3048,cm2:d.area*10000,litres:d.volume*1000};}",[case(dict(length=2,area=4,volume=.5),dict(mm=2000,ft=2/.3048,cm2=40000,litres=500)),case(dict(length=0,area=0,volume=0),dict(mm=0,ft=0,cm2=0,litres=0)),case(dict(length=-1,area=0,volume=0),error=True)],"Not a structural, electrical or safety-critical engineering design tool."))
pack_records("OP-769","Creator_Rights_Inventory","Asset rights, permission evidence and publishing-use records.","Record the source and actual rights evidence before reuse; a marked field is not a legal determination. Restrict access to personal or confidential records.",{
 "assets.csv":tbl("Asset_ID",[("Asset_ID","required"),("Title","required"),("Creator","text"),("Source","text"),("Rights_status","enum:unknown|review|cleared|restricted"),("Evidence","text")],[["A1","Original thumbnail","Example creator","Local source","review",""]]),
 "uses.csv":tbl("Use_ID",[("Use_ID","required"),("Asset_ID","required"),("Channel","required"),("Intended_use","required"),("Review_date","date"),("Decision","enum:pending|allow|do_not_use")],[["U1","A1","Demo site","Thumbnail","2026-12-29","pending"]],{"Asset_ID":"assets.csv"})})
add("OP-770","Video_Performance_Scenario","Offline video metric calculator with original publishing checklist.",{**calculator("Video performance","Summarise a single illustrative reporting period.",[("impressions","Impressions",10000),("clicks","Thumbnail clicks",500),("views","Views",800),("minutes","Watch minutes",2000),("subs","Net subscribers gained",12)],[("ctr","Click rate (%)"),("average","Average watch minutes"),("rate","Net subscriber gains per 100 views")],K+"function calculate(d){finite(d);if(['impressions','clicks','views'].some(k=>!Number.isInteger(d[k])||d[k]<0)||!Number.isInteger(d.subs)||d.minutes<0||d.clicks>d.impressions||(d.views===0&&(d.minutes!==0||d.subs!==0)))throw Error('Check counts and denominators');return {ctr:d.impressions?100*d.clicks/d.impressions:0,average:d.views?d.minutes/d.views:0,rate:d.views?100*d.subs/d.views:0}}",[case(dict(impressions=10000,clicks=500,views=800,minutes=2000,subs=12),dict(ctr=5,average=2.5,rate=1.5)),case(dict(impressions=0,clicks=0,views=0,minutes=0,subs=0),dict(ctr=0,average=0,rate=0)),case(dict(impressions=1,clicks=2,views=3,minutes=1,subs=0),error=True)],"Zero denominators display zero as a placeholder; metrics are illustrative and platform definitions may differ."),"publishing-checklist.md":"# Video checklist\n- [ ] Audience and goal\n- [ ] Original script and verified claims\n- [ ] Asset permission evidence\n- [ ] Captions, title, thumbnail and accessibility\n- [ ] Schedule and human review\n- [ ] Record reporting window and metrics\n"})
pack_records("OP-771","Podcast_Production_Workflow","Episode, recording and production asset register with release checklist.","Plan episode scope, consent, edit review, publication and corrections. This pack manages records; it contains no recordings or music.",{
 "episodes.csv":tbl("Episode_ID",[("Episode_ID","required"),("Title","required"),("Record_date","date"),("Release_date","date"),("State","enum:planned|recorded|edited|reviewed|published")],[["E1","Demo episode","2026-12-03","2026-12-08","planned"]]),
 "assets.csv":tbl("Asset_ID",[("Asset_ID","required"),("Episode_ID","required"),("Type","enum:script|recording|transcript|image|other"),("Location","text"),("Rights_review","enum:pending|cleared|restricted")],[["A1","E1","script","local-example.md","pending"]],{"Episode_ID":"episodes.csv"})}, {"episode-outline.md":"# Episode outline\nOpening question; guest introduction and permission; three topics; key sources; summary; transcript/accessibility review; final approval.\n"})
pack_records("OP-772","Newsletter_Editorial_Operations","Newsletter issue, story and audience-metric tracker.","Track issues and editorial approvals. Use aggregate subscriber statistics only. This does not send emails, import contacts or manage consent on external systems.",{
 "issues.csv":tbl("Issue_ID",[("Issue_ID","required"),("Subject","required"),("Send_date","date"),("State","enum:draft|review|scheduled|sent")],[["I1","December demo issue","2026-12-30","draft"]]),
 "stories.csv":tbl("Story_ID",[("Story_ID","required"),("Issue_ID","required"),("Title","required"),("Source","text"),("State","enum:idea|draft|review|ready")],[["S1","I1","A useful technique","Original notes","draft"]],{"Issue_ID":"issues.csv"}),
 "metrics.csv":tbl("Report_ID",[("Report_ID","required"),("Issue_ID","required"),("Delivered","count"),("Clicks","count"),("Unsubscribes","count")],[["M1","I1","0","0","0"]],{"Issue_ID":"issues.csv"})})
pack_records("OP-774","Sponsorship_Deliverables_Manager","Sponsorship offer, deliverable and payment-evidence records.","Record agreed scope, disclosure review, actual delivery and payment status. No advertising, contracting or payments are executed.",{
 "offers.csv":tbl("Offer_ID",[("Offer_ID","required"),("Sponsor","required"),("Currency","required"),("Agreed_fee","money"),("State","enum:proposed|agreed|declined|closed")],[["O1","Example sponsor","GBP","150","proposed"]]),
 "deliverables.csv":tbl("Deliverable_ID",[("Deliverable_ID","required"),("Offer_ID","required"),("Deliverable","required"),("Due","date"),("Disclosure_review","enum:pending|reviewed"),("Delivery","enum:planned|submitted|accepted")],[["D1","O1","Demo video mention","2026-12-30","pending","planned"]],{"Offer_ID":"offers.csv"}),
 "receipts.csv":tbl("Receipt_ID",[("Receipt_ID","required"),("Offer_ID","required"),("Amount","money"),("Received_date","date"),("Evidence","text")],[["R1","O1","0","",""]],{"Offer_ID":"offers.csv"})})
pack_records("OP-775","Digital_SKU_Fulfilment_Register","Product version, distribution and fulfilment test records.","Create one SKU per sellable product and version. Use synthetic orders to test delivery; verify access, refunds and real checkout separately. Do not store customer contact details in a public repository.",{
 "products.csv":tbl("SKU",[("SKU","required"),("Name","required"),("Version","required"),("Price_GBP","money"),("Artifact_SHA256","text"),("State","enum:draft|tested|active|retired")],[["SKU-001","Demo template","0.1","9.99","","draft"]]),
 "fulfilment.csv":tbl("Test_ID",[("Test_ID","required"),("SKU","required"),("Delivery_route","required"),("Test_date","date"),("Result","enum:pending|pass|fail"),("Evidence","text")],[["T1","SKU-001","Local ZIP","2026-12-29","pending",""]],{"SKU":"products.csv"})})
add("OP-776","Creator_Advertising_Reconciliation","Offline aggregate advertising income and fee reconciliation calculator.",calculator("Creator revenue reconciliation","Compare reported gross income, adjustments, payments and expenses for one currency and period.",[("gross","Reported gross (£)",300),("fees","Platform/payment fees (£)",25),("refunds","Refunds/adjustments (£)",5),("paid","Cash paid out (£)",240),("expense","Other costs (£)",30)],[("net","Expected payout (£)"),("difference","Expected less received (£)"),("contribution","Expected contribution after entered costs, before tax (£)")],K+"function calculate(d){finite(d);if(Object.values(d).some(x=>x<0))throw Error('Use nonnegative entries');let net=d.gross-d.fees-d.refunds;return {net,difference:net-d.paid,contribution:net-d.expense}}",[case(dict(gross=300,fees=25,refunds=5,paid=240,expense=30),dict(net=270,difference=30,contribution=240)),case(dict(gross=0,fees=0,refunds=0,paid=0,expense=0),dict(net=0,difference=0,contribution=0)),case(dict(gross=-5,fees=0,refunds=0,paid=0,expense=0),error=True)],"Not an accounting ledger, tax calculation or payout instruction. Use actual statements to investigate differences."))
# A genuine original plugin system example: explicitly allowlisted host hooks only. No loading files by path, no arbitrary execution of user input.
plugin=md(r'''
    """Original static-content hook plugin; text transformation only."""
    import re
    def transform(text):
        clean=re.sub(r"[ \t]+"," ",text)
        return "\n".join(line.strip() for line in clean.splitlines()).strip()
    ''')
host=md(r'''
    """Minimal local CMS example: explicit allowlist of content transforms."""
    import argparse, html, pathlib
    import tidy_plugin
    ALLOWED={"tidy":tidy_plugin.transform}
    def render(title, body, plugin=None):
        if plugin is not None:
            if plugin not in ALLOWED:raise ValueError("Unknown or disallowed plugin")
            body=ALLOWED[plugin](body)
        return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(title)+'</title><main><h1>'+html.escape(title)+'</h1><p>'+html.escape(body).replace("\n","<br>")+'</p></main></html>'
    if __name__=="__main__":
        p=argparse.ArgumentParser();p.add_argument("source",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);p.add_argument("--title",default="Example article");p.add_argument("--plugin",choices=ALLOWED);a=p.parse_args()
        if a.source.resolve()==a.output.resolve():p.error("output cannot overwrite source")
        a.output.write_text(render(a.title,a.source.read_text(encoding="utf-8"),a.plugin),encoding="utf-8")
    ''')
plugin_test=md(r'''
    import unittest, host, tidy_plugin
    class Tests(unittest.TestCase):
        def test_transform(self):self.assertEqual(tidy_plugin.transform(" a  b \n c "),"a b\nc")
        def test_escaping(self):self.assertIn("&lt;script&gt;",host.render("<x>","<script>","tidy"))
        def test_unknown(self):
            with self.assertRaises(ValueError):host.render("a","b","not-allowed")
        def test_plain(self):self.assertIn("x  y",host.render("a","x  y"))
    if __name__=="__main__":unittest.main()
    ''')
add("OP-784","Local_CMS_Plugin_Starter","Original local static-content host with explicit plugin allowlist, text hook and tests.",{"README.md":"# Local CMS plugin starter\nThis is an original Python static-content host, not a WordPress or commercial CMS plugin. Run `python host.py example.txt article.html --plugin tidy`. Only the included allowlisted hook is supported; arbitrary third-party plugins are not sandboxed. Run `python -m unittest -v test_plugin.py`.\n","host.py":host,"tidy_plugin.py":plugin,"test_plugin.py":plugin_test,"example.txt":"An   example article.\n  Review before publishing.\n","plugin.json":js({"id":"tidy","version":"0.1.0","hook":"before_render","interface":"str -> str","permissions":[],"host":"included local static host"})})
# searchable local knowledge base with safe DOM updates and testable pure function.
search_model=md('''
    const DOCS=[{title:"Install",body:"Extract the package into a local folder. Open the README."},{title:"Validate",body:"Run the included test command and record actual results."},{title:"Troubleshoot",body:"Check version, input format and error messages. Keep a safe copy."},{title:"Support",body:"Describe the observed issue, expected outcome and reproduction steps without secrets."}];
    function search(q,docs=DOCS){const terms=q.toLowerCase().trim().split(/\\s+/).filter(Boolean);return docs.filter(d=>terms.every(t=>(d.title+" "+d.body).toLowerCase().includes(t)))}
    ''')
kb_script='<script>'+search_model+'''
    const input=document.querySelector("#query"), list=document.querySelector("#results");
    function render(){list.replaceChildren();const docs=search(input.value);for(const doc of docs){const a=document.createElement("article"),h=document.createElement("h2"),p=document.createElement("p");h.textContent=doc.title;p.textContent=doc.body;a.append(h,p);list.append(a)}document.querySelector("#count").textContent=docs.length+" matching articles";}
    input.addEventListener("input",render);render();
    </script>'''
add("OP-794","Local_Searchable_Knowledge_Base","Offline search UI with original sample articles and unit-tested matching.",{"README.md":"# Searchable knowledge base\nOpen index.html. Edit DOCS in the HTML for your own product. The separate search.cjs is included for testing; keep both copies aligned if editing. No server or customer tracking.\n","index.html":page("Product knowledge base",'<h1>Product knowledge base</h1><label for="query">Search documentation</label><input id="query" type="search" placeholder="Try install or version"><p id="count" aria-live="polite"></p><div id="results"></div>',kb_script),"search.cjs":search_model+"\nmodule.exports={search,DOCS};\n","test.cjs":'const assert=require("node:assert/strict"),{search}=require("./search.cjs");assert.equal(search("").length,4);assert.equal(search("INSTALL").length,1);assert.equal(search("version format").length,1);assert.equal(search("absent").length,0);console.log("4 search tests passed");\n'})
add("OP-748","Savings_Deposit_Scenario","Offline monthly savings contribution and interest scenario model.",calculator("Savings scenario","Explore a hypothetical constant monthly contribution and interest rate.",[("start","Starting amount (£)",1000),("monthly","Monthly contribution (£)",100),("rate","Nominal annual rate (%)",3),("months","Months",12)],[("contributions","Starting amount + contributions (£)"),("balance","Illustrative closing balance (£)"),("interest","Illustrative interest (£)")],K+"function calculate(d){finite(d);if(d.start<0||d.monthly<0||d.rate<0||d.rate>100||!Number.isInteger(d.months)||d.months<0||d.months>1200)throw Error('Invalid scenario range');let balance=d.start;for(let i=0;i<d.months;i++)balance=balance*(1+d.rate/1200)+d.monthly;const contributions=d.start+d.monthly*d.months;if(!Number.isFinite(balance))throw Error('Numeric limit');return {contributions,balance,interest:balance-contributions}}",[case(dict(start=1000,monthly=100,rate=0,months=12),dict(contributions=2200,balance=2200,interest=0)),case(dict(start=1000,monthly=0,rate=12,months=1),dict(contributions=1000,balance=1010,interest=10)),case(dict(start=100,monthly=5,rate=2,months=-1),error=True)],"Hypothetical nominal rate compounded monthly, contributions at month end; excludes tax, fees, inflation and product terms. No recommendation or transaction."))
add("OP-754","Mortgage_Repayment_Scenario","Offline fixed-rate illustrative amortisation and repayment calculator.",calculator("Mortgage repayment scenario","Explore a constant nominal rate and level repayments.",[("principal","Principal (£)",120000),("rate","Nominal annual interest (%)",4),("months","Term (months)",240)],[("monthly","Monthly repayment (£)"),("total","Total illustrative repayment (£)"),("interest","Total illustrative interest (£)")],K+"function calculate(d){finite(d);if(d.principal<0||d.rate<0||d.rate>100||!Number.isInteger(d.months)||d.months<1||d.months>1200)throw Error('Invalid scenario range');let r=d.rate/1200;let monthly=r===0?d.principal/d.months:d.principal*r/(-Math.expm1(-d.months*Math.log1p(r)));let total=monthly*d.months;return {monthly,total,interest:total-d.principal}}",[case(dict(principal=12000,rate=0,months=12),dict(monthly=1000,total=12000,interest=0)),case(dict(principal=1000,rate=12,months=1),dict(monthly=1010,total=1010,interest=10)),case(dict(principal=1000,rate=1,months=0),error=True)],"Educational fixed-rate model, not lender terms or mortgage advice. Excludes fees, changes in rates, taxes and other costs."))
add("OP-759","Startup_Runway_Scenario","Offline simple startup cash burn and runway scenario calculator.",calculator("Startup runway","Use your own hypothetical constant monthly inflows and expenses.",[("cash","Available cash (£)",5000),("inflow","Monthly cash receipts (£)",1000),("outflow","Monthly payments (£)",2000)],[("burn","Monthly net cash burn (£)"),("months","Complete months of cash cover (0 if no net burn)"),("surplus","Monthly cash surplus (£)")],K+"function calculate(d){finite(d);if(Object.values(d).some(x=>x<0))throw Error('Use nonnegative amounts');let burn=d.outflow-d.inflow;return {burn,months:burn>0?Math.floor(d.cash/burn):0,surplus:Math.max(0,-burn)}}",[case(dict(cash=5000,inflow=1000,outflow=2000),dict(burn=1000,months=5,surplus=0)),case(dict(cash=5000,inflow=2000,outflow=1000),dict(burn=-1000,months=0,surplus=1000)),case(dict(cash=-1,inflow=0,outflow=1),error=True)],"Zero cover when no net burn is a not-applicable placeholder. Timing, financing, seasonality and tax are excluded."))
add("OP-787","Conversion_Experiment_Scenario","Offline two-variant conversion comparison calculator.",calculator("Conversion experiment","Compare observed conversion proportions for two test variants.",[("nA","Visits A",1000),("cA","Conversions A",50),("nB","Visits B",1000),("cB","Conversions B",65)],[("rateA","Rate A (%)"),("rateB","Rate B (%)"),("difference","B minus A (percentage points)")],K+"function calculate(d){finite(d);if(!Object.values(d).every(Number.isInteger)||d.nA<1||d.nB<1||d.cA<0||d.cB<0||d.cA>d.nA||d.cB>d.nB)throw Error('Enter valid whole counts with nonzero visits');let rateA=100*d.cA/d.nA,rateB=100*d.cB/d.nB;return {rateA,rateB,difference:rateB-rateA}}",[case(dict(nA=1000,cA=50,nB=1000,cB=65),dict(rateA=5,rateB=6.5,difference=1.5)),case(dict(nA=5,cA=0,nB=2,cB=2),dict(rateA=0,rateB=100,difference=100)),case(dict(nA=0,cA=0,nB=3,cB=2),error=True)],"Descriptive comparison only; not a statistical significance test or causal conclusion."))
def build():
    out={}
    for oid,(name,description,files) in PACKAGES.items():
        folder=ROOT/"products"/oid;folder.mkdir(parents=True,exist_ok=True);p=folder/(oid+"_"+name+".zip");p.write_bytes(archive(files))
        out[oid]={"path":str(p.relative_to(ROOT)),"description":description,"members":sorted(files),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    return out
if __name__=="__main__":print(js(build()),end="")
