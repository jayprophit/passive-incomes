#!/usr/bin/env python3
"""Create a repository-local, non-transactional offer preview and test fulfilment."""
from __future__ import annotations
import csv, hashlib, html, io, json, os, shutil, sys, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"commercial"/"offer-previews"
PILOTS={
"OP-001":("Timesheet and gross-pay tracker","Business","Download the existing public timesheet workbook.","Optional paid guided setup and additional qualified reporting.","Not payroll advice; native Excel and buyer qualification outstanding."),
"OP-010":("Small business finance starter","Business","Download the existing bundle of editable finance workbooks.","Optional paid setup, supported customisation or training after approval.","Native Excel and customer workflow qualification outstanding."),
"OP-011":("Contractor administration starter","Business","Download the existing contractor workbooks and instructions.","Optional paid adaptation to a firm's ordinary administration workflow.","Not safety documentation or operational compliance certification."),
"OP-006":("AI engineering prompt library","Developer","Open the reusable original prompts and examples.","Optional paid guided implementation and team customisation.","Review target AI tool behavior and confidentiality."),
"OP-768":("Creator editorial management kit","Creator","Use the linked original planning and production records.","Optional paid workflow setup and customisation.","Actual creator fit and rights review outstanding."),
"OP-092":("Original landing page starter","Developer","Open the editable original responsive website template.","Optional paid design adaptation and deployment support.","Native device compatibility and actual customer delivery outstanding."),
"OP-784":("Local CMS plugin starter","Developer","Open the original explicit-hook local Python host and plugin.","Optional paid supported extension development.","Not a WordPress or third-party host plugin; verify integration scope."),
"OP-794":("Offline documentation starter","Developer","Open the original local searchable knowledge base.","Optional paid documentation setup, tailoring and support.","Full accessibility and target compatibility outstanding.")
}
def read(path,key):
    with path.open(newline="",encoding="utf-8-sig") as f:return {x[key]:x for x in csv.DictReader(f)}
def manifest_files():
    m={}
    for path in sorted((ROOT/"products/evidence").glob("batch-*-manifest.json")):
        for f,v in json.loads(path.read_text())["files"].items():
            if f in m:raise ValueError("Duplicate artifact manifest")
            m[f]=v
    return m
def offers():
    cat=read(ROOT/"data/passive-incomes-catalog.csv","Opportunity ID or reference");r=read(ROOT/"registry/built-products.csv","Item ID");m=manifest_files();commercial=read(ROOT/"commercial/offer-candidates.csv","offer_id");out=[]
    for oid,(title,category,free,paid,limits) in PILOTS.items():
        source=cat[oid];row=r[oid];proposal=commercial["OFFER-"+oid];prefix="https://github.com/jayprophit/passive-incomes/blob/main/"
        if not row["Artifact or app URL"].startswith(prefix):raise ValueError("Unexpected artifact route")
        path=row["Artifact or app URL"][len(prefix):];artifact=(ROOT/path).resolve()
        if not artifact.is_relative_to(ROOT/"products"/oid) or path not in m:raise ValueError("Invalid artifact path")
        out.append({"id":oid,"title":title,"category":category,"stage":row["Build status"],"public_preview":free,"proposed_paid_value":paid,"limitations":limits,"estimated_price_low_gbp":source["Price low (£)"],"estimated_price_high_gbp":source["Price high (£)"],"test_price_low_gbp":proposal["price_low_gbp"],"test_price_high_gbp":proposal["price_high_gbp"],"offer_id":proposal["offer_id"],"billing_hypothesis":source["Billing unit / model"],"launch_hypothesis":source["Launch estimate"],"artifact_path":path,"sha256":m[path]["sha256"],"bytes":m[path]["bytes"],"checkout":"not enabled","delivery":"local rehearsal only"})
    editions=json.loads((ROOT/"products/evidence/batch-006-delivery-editions.json").read_text())["editions"]
    for item in out:
        edition=editions.get(item["id"])
        if edition:
            if edition["original_artifact"]!=item["artifact_path"] or edition["original_sha256"]!=item["sha256"]:
                raise ValueError("Edition provenance mismatch")
            path=(ROOT/edition["path"]).resolve()
            if not path.is_relative_to(ROOT/"products"/item["id"]/"delivery"):
                raise ValueError("Invalid edition path")
            item.update(delivery_path=edition["path"],delivery_sha256=edition["sha256"],delivery_bytes=edition["bytes"],delivery_edition="0.2")
        else:
            item.update(delivery_path=item["artifact_path"],delivery_sha256=item["sha256"],delivery_bytes=item["bytes"],delivery_edition="original")
    return out
def rehearse(offer,source=None):
    """No real order, checkout, network or customer data; copy one exact ZIP privately."""
    source=Path(source) if source is not None else ROOT/offer["delivery_path"]
    if not source.is_file():raise ValueError("Missing artifact")
    if source.stat().st_size!=offer["delivery_bytes"] or hashlib.sha256(source.read_bytes()).hexdigest()!=offer["delivery_sha256"]:raise ValueError("Artifact hash or byte count mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/Path(offer["delivery_path"]).name;shutil.copyfile(source,dest)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=offer["delivery_sha256"]:raise ValueError("Delivery copy mismatch")
        with zipfile.ZipFile(dest) as z:
            if z.testzip() is not None or any(Path(n).is_absolute() or ".." in Path(n).parts or "\\" in n for n in z.namelist()):raise ValueError("Unsafe package")
            names=z.namelist()
            if not names:raise ValueError("Empty package")
            extract=Path(tmp)/"extract";z.extractall(extract)
            for n in names:
                if not n.endswith("/") and (extract/n).read_bytes()!=z.read(n):raise ValueError("Extraction mismatch")
    return {"receipt":"SIMULATED-"+offer["id"],"artifact_sha256":offer["sha256"],"delivery_sha256":offer["delivery_sha256"],"delivery_path":offer["delivery_path"],"bytes":offer["delivery_bytes"],"archive_entries":len(names),"result":"PASS","scope":"Local synthetic delivery only; not a sale, receipt of payment or actual customer delivery."}
def render(items):
    def esc(x):return html.escape(str(x),quote=True)
    cards=[]
    for item in items:
        path=os.path.relpath(ROOT/item["delivery_path"],OUT).replace(os.sep,"/")
        label="Download licensed delivery edition" if item["delivery_edition"]!="original" else "Download public prototype"
        cards.append(f"""<article class="offer" data-category="{esc(item['category'])}"><div class="meta">{esc(item['category'])} · {item['id']}</div><h2>{esc(item['title'])}</h2><p>{esc(item['public_preview'])}</p><p class="price">Test price: £{esc(item['test_price_low_gbp'])} (proposal)</p><p><strong>Paid service concept:</strong> {esc(item['proposed_paid_value'])}</p><p class="limits">{esc(item['limitations'])}</p><a class="download" href="{esc(path)}" download>{esc(label)}</a></article>""")
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Passive Incomes — product previews</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f7f8f6;color:#192723;font:16px/1.55 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:40px 24px}h1{font-size:clamp(2rem,6vw,3.5rem);line-height:1.1;margin:0 0 16px}h2{font-size:1.3rem;line-height:1.25}.intro{max-width:740px}.filter{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0}button{padding:9px 16px;border:1px solid #b2c6bb;background:white;color:#174d43;border-radius:8px;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#175e51;color:white;border-color:#175e51}button:focus-visible,a:focus-visible{outline:3px solid #bd7724;outline-offset:4px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,295px),1fr));gap:18px}article{background:white;border:1px solid #d1ded7;border-radius:14px;padding:24px;display:flex;flex-direction:column}article[hidden]{display:none}.meta,.limits{color:#4a645a;font-size:.9rem}.price{font-weight:700;color:#155d50}.download{display:inline-block;background:#175e51;color:white;padding:12px 16px;border-radius:8px;text-decoration:none;margin-top:auto;align-self:flex-start}.guide{max-width:760px;margin-top:32px}footer{margin-top:36px;color:#4a645a;font-size:.9rem}</style></head>
<body><main><h1>Product previews</h1><p class="intro">Explore eight existing starter products and their proposed commercial service options. All are available public prototypes. The price ranges are planning estimates, not checkout prices. No purchase or payment is available on this page.</p>
<div class="filter" aria-label="Filter products"><button type="button" data-filter="all" aria-pressed="true">All</button><button type="button" data-filter="Business" aria-pressed="false">Business</button><button type="button" data-filter="Creator" aria-pressed="false">Creator</button><button type="button" data-filter="Developer" aria-pressed="false">Developer</button></div><p id="count" role="status" aria-live="polite">8 previews</p><div class="grid">"""+''.join(cards)+"""</div><section class="guide"><h2>Before any paid launch</h2><p>Review the exact licence packaged with an artifact, target compatibility, buyer feedback, support and approved actual delivery. Existing public prototypes are not exclusive paid assets; a paid offer could provide actual additional setup, support, customisation or a distinct qualified variant.</p></section><footer>Local preview · no checkout, account, analytics, real orders or customer data collection.</footer></main><script>const buttons=[...document.querySelectorAll('[data-filter]')],cards=[...document.querySelectorAll('[data-category]')];for(const b of buttons)b.addEventListener('click',()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));cards.forEach(c=>c.hidden=b.dataset.filter!=='all'&&c.dataset.category!==b.dataset.filter);document.querySelector('#count').textContent=cards.filter(c=>!c.hidden).length+' previews';});</script></body></html>\n"""
def build():
    items=offers();OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"offers.json").write_text(json.dumps(items,indent=2,ensure_ascii=False)+"\n")
    (OUT/"index.html").write_text(render(items))
    receipts=[rehearse(x) for x in items]
    (OUT/"simulated-delivery-evidence.json").write_text(json.dumps({"scope":"No network, payment or real customer fulfilment", "tests":receipts},indent=2)+"\n")
    print(f"PASS: {len(items)} local offer previews and {len(receipts)} simulated deliveries")
if __name__=="__main__":build()
