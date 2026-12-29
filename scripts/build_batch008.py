#!/usr/bin/env python3
"""Batch 008 generator: contract packs, full-stack apps, visual/audio/video assets and blueprints for OP-796..OP-815."""
from __future__ import annotations
import ast, csv, hashlib, io, json, math, random, re, shutil, struct, zipfile, zlib
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
EVIDENCE = PRODUCTS / "evidence"
DATE = "2026-12-29"

# import reusable stdlib asset helpers from build_creative_assets
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_creative_assets import png_bytes, wav_bytes, osc, mix, pad_to, noise_burst, silence


def write_zip(path: Path, files: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(files.items()):
            if isinstance(content, str): content = content.encode("utf-8")
            z.writestr(name, content)
    return path


def readme(title, desc, contents, qualification, licence_line="MIT (inherits Passive Incomes repository licence)."):
    return f"""# {title}\n\n## What this is\n\n{desc}\n\n## Contents\n\n{contents}\n\n## Qualification and limits\n\n{qualification}\n\n## Licence\n\n{licence_line}\n"""


# --------------------------------------------------------------------------
# Contract template packs OP-796..OP-802
# --------------------------------------------------------------------------
def contract_pack(op, slug, title, scope, sections, checklist):
    folder = f"op-{op[3:]}-{slug}"
    head = "CLIENT SERVICES AGREEMENT TEMPLATE — GENERAL STARTER (NOT LEGAL ADVICE)"
    body = f"""# {title}\n\n> GENERAL STARTER TEMPLATE — NOT LEGAL ADVICE. Have a qualified lawyer review and adapt this document for your jurisdiction, parties and transaction before use.\n\n**Scope note:** {scope}\n\nReplace every `[PLACEHOLDER]` and delete options that do not apply.\n\n""" + "\n\n".join(sections) + "\n"
    start = f"""# Start here — {op} {title}\n\n1. Read this file and the disclaimer before editing.\n2. Copy the template into a private folder for each engagement.\n3. Replace every bracketed placeholder with verified facts.\n4. Decide the governing law, payment terms, liability position and IP ownership with a qualified adviser.\n5. Keep a signed final version and any attachments.\n\n**Not legal advice.** Templates are general starting points, not a substitute for jurisdiction-specific legal review.\n"""
    files = {
        f"{folder}/README.md": readme(f"{op} — {title}", scope, "`START_HERE.md`, `templates/agreement_template.md`, `templates/summary_sheet.html`, `checklist.md`, `DISCLAIMER.txt`, `manifest.json`.", "Original general starter template; not legal advice, not reviewed by a lawyer for your jurisdiction, and not a commercial release. Rights, enforceability, consumer, tax and data-protection rules require professional review."),
        f"{folder}/START_HERE.md": start,
        f"{folder}/templates/agreement_template.md": body,
        f"{folder}/templates/summary_sheet.html": f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — summary sheet</title><style>body{{font-family:system-ui;max-width:760px;margin:24px auto;padding:0 16px;line-height:1.5}}input,textarea{{width:100%;padding:8px;margin:4px 0 12px;box-sizing:border-box}}label{{font-weight:600}}small{{color:#555}}</style></head><body><h1>{title}</h1><p><strong>General starter — not legal advice.</strong> Use this summary sheet to capture the deal points before preparing the full agreement. Review all terms with a qualified adviser.</p><form><label for="parties">Parties</label><input id="parties" name="parties"><label for="services">Services / deliverables</label><textarea id="services" name="services" rows="3"></textarea><label for="fees">Fees and payment schedule</label><textarea id="fees" name="fees" rows="2"></textarea><label for="dates">Key dates and term</label><input id="dates" name="dates"><label for="ip">Intellectual property position</label><textarea id="ip" name="ip" rows="2"></textarea><label for="notes">Other agreed points</label><textarea id="notes" name="notes" rows="3"></textarea></form><p><small>Print or save locally. This page sends no data anywhere.</small></p></body></html>',
        f"{folder}/checklist.md": "# Pre-signature checklist\n\n" + "\n".join(f"- [ ] {x}" for x in checklist) + "\n",
        f"{folder}/DISCLAIMER.txt": "NOT LEGAL ADVICE. General template only. Laws differ by jurisdiction and change over time. Obtain qualified legal advice before using this document for a real transaction. No lawyer-client relationship is created.\n",
        f"{folder}/manifest.json": json.dumps({"pack": op, "title": title, "version": "0.1.0", "date": DATE, "files": ["README.md", "START_HERE.md", "templates/agreement_template.md", "templates/summary_sheet.html", "checklist.md", "DISCLAIMER.txt"]}, indent=2),
    }
    artifact = f"{op}_{title.replace(' ', '_').replace('/', '').replace('&', 'and')}.zip"
    # shorten artifact names predictable
    artifact = f"{op}_{slug.title().replace('-', '_')}_Template_Pack.zip"
    return write_zip(PRODUCTS / op / artifact, files), artifact


def build_contracts():
    base_sections = [
        "## 1. Parties and effective date\n\nThis agreement is made between [PARTY A LEGAL NAME] of [ADDRESS] and [PARTY B LEGAL NAME] of [ADDRESS] on [EFFECTIVE DATE].",
        "## 2. Services / purpose\n\nThe Supplier will provide: [DESCRIBE SERVICES AND DELIVERABLES].\n\nOut of scope: [LIST EXCLUSIONS]. Changes require a written scope-change note signed by both parties.",
        "## 3. Fees and payment\n\nFees: [CURRENCY AND AMOUNT / RATE]. Payment terms: [DUE DATE]. Invoices and expenses: [REQUIREMENTS]. Late-payment treatment: [TERMS — obtain legal/tax advice].",
        "## 4. Term and termination\n\nStart date: [DATE]. Term: [DURATION / END DATE]. Either party may terminate as follows: [NOTICE AND CONSEQUENCES]. Obligations that survive termination: [LIST].",
        "## 5. Confidentiality and data\n\nEach party will protect confidential information received from the other and use it only for this engagement. Personal data handling: [DESCRIBE ROLES, LAWFUL BASIS AND SECURITY — obtain advice].",
        "## 6. Intellectual property\n\nOwnership and licence of deliverables and pre-existing materials: [DESCRIBE — e.g. upon full payment, Supplier assigns [SPECIFIED RIGHTS] while retaining pre-existing tools and third-party materials]. Third-party materials: [LIST LICENCES].",
        "## 7. Warranties and liability\n\nEach party warrants it has authority to enter this agreement. Liability position: [DESCRIBE — obtain legal advice]. Nothing in this template limits rights that cannot lawfully be limited.",
        "## 8. Governing law and disputes\n\nGoverning law and courts: [JURISDICTION]. Before proceedings, the parties will try to resolve disputes by [ESCALATION PROCESS].",
        "## 9. General\n\nThis document and its attachments form the agreement between the parties. Amendments must be in writing. Signatures: [NAME, ROLE, DATE].",
    ]
    packs = [
        ("OP-796", "client-services-agreement", "Client Services Agreement Template Pack", "A general starter agreement for freelance or agency client services.", base_sections, ["Parties correctly identified", "Services, deliverables and exclusions listed", "Fees, taxes and payment dates verified", "IP ownership and pre-existing materials stated", "Confidentiality and data handling addressed", "Term, termination and liability reviewed by a qualified adviser", "Governing law and dispute route selected", "Signed copy and attachments stored"]),
        ("OP-797", "mutual-nda", "Mutual NDA and Confidentiality Agreement Template Pack", "General mutual and one-way confidentiality agreement starters for early discussions.", [
            "## 1. Parties\n\nBetween [PARTY A] and [PARTY B], effective [DATE].",
            "## 2. Confidential information\n\nConfidential information means non-public information disclosed for [PURPOSE] in written, electronic or oral form and identified as confidential or reasonably understood as confidential. Exclusions: [PUBLIC, PREVIOUSLY KNOWN, INDEPENDENTLY DEVELOPED, LAWFULLY RECEIVED — tailor with advice].",
            "## 3. Obligations\n\nThe Receiving Party will use the information only for [PURPOSE], protect it with reasonable care, limit access to personnel who need it, and not disclose it except as required by law with notice where lawful.",
            "## 4. Term\n\nConfidentiality obligations last for [DURATION] from disclosure. Return or destruction on written request: [PROCESS].",
            "## 5. No licence / no warranty\n\nNothing transfers intellectual property rights or obliges either party to enter a further agreement. Information is provided as-is.",
            "## 6. Governing law\n\nGoverning law and courts: [JURISDICTION]. Signatures: [NAMES, ROLES, DATES].",
        ], ["Purpose clearly stated", "Definition and exclusions reviewed", "Duration agreed", "Return/destruction process agreed", "Governing law reviewed", "One-way vs mutual version selected"]),
        ("OP-798", "website-contract", "Website Design and Development Contract Template Pack", "General starter contract for website design and build projects.", base_sections + [
            "## 10. Website-specific schedule\n\nPages/features: [LIST]. Milestones: [DATES/PAYMENTS]. Client content and approvals: [DEADLINES]. Hosting/domain/third-party services: [PROVIDER AND PAYMENT]. Revisions included: [NUMBER]. Support after launch: [SCOPE AND PERIOD]. Security and backups: [RESPONSIBILITIES].",
        ], ["Scope, pages and revisions defined", "Milestones and payment triggers agreed", "Client content and approval deadlines agreed", "Third-party hosting/domain/plugin licences identified", "Post-launch support and handover defined", "Data protection and security roles reviewed", "IP and third-party component licences reviewed"]),
        ("OP-799", "subcontractor-agreement", "Subcontractor Agreement and Statement-of-Work Template Pack", "General starter subcontractor agreement with statement of work for construction and site work.", base_sections + [
            "## 10. Subcontractor schedule\n\nSite/project: [SITE]. Work scope: [SOW]. Rates: [RATES]. Programme and milestones: [DATES]. Health and safety responsibilities: [SITE RULES AND TRAINING REQUIREMENTS — not a safety certification]. Insurance: [POLICIES AND LIMITS TO VERIFY]. Variations: written instruction from [AUTHORISED PERSON] before work.",
        ], ["Site, scope and exclusions clearly defined", "Rates, dayworks and variation process agreed", "Programme and payment milestones agreed", "Insurance and licences verified by adviser", "Health and safety responsibilities reviewed by qualified professional", "This template does not certify safety compliance", "Subcontractor identity and authority checks completed"]),
        ("OP-800", "licensing-agreement", "Licensing and Commercial-Use Agreement Template Pack", "General starter licensing templates for creative, software and design assets.", base_sections + [
            "## 10. Licence schedule\n\nLicensed material: [DESCRIBE AND LINK ASSET REVISION]. Licence scope: [PERSONAL / TEAM / COMMERCIAL / EXTENDED]. Territory: [WORLDWIDE / LIMITED]. Term: [PERPETUAL / DURATION]. Fees: [AMOUNT]. Attribution: [REQUIRED/NOT REQUIRED]. Restrictions: [NO RESALE AS STANDALONE ASSET, NO UNLAWFUL USE, ETC — seek advice]. Licencee count: [NUMBER OF SEATS].",
        ], ["Licensed materials and exact version identified", "Scope/seat count/territory/term agreed", "Third-party components and licences checked", "Restrictions and attribution rules stated", "Refund and termination treatment reviewed", "Tax/VAT treatment checked"]),
        ("OP-801", "privacy-terms-refund", "Privacy Policy, Terms of Service and Refund Policy Template Pack", "General starter policies for small online businesses and digital products.", [
            "## Privacy notice starter\n\nWho we are: [ENTITY AND CONTACT]. Data we collect: [LIST]. Purposes and lawful bases: [LIST — obtain advice]. Sharing/processors: [LIST]. Transfers: [SAFEGUARDS]. Retention: [PERIODS]. Rights and complaints: [CONTACT AND SUPERVISORY AUTHORITY]. Cookies: [TOOLS/PURPOSES]. Security: [MEASURES]. Last updated: [DATE].",
            "## Terms of service starter\n\nScope and eligibility: [DESCRIBE]. Products, prices and licence: [DESCRIBE]. User obligations: [ACCEPTABLE USE]. Intellectual property: [OWNERSHIP/LICENCE]. Acceptable use and suspension: [TERMS]. Liability: [REVIEW WITH ADVISER]. Changes: [PROCESS]. Governing law: [JURISDICTION].",
            "## Refund policy starter\n\nDigital files are delivered immediately. [STATE LAUNCH/REFUND POLICY]. If a file is faulty or not as described, contact [EMAIL] within [DAYS]; we will correct or refund where required by law. Statutory rights are unaffected. Exclusions: [REVIEW]. Processing time: [DAYS].",
        ], ["Business identity and contact details inserted", "Data map and lawful bases reviewed", "Processor and international transfer details reviewed", "Cookie/tracking tools matched to notice", "Consumer and statutory rights reviewed", "Jurisdiction and dispute terms reviewed", "Publish date and review date recorded"]),
        ("OP-802", "freelance-proposal-pack", "Freelance Quote, Proposal and Scope-Change Template Pack", "Reusable proposal, quote, assumptions and change-order templates for freelancers and small agencies.", [
            "## Proposal starter\n\nClient: [NAME]. Problem and objective: [DESCRIBE]. Proposed approach: [DELIVERABLES]. Timeline: [MILESTONES]. Price options: [OPTION A/B/C]. Assumptions: [LIST]. Exclusions: [LIST]. Validity: [DAYS]. Next step: [SIGN/ACCEPT/PAY DEPOSIT].",
            "## Quote worksheet\n\n| Item | Description | Quantity | Unit | Rate | Amount |\n|---|---|---:|---|---:|---:|\n| 1 | [ITEM] | 1 | [HOUR/DAY/PACK] | £[RATE] | £[AMOUNT] |\n\nSubtotal: £[AMOUNT]. Tax: [SEEK TAX ADVICE]. Total: £[AMOUNT].",
            "## Scope-change note\n\nProject: [NAME]. Change requested: [DESCRIBE]. Reason: [WHY]. Cost impact: £[AMOUNT]. Time impact: [DAYS]. New delivery date: [DATE]. Approved by client: [NAME/DATE]. Supplier: [NAME/DATE].",
        ], ["Client and outcome clearly stated", "Deliverables and exclusions explicit", "Pricing and payment milestones checked", "Assumptions require client sign-off", "Scope-change approval process agreed", "No guaranteed earnings or outcomes claimed"]),
    ]
    out = []
    for op, slug, title, scope, sections, checklist in packs:
        out.append(contract_pack(op, slug, title, scope, sections, checklist))
    return out  # list of (path, artifact name)


# --------------------------------------------------------------------------
# Visual, audio, video and blueprint packs
# --------------------------------------------------------------------------
def svg_card(title, body, w=640, h=480):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#f5f7fb"/>{body}</svg>'


def preview_html(title, files):
    imgs = "".join(f'<figure><img src="{n}" alt="{Path(n).stem}"><figcaption>{Path(n).name}</figcaption></figure>' for n in sorted(files) if n.lower().endswith((".svg", ".png")))
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>body{{font-family:system-ui;padding:20px;background:#f4f6fa}}figure{{display:inline-block;width:180px;margin:8px;vertical-align:top;background:#fff;border:1px solid #d8dee9;padding:6px}}img{{width:100%;background:#eee}}figcaption{{font-size:11px;color:#555}}</style></head><body><h1>{title}</h1><p>Original generated starter assets. Review style, dimensions and licence before use.</p>{imgs}</body></html>'


def build_visual_packs():
    out = []
    # OP-805 construction/trade stock pack
    folder = "op-805-construction-trade-stock"
    files = {}
    icons = {
        "hard-hat": '<path d="M120 290 Q120 180 320 160 Q520 180 520 290 Z" fill="#f6c445" stroke="#7c520c" stroke-width="10"/><rect x="100" y="290" width="440" height="55" rx="18" fill="#f6c445" stroke="#7c520c" stroke-width="10"/><path d="M240 180 Q320 130 400 180" fill="none" stroke="#7c520c" stroke-width="10"/>',
        "cone": '<polygon points="320,100 440,430 200,430" fill="#f26b38" stroke="#8a2f14" stroke-width="10"/><rect x="170" y="430" width="300" height="42" rx="12" fill="#f26b38" stroke="#8a2f14" stroke-width="10"/><rect x="258" y="210" width="124" height="58" fill="#fff" opacity=".9"/>',
        "wrench": '<path d="M180 430 L390 220 Q360 140 440 90 Q540 140 500 240 L430 240 L470 280 L260 490 Z" fill="#9fb7d9" stroke="#1f3864" stroke-width="10"/>',
        "crane": '<rect x="190" y="430" width="50" height="170" fill="#f6c445" stroke="#7c520c" stroke-width="8"/><path d="M215 160 L640 250 L630 290 L215 220 Z" fill="#f6c445" stroke="#7c520c" stroke-width="8"/><line x1="590" y1="275" x2="590" y2="400" stroke="#1f3864" stroke-width="8"/><rect x="550" y="400" width="80" height="58" fill="#9fb7d9" stroke="#1f3864" stroke-width="8"/>',
        "trowel": '<polygon points="160,320 430,240 500,330 230,430" fill="#9fb7d9" stroke="#1f3864" stroke-width="10"/><path d="M420 270 Q580 230 600 140" fill="none" stroke="#7c520c" stroke-width="28" stroke-linecap="round"/>',
        "brick-wall": '<g fill="#c97b4a" stroke="#7b4220" stroke-width="8">' + ''.join(f'<rect x="{(i%4)*120+60}" y="{(i//4)*78+130}" width="112" height="70" rx="6"/>' for i in range(16)) + '</g>',
        "floor-plan": '<rect x="100" y="100" width="440" height="320" fill="#fff" stroke="#1f3864" stroke-width="12"/><line x1="320" y1="100" x2="320" y2="280" stroke="#1f3864" stroke-width="10"/><line x1="320" y1="280" x2="540" y2="280" stroke="#1f3864" stroke-width="10"/><rect x="140" y="140" width="90" height="60" fill="#ddebf7" stroke="#1f3864" stroke-width="6"/>',
        "milestone": '<polygon points="320,90 400,170 320,250 240,170" fill="#4db6ac" stroke="#14635d" stroke-width="10"/><rect x="308" y="250" width="24" height="180" fill="#1f3864"/>',
    }
    for name, body in icons.items():
        files[f"{folder}/svg/{name}.svg"] = svg_card("", body, 640, 540)
    # 4 procedural PNG backgrounds
    def make_bg(style):
        def fn(x, y, w, h):
            if style == "blueprint":
                return (18, 48, 96) if x % 32 and y % 32 else (70, 120, 190)
            if style == "site":
                yy = y / h
                sky = (130 + 80 * yy, 180 + 40 * yy, 235 - 20 * yy)
                if y > h * 0.7 + math.sin(x / 80) * 14: return (88, 84, 78)
                if abs(x - w * .65) < 8 and y > h * .25: return (246, 196, 69)
                return sky
            if style == "safety":
                return (245, 158, 11) if (x // 40 + y // 40) % 2 == 0 else (23, 32, 51)
            return (40 + x * .08, 70 + y * .1, 120 - y * .04)
        return fn
    for i, style in enumerate(["blueprint", "site", "safety", "gradient"]):
        files[f"{folder}/png/{style}_background_960x540.png"] = png_bytes(960, 540, make_bg(style))
    files[f"{folder}/preview.html"] = preview_html("OP-805 Construction & Trade Stock Pack", [k.split(folder + "/")[1] for k in files if k.endswith((".svg", ".png"))])
    files[f"{folder}/README.md"] = readme("OP-805 — Construction and trade stock illustration pack", "Original generated vector icons and procedural PNG backgrounds for construction, trade and site-administration promotion.", "`svg/` 8 illustrations; `png/` 4 backgrounds (960×540); `preview.html`.", "Original starter visuals; review styling, accessibility, contrast, dimensions and brand fit. Not tested in print or design software; no third-party IP.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-805", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-805" / "OP-805_Construction_and_Trade_Stock_Pack.zip", files), "OP-805_Construction_and_Trade_Stock_Pack.zip"))

    # OP-806 social media/listing templates
    folder = "op-806-social-listing-templates"; files = {}
    for name, title, sub in [("square_promo", "YOUR HEADLINE", "Offer / price / CTA"), ("story_promo", "NEW THIS WEEK", "Tap to learn more"), ("product_listing", "PRODUCT NAME", "Price · features · CTA"), ("testimonial", "WHAT CLIENTS SAY", "Add a permitted quote here")]:
        w, h = (1080, 1080) if name != "story_promo" else (1080, 1920)
        files[f"{folder}/svg/{name}.svg"] = svg_card(title, f'<rect width="{w}" height="{h}" fill="#17345f"/><rect x="60" y="60" width="{w-120}" height="{h-120}" rx="36" fill="none" stroke="#7fb3ff" stroke-width="8"/><text x="{w/2}" y="{h/2-40}" text-anchor="middle" font-family="Arial" font-size="{int(w*0.075)}" font-weight="bold" fill="#fff">{title}</text><text x="{w/2}" y="{h/2+50}" text-anchor="middle" font-family="Arial" font-size="{int(w*0.035)}" fill="#cfe0ff">{sub}</text>', w, h)
    files[f"{folder}/html/editable_listing_card.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Listing card template</title><style>body{{font-family:system-ui;background:#f4f6fa;padding:20px}}.card{{max-width:520px;margin:auto;background:#17345f;color:#fff;padding:36px;border-radius:24px}}.card input,.card textarea{{width:100%;padding:8px;margin:4px 0 12px;box-sizing:border-box}}.cta{{display:inline-block;background:#f6c445;color:#172033;padding:10px 18px;border-radius:999px;font-weight:700}}</style></head><body><div class="card"><h1>Product listing starter</h1><label for="title">Headline</label><input id="title" value="Product name"><label for="desc">Description</label><textarea id="desc" rows="3">Short benefit-led description</textarea><span class="cta">Call to action</span></div><p style="text-align:center">Open locally in a browser, edit text and screenshot/print. Replace before use.</p></body></html>'
    for i, style in enumerate(["posts_blue", "posts_gold", "listing_clean"]):
        files[f"{folder}/png/{style}_preview_1080x1080.png"] = png_bytes(1080, 1080, lambda x, y, w, h, i=i: ((23 + i * 50 + x * .02) % 255, (52 + i * 40 + y * .03) % 255, (100 - i * 10) % 255))
    files[f"{folder}/preview.html"] = preview_html("OP-806 Social & Listing Templates", [k.split(folder + "/")[1] for k in files if k.endswith((".svg", ".png"))])
    files[f"{folder}/README.md"] = readme("OP-806 — Social media and product listing image template pack", "Editable SVG and HTML/CSS layouts plus PNG previews for social posts, stories and product listings.", "`svg/` 4 layout templates; `html/` editable listing card; `png/` 3 preview backgrounds; `preview.html`.", "Original starter layouts; check platform image sizes, text contrast, accessibility and brand fit. No claims about platform compatibility or conversion results.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-806", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-806" / "OP-806_Social_and_Listing_Image_Template_Pack.zip", files), "OP-806_Social_and_Listing_Image_Template_Pack.zip"))

    # OP-807 UI icon & dashboard component pack
    folder = "op-807-ui-dashboard-kit"; files = {}
    icon_names = ["home", "calendar", "users", "file", "search", "filter", "download", "settings", "check", "alert", "chart", "menu"]
    for i, name in enumerate(icon_names):
        files[f"{folder}/icons/{name}.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#1f3864" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="40" height="40" rx="10"/><circle cx="24" cy="24" r="{6+i%3*2}"/><line x1="24" y1="14" x2="24" y2="34"/><line x1="14" y1="24" x2="34" y2="24"/></svg>'
    files[f"{folder}/css/components.css"] = ":root{--navy:#1f3864;--accent:#2f6fed;--bg:#f4f6fa;--card:#fff;--line:#d8dee9;--ink:#172033;--muted:#5b6577}*{box-sizing:border-box}body{margin:0;font-family:system-ui;background:var(--bg);color:var(--ink);padding:16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}.card .num{font-size:1.6rem;font-weight:700;color:var(--navy)}.pill{display:inline-block;padding:3px 10px;border-radius:999px;background:#ddebf7;color:var(--navy);font-size:.8rem}.btn{border:0;border-radius:10px;padding:10px 14px;background:var(--accent);color:#fff;font-weight:650;min-height:44px}table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}th,td{padding:9px;border-bottom:1px solid var(--line);text-align:left}@media(prefers-color-scheme:dark){:root{--bg:#10141c;--card:#171d29;--line:#2a3446;--ink:#e9eef7;--muted:#a9b4c6}table{background:var(--card)}}"
    files[f"{folder}/html/demo.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UI dashboard component demo</title><link rel="stylesheet" href="../css/components.css"></head><body><h1>Dashboard components</h1><div class="grid"><div class="card"><div class="num">12</div><div>Active items</div><span class="pill">Ready</span></div><div class="card"><div class="num">3</div><div>Due soon</div><span class="pill">Review</span></div><div class="card"><button class="btn" type="button">Primary action</button></div></div><h2>Sample table</h2><table><thead><tr><th>Name</th><th>Status</th><th>Date</th></tr></thead><tbody><tr><td>Example</td><td><span class="pill">Open</span></td><td>2026-12-29</td></tr></tbody></table></body></html>'
    files[f"{folder}/README.md"] = readme("OP-807 — UI icon and dashboard component pack", "Standalone SVG icons and CSS/HTML dashboard components with light/dark tokens and demo.", "`icons/` 12 SVG icons; `css/components.css`; `html/demo.html`; `README.md`.", "Original starter components; not a full design system. Test keyboard, screen-reader, contrast and browser support before release.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-807", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-807" / "OP-807_UI_Icon_and_Dashboard_Component_Pack.zip", files), "OP-807_UI_Icon_and_Dashboard_Component_Pack.zip"))
    return out


def build_audio_video_blueprints():
    out = []
    # OP-808 podcast/short-form sound pack
    folder = "op-808-podcast-shortform-audio"; files = {}
    sfx = {
        "intro_sting.wav": mix(osc("sine", 523.25, 523.25, 0.22, 0.35), pad_to(osc("sine", 783.99, 783.99, 0.24, 0.3), 0.24)),
        "outro_sting.wav": mix(osc("sine", 659.25, 659.25, 0.2, 0.3), pad_to(osc("sine", 440, 440, 0.32, 0.28), 0.3)),
        "transition_whoosh.wav": noise_burst(0.35, 0.55, 2.0, 0.02, seed=42),
        "notification_pop.wav": osc("sine", 900, 1400, 0.12, 0.4, 0.002, 0.02, 0.2, 0.04),
        "success_chime.wav": mix(osc("sine", 1046.5, 1046.5, 0.18, 0.28), pad_to(osc("sine", 1318.5, 1318.5, 0.24, 0.25), 0.2)),
        "error_buzz.wav": osc("square", 150, 110, 0.3, 0.25, 0.004, 0.05, 0.7, 0.06),
        "camera_shutter_soft.wav": noise_burst(0.08, 0.35, 35, 0.65, seed=9),
        "typing_tick.wav": noise_burst(0.035, 0.2, 80, 0.8, seed=15),
        "reveal_sweep.wav": osc("saw", 220, 880, 0.4, 0.25, 0.01, 0.06, 0.6, 0.1),
        "attention_ping.wav": osc("triangle", 1175, 1175, 0.3, 0.3, 0.002, 0.04, 0.3, 0.1),
    }
    for n, s in sfx.items(): files[f"{folder}/sfx/{n}"] = wav_bytes(s)
    def loop_bed(dur=3.0, base=110.0):
        n = int(44100 * dur); out = []
        for i in range(n):
            t = i / 44100; edge = min(1.0, i / (0.12 * 44100), (n - i) / (0.12 * 44100))
            out.append(edge * (0.28 * math.sin(2 * math.pi * base * t) + 0.18 * math.sin(2 * math.pi * base * 1.5 * t) + 0.1 * math.sin(2 * math.pi * base * 2 * t)))
        return out
    files[f"{folder}/beds/soft_music_bed_3s.wav"] = wav_bytes(loop_bed(3.0, 130.81))
    files[f"{folder}/beds/tense_music_bed_3s.wav"] = wav_bytes(loop_bed(3.0, 98.0))
    files[f"{folder}/beds/upbeat_music_bed_3s.wav"] = wav_bytes(loop_bed(3.0, 164.81))
    files[f"{folder}/cue_sheet.csv"] = "file,type,suggested_use,duration_hint\n" + "\n".join(f"{n},sfx,short-form transition or UI cue,short" for n in sorted(sfx)) + "\nsoft_music_bed_3s.wav,bed,quiet speech intro/outro,3s\ntense_music_bed_3s.wav,bed,suspense reveal,3s\nupbeat_music_bed_3s.wav,bed,energetic montage,3s\n"
    files[f"{folder}/README.md"] = readme("OP-808 — Podcast and short-form video sound pack", "Original synthesized short SFX, transitions and music beds for podcasts and short-form video.", "`sfx/` 10 WAV effects; `beds/` 3 WAV music beds; `cue_sheet.csv`.", "Original synthesized PCM WAV (44.1 kHz mono 16-bit). Not auditioned, mixed, mastered or loudness-normalised; check levels and loop seams before publishing.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-808", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-808" / "OP-808_Podcast_and_Short_Form_Sound_Pack.zip", files), "OP-808_Podcast_and_Short_Form_Sound_Pack.zip"))

    # OP-809 ambient loops
    folder = "op-809-ambient-loop-pack"; files = {}
    def ambient(dur, notes, noise=0.0, lfo=0.25, seed=1):
        n = int(44100 * dur); rng = random.Random(seed); out = []; lp = 0.0
        for i in range(n):
            t = i / 44100; edge = min(1.0, i / (0.2 * 44100), (n - i) / (0.2 * 44100))
            v = sum(math.sin(2 * math.pi * f * t) for f in notes) / len(notes)
            if noise:
                white = rng.uniform(-1, 1); lp += 0.12 * (white - lp); v += noise * lp
            out.append(edge * 0.35 * v * (0.75 + lfo * math.sin(2 * math.pi * 0.33 * t)))
        return out
    loops = {
        "calm_pad_4s.wav": ambient(4.0, [110, 164.81, 220, 277.18]),
        "deep_drone_4s.wav": ambient(4.0, [55, 82.41, 110], lfo=0.15),
        "focus_pulse_4s.wav": ambient(4.0, [130.81, 196, 261.63, 329.63], lfo=0.5),
        "rain_texture_4s.wav": ambient(4.0, [82.41, 123.47], noise=0.8, lfo=0.08, seed=5),
        "night_sky_4s.wav": ambient(4.0, [98, 146.83, 196, 293.66], lfo=0.2),
        "warm_keys_4s.wav": ambient(4.0, [174.61, 220, 261.63, 349.23], lfo=0.3),
    }
    for n, s in loops.items(): files[f"{folder}/loops/{n}"] = wav_bytes(s)
    files[f"{folder}/README.md"] = readme("OP-809 — Ambient background music loop pack", "Six original synthesized ambient loops (pads, drone, pulse, rain texture, night sky, warm keys) for games, video and apps.", "`loops/` six WAV files, each 4 seconds, 44.1 kHz 16-bit mono.", "Original synthesized PCM WAV. Not professionally mixed/mastered; loop seams and musical quality require human review before commercial use.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-809", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-809" / "OP-809_Ambient_Background_Music_Loop_Pack.zip", files), "OP-809_Ambient_Background_Music_Loop_Pack.zip"))

    # OP-810 short-form video caption/thumbnail templates
    folder = "op-810-shortform-video-templates"; files = {}
    files[f"{folder}/svg/thumbnail_hook.svg"] = svg_card("HOOK TEXT HERE", '<rect width="640" height="360" fill="#101b36"/><text x="320" y="150" text-anchor="middle" font-family="Arial" font-size="46" font-weight="bold" fill="#fff">YOUR HOOK</text><text x="320" y="210" text-anchor="middle" font-family="Arial" font-size="22" fill="#8fb7ff">Small supporting line</text><rect x="230" y="255" width="180" height="50" rx="25" fill="#f6c445"/><text x="320" y="287" text-anchor="middle" font-family="Arial" font-size="18" font-weight="bold" fill="#172033">Watch now</text>', 640, 360)
    files[f"{folder}/svg/caption_frame.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><rect width="1080" height="1920" fill="#0e1630"/><rect x="80" y="70" width="920" height="1250" rx="32" fill="#1b2b55" stroke="#7fb3ff" stroke-width="6"/><text x="540" y="180" text-anchor="middle" font-family="Arial" font-size="34" fill="#cfe0ff">Vertical video safe area</text><rect x="110" y="1480" width="860" height="110" rx="20" fill="#0b1224" opacity=".9"/><text x="540" y="1548" text-anchor="middle" font-family="Arial" font-size="40" font-weight="bold" fill="#fff">CAPTION TEXT HERE</text><rect x="310" y="1660" width="460" height="76" rx="38" fill="#f6c445"/><text x="540" y="1708" text-anchor="middle" font-family="Arial" font-size="26" font-weight="bold" fill="#172033">Follow for more</text></svg>'
    files[f"{folder}/html/caption_card.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Short-form caption card template</title><style>html,body{margin:0;height:100%;background:#0e1630;color:#fff;font-family:system-ui;display:grid;place-items:center}.card{width:min(92vw,480px);text-align:center;padding:28px;border:2px solid #7fb3ff;border-radius:24px;background:#14234a;animation:in 1s ease both}.cap{font-size:clamp(1.2rem,4vw,2rem);font-weight:750;animation:pop 1.2s .3s both}.cta{display:inline-block;margin-top:18px;background:#f6c445;color:#172033;padding:10px 20px;border-radius:999px;font-weight:700}@keyframes in{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}@keyframes pop{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:none}}</style></head><body><div class="card"><div class="cap">Replace this with your main caption or hook</div><span class="cta">Call to action</span></div></body></html>'
    files[f"{folder}/html/lower_third_vertical.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vertical lower third template</title><style>html,body{margin:0;height:100%;background:#081226;color:#fff;font-family:system-ui;overflow:hidden}.lower{position:absolute;left:5%;right:5%;bottom:10%;background:rgba(10,20,40,.9);border-left:6px solid #4da3ff;padding:18px 22px;animation:slide 1s ease both}.bar{height:6px;background:#4da3ff;width:0;animation:grow .8s ease-out forwards}h2{margin:0 0 4px;font-size:clamp(1.2rem,4vw,2rem)}p{margin:0;opacity:.8}@keyframes slide{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}@keyframes grow{to{width:100%}}</style></head><body><div class="lower"><div class="bar"></div><h2>Speaker / product name</h2><p>Role or short benefit line</p></div></body></html>'
    files[f"{folder}/storyboard.md"] = "# Short-form video storyboard\n\n| Time | Visual | Caption | Audio | Action |\n|---|---|---|---|---|\n| 0–2s | Hook frame | State the problem or surprising line | Stinger | Keep motion simple |\n| 2–7s | Demo or example | One concrete benefit | Bed | Show the screen or result |\n| 7–12s | Proof / comparison | One verifiable point | Bed | Avoid unverified claims |\n| 12–15s | CTA | Neutral next step | Outro | Link to product/page |\n"
    files[f"{folder}/capture-guide.md"] = "# Capture and export guide\n\nThese templates are HTML/CSS/SVG motion starters and can be recorded in a browser using a desktop screen recorder (for example OBS or QuickTime) or rendered by a video tool on a computer. No MP4/WebM files are encoded in this pack because the build environment has no video encoder. Check safe areas per platform, caption contrast and animation motion settings before publishing.\n"
    files[f"{folder}/README.md"] = readme("OP-810 — Short-form video caption and thumbnail template pack", "Editable SVG thumbnails/frames and HTML/CSS animated caption and lower-third templates plus storyboard and capture guide.", "`svg/` 2 layout SVGs; `html/` 2 CSS motion templates; `storyboard.md`; `capture-guide.md`.", "Original HTML/CSS/SVG motion templates; no encoded MP4/WebM. Test rendering, accessibility and platform safe areas on target browsers/devices; not a guarantee of reach or conversion.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-810", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-810" / "OP-810_Short_Form_Video_Caption_and_Thumbnail_Template_Pack.zip", files), "OP-810_Short_Form_Video_Caption_and_Thumbnail_Template_Pack.zip"))
    return out


def build_blueprint_packs():
    out = []
    common = "Original planning templates; not a guarantee of revenue, legal compliance or market success. Replace placeholders and validate assumptions with real customer evidence."
    # OP-811 product launch blueprint
    folder = "op-811-product-launch-blueprint"; files = {}
    files[f"{folder}/templates/product_blueprint.md"] = "# Product blueprint\n\n- Catalogue ID(s):\n- Product / outcome:\n- Buyer:\n- Problem and trigger:\n- Current alternative:\n- Our wedge:\n- Scope / exclusions:\n- Format & platforms:\n- Rights / risk gates:\n- Validation plan:\n- Release gates:\n"
    files[f"{folder}/templates/landing_page.md"] = "# Landing page copy starter\n\n**Headline:** [Outcome for buyer]\n\n**Subhead:** [What it is and how fast it is used]\n\n**Proof:** [Screenshot, sample or test evidence — be exact]\n\n**Offer:** [Price and licence]\n\n**FAQ:** [Compatibility / limits / refund / support]\n"
    files[f"{folder}/templates/validation_interview.md"] = "# Customer interview script\n\n1. How do you handle [workflow] today?\n2. What went wrong last time?\n3. What did it cost?\n4. What have you tried?\n5. Would you pay for [outcome]? How much?\n6. May I follow up with a sample/pilot?\n"
    files[f"{folder}/checklist.json"] = json.dumps({"items": [{"id":"scope","done":False,"task":"Define one buyer, one outcome and scope"},{"id":"test","done":False,"task":"Validate assumptions with 5–10 customer conversations"},{"id":"build","done":False,"task":"Build smallest usable product and test it"},{"id":"rights","done":False,"task":"Check rights, licences and compliance boundaries"},{"id":"checkout","done":False,"task":"Test checkout, delivery, refund and support"},{"id":"launch","done":False,"task":"Publish landing page and launch on one or two channels"},{"id":"measure","done":False,"task":"Track traffic, sales, refunds and support time"}]}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-811 — Product launch blueprint and checklist pack", "Planning templates, a landing-page skeleton, customer interview script and a machine-readable launch checklist.", "`templates/` 3 Markdown templates; `checklist.json`; `README.md`.", common)
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-811", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-811" / "OP-811_Product_Launch_Blueprint_and_Checklist_Pack.zip", files), "OP-811_Product_Launch_Blueprint_and_Checklist_Pack.zip"))

    # OP-812 business process/SOP pack
    folder = "op-812-business-process-sop"; files = {}
    files[f"{folder}/templates/sop.md"] = "# SOP — [process]\n\n**Owner:** [role]  **Version:** [x]  **Review date:** [date]\n\n## Purpose\n\n## Trigger and inputs\n\n## Steps\n1.\n2.\n3.\n\n## Roles and handoffs\n\n## Records and retention\n\n## Failure / escalation\n\n## Review log\n"
    files[f"{folder}/templates/raci.csv"] = "Activity,Responsible,Accountable,Consulted,Informed\n[activity],[role],[role],[role],[role]\n"
    files[f"{folder}/schematics/process-map.svg"] = svg_card("SOP process map template", '<g font-family="Arial" font-size="16" fill="#172033"><rect x="60" y="160" width="150" height="80" rx="14" fill="#ddebf7" stroke="#2f6fed" stroke-width="3"/><text x="95" y="205">Trigger</text><rect x="280" y="160" width="150" height="80" rx="14" fill="#fff1cc" stroke="#b7791f" stroke-width="3"/><text x="320" y="205">Do step</text><rect x="500" y="160" width="150" height="80" rx="14" fill="#e2f6ed" stroke="#1e8e5a" stroke-width="3"/><text x="540" y="205">Check</text><rect x="720" y="160" width="150" height="80" rx="14" fill="#e8eefc" stroke="#1f3864" stroke-width="3"/><text x="760" y="205">Record</text><line x1="210" y1="200" x2="276" y2="200" stroke="#1f3864" stroke-width="3"/><line x1="430" y1="200" x2="496" y2="200" stroke="#1f3864" stroke-width="3"/><line x1="650" y1="200" x2="716" y2="200" stroke="#1f3864" stroke-width="3"/></g>', 940, 420)
    files[f"{folder}/process-index.json"] = json.dumps({"items": [{"id": 1, "name": "Client onboarding", "owner": "", "review_date": ""}, {"id": 2, "name": "Quote and approval", "owner": "", "review_date": ""}, {"id": 3, "name": "Delivery and handover", "owner": "", "review_date": ""}]}, indent=2)
    files[f"{folder}/README.md"] = readme("OP-812 — Business process and SOP blueprint pack", "Markdown SOP template, RACI CSV, SVG process map and editable process index JSON.", "`templates/sop.md`, `templates/raci.csv`, `schematics/process-map.svg`, `process-index.json`.", common)
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-812", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-812" / "OP-812_Business_Process_and_SOP_Blueprint_Pack.zip", files), "OP-812_Business_Process_and_SOP_Blueprint_Pack.zip"))

    # OP-813 website wireframe/landing blueprint
    folder = "op-813-website-wireframe-blueprint"; files = {}
    files[f"{folder}/wireframes/landing_mobile.svg"] = svg_card("", '<rect x="20" y="20" width="260" height="520" rx="28" fill="#10141c"/><rect x="36" y="58" width="228" height="440" rx="10" fill="#f4f6fa"/><rect x="52" y="76" width="196" height="66" rx="8" fill="#ddebf7"/><rect x="52" y="154" width="196" height="96" rx="8" fill="#fff1cc"/><rect x="52" y="262" width="196" height="60" rx="8" fill="#e2f6ed"/><rect x="52" y="334" width="196" height="60" rx="8" fill="#fff"/><rect x="72" y="416" width="156" height="44" rx="22" fill="#2f6fed"/>', 300, 560)
    files[f"{folder}/wireframes/landing_desktop.svg"] = svg_card("", '<rect x="20" y="20" width="920" height="560" rx="14" fill="#10141c"/><rect x="34" y="34" width="892" height="40" rx="8" fill="#ddebf7"/><rect x="34" y="86" width="892" height="160" rx="8" fill="#fff1cc"/><rect x="34" y="260" width="270" height="130" rx="8" fill="#e2f6ed"/><rect x="328" y="260" width="270" height="130" rx="8" fill="#e2f6ed"/><rect x="622" y="260" width="304" height="130" rx="8" fill="#e2f6ed"/><rect x="34" y="410" width="892" height="130" rx="8" fill="#fff"/>', 960, 600)
    files[f"{folder}/html/landing_starter.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Landing page starter</title><style>body{font-family:system-ui;margin:0;color:#172033;background:#f4f6fa}header,section,footer{max-width:960px;margin:auto;padding:24px 18px}header{display:flex;justify-content:space-between;align-items:center}h1{font-size:clamp(1.8rem,5vw,3rem);margin:.2em 0}.cta{display:inline-block;background:#2f6fed;color:#fff;padding:12px 20px;border-radius:10px;text-decoration:none;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.card{background:#fff;border:1px solid #d8dee9;border-radius:14px;padding:18px}footer{color:#5b6577;font-size:.9rem}</style></head><body><header><strong>Brand</strong><a class="cta" href="#offer">Get the product</a></header><section><h1>Outcome-led headline</h1><p>One clear paragraph about the buyer, the problem and the result. Avoid unsupported claims.</p><a class="cta" href="#offer">Primary call to action</a></section><section class="grid"><div class="card"><h2>Feature</h2><p>Benefit and evidence.</p></div><div class="card"><h2>Compatibility</h2><p>State supported formats and limits.</p></div><div class="card"><h2>Licence</h2><p>Clear personal/team licensing.</p></div></section><section id="offer"><h2>Offer and FAQ</h2><p>Price, what is included, refund route and support contact.</p></section><footer>Replace all placeholder content before publishing.</footer></body></html>'
    files[f"{folder}/checklist.md"] = "# Page checklist\n\n- [ ] One buyer, one outcome\n- [ ] Screenshots/sample visible\n- [ ] Price, licence, refund and support clear\n- [ ] Mobile layout checked at 360 px\n- [ ] Keyboard/contrast checked\n- [ ] Checkout/delivery tested\n- [ ] No unverified claims\n"
    files[f"{folder}/README.md"] = readme("OP-813 — Website wireframe and landing page blueprint pack", "SVG mobile/desktop wireframes, editable HTML/CSS landing starter and page checklist.", "`wireframes/` 2 SVG; `html/landing_starter.html`; `checklist.md`.", common)
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-813", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-813" / "OP-813_Website_Wireframe_and_Landing_Page_Blueprint_Pack.zip", files), "OP-813_Website_Wireframe_and_Landing_Page_Blueprint_Pack.zip"))

    # OP-814 construction site inspection pack
    folder = "op-814-site-inspection-pack"; files = {}
    files[f"{folder}/site_inspection_checklist.csv"] = "area,check_item,result,action_owner,due_date,notes\nSite access,Access routes clear and suitable,Not checked,,, \nSite access,Signage and barriers in place,Not checked,,, \nPPE,Required PPE available and used,Not checked,,, \nHousekeeping,Walkways and exits clear,Not checked,,, \nWork area,Work area suitable for planned task,Not checked,,, \nEquipment,Equipment guards and inspections in place,Not checked,,, \nElectrical,Leads and distribution protected,Not checked,,, \nWelfare,Welfare facilities available and clean,Not checked,,, \nFire,Extinguishers and escape routes clear,Not checked,,, \nRecords,Previous actions reviewed and closed,Not checked,,,\n"
    files[f"{folder}/html/inspection_form.html"] = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Site inspection checklist</title><style>body{font-family:system-ui;max-width:820px;margin:24px auto;padding:0 16px}label{display:block;margin:14px 0 4px;font-weight:600}input,select,textarea{width:100%;padding:8px;box-sizing:border-box}fieldset{margin:16px 0;border:1px solid #ccc;padding:12px}small{color:#555}</style></head><body><h1>Routine site inspection checklist</h1><p><small>Administrative starter only — not a statutory inspection or safety certification. Have a qualified person adapt it to the site and applicable rules.</small></p><form><label for="site">Site / project</label><input id="site" name="site"><label for="inspector">Inspector</label><input id="inspector" name="inspector"><label for="date">Date</label><input id="date" name="date" type="date"><fieldset><legend>Access and signage</legend><label for="access">Access routes / signage</label><select id="access"><option>Not checked</option><option>OK</option><option>Action needed</option></select><label for="notes1">Notes</label><textarea id="notes1" name="notes1" rows="2"></textarea></fieldset><fieldset><legend>Work area and equipment</legend><label for="ppe">PPE and housekeeping</label><select id="ppe"><option>Not checked</option><option>OK</option><option>Action needed</option></select><label for="equipment">Equipment and electrical</label><select id="equipment"><option>Not checked</option><option>OK</option><option>Action needed</option></select><label for="notes2">Notes</label><textarea id="notes2" name="notes2" rows="2"></textarea></fieldset><label for="actions">Actions and owner</label><textarea id="actions" rows="3"></textarea><p><small>Print or save locally; this page sends no data.</small></p></form></body></html>'
    files[f"{folder}/schematics/inspection_flow.svg"] = svg_card("Site inspection process", '<g font-family="Arial" font-size="15" fill="#172033"><rect x="40" y="130" width="150" height="76" rx="12" fill="#ddebf7" stroke="#2f6fed" stroke-width="3"/><text x="80" y="174">Prepare</text><rect x="250" y="130" width="150" height="76" rx="12" fill="#fff1cc" stroke="#b7791f" stroke-width="3"/><text x="285" y="174">Inspect</text><rect x="460" y="130" width="150" height="76" rx="12" fill="#e2f6ed" stroke="#1e8e5a" stroke-width="3"/><text x="495" y="174">Record</text><rect x="670" y="130" width="170" height="76" rx="12" fill="#e8eefc" stroke="#1f3864" stroke-width="3"/><text x="705" y="174">Action / close</text><line x1="190" y1="168" x2="246" y2="168" stroke="#1f3864" stroke-width="3"/><line x1="400" y1="168" x2="456" y2="168" stroke="#1f3864" stroke-width="3"/><line x1="610" y1="168" x2="666" y2="168" stroke="#1f3864" stroke-width="3"/></g>', 880, 360)
    files[f"{folder}/README.md"] = readme("OP-814 — Construction site inspection checklist and schematic pack", "CSV checklist, browser/printable HTML form and SVG inspection flow schematic for routine administrative site checks.", "`site_inspection_checklist.csv`, `html/inspection_form.html`, `schematics/inspection_flow.svg`.", "Administrative template only — not a statutory inspection, safety certification or legal advice. A qualified construction/safety professional must adapt and approve the checklist. Original content; customer and delivery validation outstanding.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-814", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-814" / "OP-814_Construction_Site_Inspection_Checklist_and_Schematic_Pack.zip", files), "OP-814_Construction_Site_Inspection_Checklist_and_Schematic_Pack.zip"))

    # OP-815 client onboarding and handover blueprint
    folder = "op-815-client-onboarding-handover"; files = {}
    files[f"{folder}/templates/onboarding_checklist.md"] = "# Client onboarding checklist\n\n- [ ] Signed proposal/contract and scope\n- [ ] Billing details and purchase order (if required)\n- [ ] Primary contact and decision-maker recorded\n- [ ] Access/assets requested with least privilege\n- [ ] Kickoff agenda sent and meeting held\n- [ ] Project plan, milestones and review dates agreed\n- [ ] Communication and escalation route agreed\n- [ ] Data protection and confidentiality expectations recorded\n"
    files[f"{folder}/templates/handover_record.md"] = "# Project handover and close-out\n\n**Client:** [name]  **Date:** [date]\n\n## Delivered\n- [deliverable and location]\n\n## Credentials / access transfer\n- [method and confirmation — never paste passwords into shared docs]\n\n## Known limitations and support route\n- [limitations]\n\n## Sign-off\n- Client: [name/date]\n- Supplier: [name/date]\n"
    files[f"{folder}/onboarding_checklist.json"] = json.dumps({"steps": ["Contract and scope signed", "Contact and billing recorded", "Access/assets collected securely", "Kickoff completed", "Plan and milestones agreed", "Handover and sign-off scheduled"]}, indent=2)
    files[f"{folder}/schematics/onboarding_flow.svg"] = svg_card("Client onboarding flow", '<g font-family="Arial" font-size="15" fill="#172033"><rect x="40" y="130" width="140" height="76" rx="12" fill="#ddebf7" stroke="#2f6fed" stroke-width="3"/><text x="68" y="174">Agreement</text><rect x="230" y="130" width="140" height="76" rx="12" fill="#fff1cc" stroke="#b7791f" stroke-width="3"/><text x="262" y="174">Kickoff</text><rect x="420" y="130" width="140" height="76" rx="12" fill="#e2f6ed" stroke="#1e8e5a" stroke-width="3"/><text x="450" y="174">Delivery</text><rect x="610" y="130" width="160" height="76" rx="12" fill="#e8eefc" stroke="#1f3864" stroke-width="3"/><text x="640" y="174">Handover</text><line x1="180" y1="168" x2="226" y2="168" stroke="#1f3864" stroke-width="3"/><line x1="370" y1="168" x2="416" y2="168" stroke="#1f3864" stroke-width="3"/><line x1="560" y1="168" x2="606" y2="168" stroke="#1f3864" stroke-width="3"/></g>', 820, 360)
    files[f"{folder}/README.md"] = readme("OP-815 — Client onboarding and handover blueprint pack", "Markdown checklists, handover record, JSON onboarding checklist and SVG flow schematic.", "`templates/onboarding_checklist.md`, `templates/handover_record.md`, `onboarding_checklist.json`, `schematics/onboarding_flow.svg`.", common + " Do not store passwords or unnecessary personal data in onboarding records.")
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-815", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    out.append((write_zip(PRODUCTS / "OP-815" / "OP-815_Client_Onboarding_and_Handover_Blueprint_Pack.zip", files), "OP-815_Client_Onboarding_and_Handover_Blueprint_Pack.zip"))
    return out


# --------------------------------------------------------------------------
# Full-stack apps OP-803 and OP-804
# --------------------------------------------------------------------------
APP_DB_TEMPLATE = '''"""SQLite data layer for {op} {title} (prototype)."""
from __future__ import annotations
import os, sqlite3
from datetime import date
from pathlib import Path

TABLES = {tables!r}
REQUIRED = {required!r}
NUMERIC = {numeric!r}
FLOATS = {floats!r}
SCHEMA = {schema!r}

class AppDB:
    def __init__(self, path=None):
        default = Path(__file__).resolve().parent / "data" / {dbfile!r}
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
            return [dict(r) for r in con.execute(f"SELECT * FROM {{table}} ORDER BY id DESC").fetchall()]
    def get_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            row = con.execute(f"SELECT * FROM {{table}} WHERE id=?", (record_id,)).fetchone()
        return dict(row) if row else None
    def _clean(self, table, data):
        self._check_table(table)
        out = {{}}
        for col in TABLES[table]:
            if col in data and data[col] not in (None, ""):
                val = data[col]
                if col in NUMERIC[table]:
                    try: val = float(val) if col in FLOATS else int(float(val))
                    except (TypeError, ValueError): raise ValueError(f"{{col}} must be numeric")
                out[col] = val
        for req in REQUIRED[table]:
            if req not in out or out[req] in (None, ""): raise ValueError(f"{{req}} is required")
        return out
    def create_record(self, table, data):
        clean = self._clean(table, data)
        cols = ",".join(clean); ph = ",".join("?" for _ in clean)
        with self._connect() as con:
            cur = con.execute(f"INSERT INTO {{table}} ({{cols}}) VALUES ({{ph}})", list(clean.values()))
            rid = cur.lastrowid; con.commit()
        return self.get_record(table, rid)
    def update_record(self, table, record_id, data):
        self._check_table(table)
        fields = {{k: v for k, v in data.items() if k in TABLES[table]}}
        if not fields: raise ValueError("no valid fields to update")
        for col in NUMERIC[table]:
            if col in fields and fields[col] not in (None, ""):
                try: fields[col] = float(fields[col]) if col in FLOATS else int(float(fields[col]))
                except (TypeError, ValueError): raise ValueError(f"{{col}} must be numeric")
        for req in REQUIRED[table]:
            if req in fields and fields[req] in (None, ""): raise ValueError(f"{{req}} is required")
        assigns = ",".join(f"{{k}}=?" for k in fields)
        with self._connect() as con:
            cur = con.execute(f"UPDATE {{table}} SET {{assigns}} WHERE id=?", list(fields.values()) + [record_id])
            con.commit()
            if cur.rowcount == 0: return None
        return self.get_record(table, record_id)
    def delete_record(self, table, record_id):
        self._check_table(table)
        with self._connect() as con:
            cur = con.execute(f"DELETE FROM {{table}} WHERE id=?", (record_id,)); con.commit()
        return cur.rowcount > 0
    def summary(self):
        today = date.today().isoformat()
        with self._connect() as con:
            def scalar(sql, params=()):
                row = con.execute(sql, params).fetchone()
                return row[0] if row and row[0] is not None else 0
{summary_body}
    def export_all(self):
        return {{t: self.list_records(t) for t in TABLES}}
'''

APP_CONFIGS = {
    "OP-803": {
        "title": "Appointment and booking manager",
        "slug": "booking",
        "port": 8082,
        "db_file": "bookings.db",
        "artifact": "OP-803_Appointment_and_Booking_Manager_App.zip",
        "tables": {
            "services": ["name", "duration_min", "price", "notes"],
            "clients": ["name", "email", "phone", "notes"],
            "bookings": ["client_id", "service_id", "date", "time", "status", "notes"],
        },
        "required": {"services": ["name"], "clients": ["name"], "bookings": ["client_id", "service_id", "date"]},
        "numeric": {"services": {"duration_min", "price"}, "clients": set(), "bookings": {"client_id", "service_id"}},
        "schema": "CREATE TABLE IF NOT EXISTS services (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, duration_min INTEGER DEFAULT 30, price REAL DEFAULT 0, notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS clients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT DEFAULT '', phone TEXT DEFAULT '', notes TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, service_id INTEGER NOT NULL, date TEXT NOT NULL, time TEXT DEFAULT '', status TEXT DEFAULT 'Booked', notes TEXT DEFAULT '');",
        "summary_body": "            return {\n                'clients': scalar('SELECT COUNT(*) FROM clients'),\n                'services': scalar('SELECT COUNT(*) FROM services'),\n                'bookings': scalar('SELECT COUNT(*) FROM bookings'),\n                'bookings_upcoming': scalar(\"SELECT COUNT(*) FROM bookings WHERE date >= ? AND status='Booked'\", (today,)),\n                'bookings_cancelled': scalar(\"SELECT COUNT(*) FROM bookings WHERE status='Cancelled'\"),\n                'booked_value': round(scalar(\"SELECT COALESCE(SUM(s.price),0) FROM bookings b LEFT JOIN services s ON s.id=b.service_id WHERE b.status='Booked'\"), 2),\n            }",
        "js_modules": """const MODULES = {
  clients: { title: 'Clients', fields: [['name','Name','text',true],['email','Email','text'],['phone','Phone','text'],['notes','Notes','textarea']], columns: ['name','email','phone'] },
  services: { title: 'Services', fields: [['name','Service name','text',true],['duration_min','Duration (minutes)','number'],['price','Price (£)','number'],['notes','Notes','textarea']], columns: ['name','duration_min','price','notes'] },
  bookings: { title: 'Bookings', fields: [['client_id','Client ID','number',true],['service_id','Service ID','number',true],['date','Date','date',true],['time','Time','text'],['status','Status','select',false,['Booked','Completed','Cancelled','No-show']],['notes','Notes','textarea']], columns: ['client_id','service_id','date','time','status','notes'], labels: {client_id:'Client ID', service_id:'Service ID'} }
};""",
        "js_summary": """const SUMMARY_CARDS = [['clients','Clients'],['services','Services'],['bookings','Bookings'],['bookings_upcoming','Upcoming bookings'],['bookings_cancelled','Cancelled'],['booked_value','Booked value £']];""",
        "first_table": "clients",
        "test": """import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        c = self.db.create_record('clients', {'name': 'Alex'})
        s = self.db.create_record('services', {'name': 'Consultation', 'duration_min': '60', 'price': '50'})
        self.db.create_record('bookings', {'client_id': c['id'], 'service_id': s['id'], 'date': '2099-01-01', 'status': 'Booked'})
        total = self.db.summary(); self.assertEqual(total['clients'], 1); self.assertEqual(total['services'], 1); self.assertEqual(total['bookings'], 1)
        self.assertEqual(total['bookings_upcoming'], 1); self.assertEqual(total['booked_value'], 50.0)
        self.assertEqual(self.db.update_record('clients', c['id'], {'phone': '123'})['phone'], '123')
        self.assertTrue(self.db.delete_record('services', s['id'])); self.assertFalse(self.db.delete_record('services', s['id']))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('clients', {})
        with self.assertRaises(ValueError): self.db.create_record('bookings', {'client_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('clients', {'name': 'Jo'})
        self.assertEqual(set(self.db.export_all()), {'services', 'clients', 'bookings'})
if __name__ == '__main__': unittest.main()
""",
        "first_use": "Extract the ZIP, run start.sh or start.bat in app/ (or python3 server.py), open http://127.0.0.1:8082, add a client and service, then create a booking.",
        "check": "Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, emails/reminders, payments, native packaging and commercial gates remain outstanding.",
        "desc": "Local-first full-stack appointment and booking manager PWA prototype.",
    },
    "OP-804": {
        "title": "Expense claims and receipt register",
        "slug": "expenses",
        "port": 8083,
        "db_file": "expenses.db",
        "artifact": "OP-804_Expense_Claims_and_Receipt_Register_App.zip",
        "tables": {
            "staff": ["name", "role", "team", "email"],
            "claims": ["staff_id", "date", "category", "description", "amount", "status", "receipt_ref"],
        },
        "required": {"staff": ["name"], "claims": ["staff_id", "date", "amount"]},
        "numeric": {"staff": set(), "claims": {"staff_id", "amount"}},
        "schema": "CREATE TABLE IF NOT EXISTS staff (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, role TEXT DEFAULT '', team TEXT DEFAULT '', email TEXT DEFAULT ''); CREATE TABLE IF NOT EXISTS claims (id INTEGER PRIMARY KEY AUTOINCREMENT, staff_id INTEGER NOT NULL, date TEXT NOT NULL, category TEXT DEFAULT 'Other', description TEXT DEFAULT '', amount REAL NOT NULL, status TEXT DEFAULT 'Draft', receipt_ref TEXT DEFAULT '');",
        "summary_body": "            return {\n                'staff': scalar('SELECT COUNT(*) FROM staff'),\n                'claims': scalar('SELECT COUNT(*) FROM claims'),\n                'total_claimed': round(scalar('SELECT COALESCE(SUM(amount),0) FROM claims'), 2),\n                'submitted': scalar(\"SELECT COUNT(*) FROM claims WHERE status='Submitted'\"),\n                'approved_total': round(scalar(\"SELECT COALESCE(SUM(amount),0) FROM claims WHERE status='Approved'\"), 2),\n                'rejected': scalar(\"SELECT COUNT(*) FROM claims WHERE status='Rejected'\"),\n            }",
        "js_modules": """const MODULES = {
  staff: { title: 'Staff', fields: [['name','Name','text',true],['role','Role','text'],['team','Team','text'],['email','Email','text']], columns: ['name','role','team','email'] },
  claims: { title: 'Claims', fields: [['staff_id','Staff ID','number',true],['date','Date','date',true],['category','Category','select',false,['Travel','Subsistence','Equipment','Software','Other']],['description','Description','text'],['amount','Amount (£)','number',true],['status','Status','select',false,['Draft','Submitted','Approved','Rejected','Paid']],['receipt_ref','Receipt reference','text']], columns: ['staff_id','date','category','description','amount','status','receipt_ref'], labels: {staff_id:'Staff ID'} }
};""",
        "js_summary": """const SUMMARY_CARDS = [['staff','Staff'],['claims','Claims'],['total_claimed','Total claimed £'],['submitted','Submitted'],['approved_total','Approved total £'],['rejected','Rejected']];""",
        "first_table": "staff",
        "test": """import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        s = self.db.create_record('staff', {'name': 'Sam', 'role': 'Engineer'})
        self.db.create_record('claims', {'staff_id': s['id'], 'date': '2026-12-29', 'category': 'Travel', 'amount': '42.50', 'status': 'Submitted'})
        self.db.create_record('claims', {'staff_id': s['id'], 'date': '2026-12-29', 'category': 'Equipment', 'amount': '100', 'status': 'Approved'})
        total = self.db.summary(); self.assertEqual(total['staff'], 1); self.assertEqual(total['claims'], 2)
        self.assertEqual(total['total_claimed'], 142.5); self.assertEqual(total['submitted'], 1); self.assertEqual(total['approved_total'], 100.0)
        self.assertEqual(self.db.update_record('staff', s['id'], {'team': 'Ops'})['team'], 'Ops')
        self.assertTrue(self.db.delete_record('claims', 1)); self.assertFalse(self.db.delete_record('claims', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('staff', {})
        with self.assertRaises(ValueError): self.db.create_record('claims', {'staff_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('staff', {'name': 'Jo'})
        self.assertEqual(set(self.db.export_all()), {'staff', 'claims'})
if __name__ == '__main__': unittest.main()
""",
        "first_use": "Extract the ZIP, run start.sh or start.bat in app/ (or python3 server.py), open http://127.0.0.1:8083, add staff, then add and review expense claims.",
        "check": "Database-layer tests pass (2). Local-first prototype without auth/TLS; receipt attachments, accounting/tax integrations, browser/HTTP tests and commercial gates remain outstanding.",
        "desc": "Local-first full-stack expense claims and receipt register PWA prototype.",
    },
}


def build_app(op, cfg):
    prod = PRODUCTS / op
    app = prod / "app"
    if app.exists(): shutil.rmtree(app)
    (app / "static").mkdir(parents=True, exist_ok=True)
    (app / "tests").mkdir(parents=True, exist_ok=True)
    # db.py
    db = APP_DB_TEMPLATE.format(op=op, title=cfg['title'], tables=cfg['tables'], required=cfg['required'], numeric=cfg['numeric'], floats=cfg.get('float_fields', {'price', 'amount'}), schema=cfg['schema'], dbfile=cfg['db_file'], summary_body=cfg['summary_body'])
    (app / "db.py").write_text(db, encoding="utf-8")
    # server.py adapted from OP-045 reference in repository
    src = (PRODUCTS / "OP-045" / "app" / "server.py").read_text(encoding="utf-8")
    src = src.replace("OP-045", op).replace("Contractor management application", cfg['title']).replace("ContractorDB", "AppDB")
    src = src.replace("contractor.db", cfg['db_file']).replace("contractor-export.json", cfg['slug'] + "-export.json")
    (app / "server.py").write_text(src, encoding="utf-8")
    # static assets from OP-045 reference
    base = PRODUCTS / "OP-045" / "app" / "static"
    css = (base / "styles.css").read_text(encoding="utf-8")
    (app / "static" / "styles.css").write_text(css, encoding="utf-8")
    html = (base / "index.html").read_text(encoding="utf-8")
    html = html.replace("Contractor Manager — OP-045 prototype", cfg['title'] + " — " + op + " prototype").replace("OP-045", op).replace("Contractor Manager", cfg['title']).replace("Local self-hosted prototype", "Local self-hosted prototype")
    (app / "static" / "index.html").write_text(html, encoding="utf-8")
    manifest = {"name": cfg['title'] + " — " + op + " prototype", "short_name": cfg['title'][:12], "start_url": "/", "display": "standalone", "background_color": "#f4f6fa", "theme_color": "#1f3864", "description": cfg['desc']}
    (app / "static" / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    sw = (base / "sw.js").read_text(encoding="utf-8").replace("op045-shell-v1", cfg['slug'] + "-shell-v1")
    (app / "static" / "sw.js").write_text(sw, encoding="utf-8")
    # app.js from generic OP-045 body
    orig_js = (base / "app.js").read_text(encoding="utf-8")
    idx = orig_js.index("let current =")
    rest = orig_js[idx:]
    rest = rest.replace("let current = 'workers'", "let current = '" + cfg['first_table'] + "'", 1)
    js = cfg['js_modules'] + "\n" + cfg['js_summary'] + "\n" + rest
    (app / "static" / "app.js").write_text(js, encoding="utf-8")
    # launchers + Dockerfile
    (app / "start.sh").write_text(f'''#!/usr/bin/env sh
cd "$(dirname "$0")"
exec python3 server.py --host 127.0.0.1 --port "${{PORT:-{cfg['port']}}}" "$@"
''', encoding="utf-8")
    (app / "start.bat").write_text(f'''@echo off
cd /d "%~dp0"
py -3 server.py --host 127.0.0.1 --port {cfg['port']} %*
if errorlevel 1 python server.py --host 127.0.0.1 --port {cfg['port']} %*
''', encoding="utf-8")
    (app / "Dockerfile").write_text(f'''# Optional container deployment blueprint (not built in this environment)
FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV APP_DB=/data/{cfg['db_file']}
VOLUME ["/data"]
EXPOSE {cfg['port']}
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "{cfg['port']}"]
''', encoding="utf-8")
    (app / "tests" / "test_db.py").write_text(cfg['test'], encoding="utf-8")
    (prod / "README.md").write_text(f"# {op} — {cfg['title']}\n\nPrototype full-stack app. Run `app/start.sh` (macOS/Linux) or `app/start.bat` (Windows), then open http://127.0.0.1:{cfg['port']}. See app/README below.\n\n{cfg['first_use']}\n\n{cfg['check']}\n", encoding="utf-8")
    # Zip artifact
    zip_path = prod / cfg['artifact']
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(prod / "README.md", f"{op}_README.md")
        for p in sorted(app.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith((".pyc", ".db")):
                z.write(p, str(Path("app") / p.relative_to(app)))
    return zip_path, cfg['artifact']


def build_apps():
    out = []
    for op, cfg in APP_CONFIGS.items():
        out.append(build_app(op, cfg))
    return out


def main():
    PRODUCTS.mkdir(exist_ok=True); EVIDENCE.mkdir(exist_ok=True)
    artifacts = []
    artifacts += build_contracts()
    artifacts += build_apps()
    artifacts += build_visual_packs()
    artifacts += build_audio_video_blueprints()
    artifacts += build_blueprint_packs()
    files = {}
    for path, name in artifacts:
        data = path.read_bytes()
        with zipfile.ZipFile(path) as z:
            names = z.namelist(); bad = z.testzip()
        files[str(path.relative_to(ROOT))] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(names), "zip_integrity": "PASS" if bad is None else "FAIL"}
    manifest = {"batch": "008", "date": DATE, "stage": "prototype", "scope": "Batch 008: contract template packs (not legal advice), full-stack booking and expense apps, stock/visual templates, audio packs, motion templates and business blueprints. Structural/ZIP/DB-layer checks only; native/browser/legal/rights/customer and commercial gates outstanding.", "files": files}
    (EVIDENCE / "batch-008-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Built Batch 008: {len(files)} artifacts")
    for k, v in files.items():
        print(" ", k, v["bytes"], "bytes", v["member_count"], "members")


if __name__ == "__main__":
    main()
