#!/usr/bin/env python3
"""Apply the Universal Document-to-Architecture Engineering Protocol v1.0 to the repository.
Generates provenance registers, deduplicated building blocks/requirements, architecture maps,
digital-product opportunity/work-package registers and a report. Stdlib only; no network."""
from __future__ import annotations
import csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
EK = ROOT / "engineering-knowledge" / "universal"
REF = ROOT / "data" / "reference" / "income-ideas-list"
CAT = ROOT / "data" / "passive-incomes-catalog.csv"
REG = ROOT / "registry" / "built-products.csv"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write_csv(name, header, rows):
    if any(len(row) != len(header) for row in rows):
        raise ValueError(f"{name}: generated row width does not match header")
    with (EK/name).open("w", encoding="utf-8", newline="") as f:
        w=csv.writer(f); w.writerow(header); w.writerows(rows)
    return len(rows)

LAYERS = [
 "Physical hardware","Firmware","Bootloader","Hardware abstraction","Kernel","Device drivers","Memory management","Process management","Storage and file systems","Networking","Virtualisation","Containerisation","Security and cryptography","Identity and access management","System services","Runtime environments","Middleware","Data management","Communication protocols","API and integration layers","Distributed computing","Cloud infrastructure","Edge computing","AI and machine learning","Agent orchestration","Automation","Graphics and rendering","Audio and video","Application frameworks","User interfaces","Applications","Developer tools","Administration","Settings and configuration","Monitoring and observability","Testing and verification","Deployment and distribution","Updates and maintenance","Governance and compliance","Education and documentation"]
LAYER_RULES = [
 ("Security and cryptography", r"secur|encrypt|privacy|cyber|threat|fraud|firewall|wallet|key|cryptograph"),
 ("Identity and access management", r"identity|login|auth|permission|access|ownership|member|account"),
 ("AI and machine learning", r"\bai\b|agent|model|neural|machine learning|inference|llm|orchestrat"),
 ("Agent orchestration", r"agent|multi-agent|orchestrat|autonomous"),
 ("Data management", r"database|dataset|data |schema|registry|record|inventory|ledger|accounting|analytics|knowledge|graph"),
 ("API and integration layers", r"\bapi\b|integration|interface|webhook|sdk|connector|middleware"),
 ("Networking", r"network|mesh|nostr|relay|protocol|communication|internet|blockchain|lightning"),
 ("Cloud infrastructure", r"cloud|hosting|server|data centre|infrastructure|virtual|container"),
 ("Edge computing", r"edge|iot|sensor|embedded|device|robot|drone|firmware"),
 ("Distributed computing", r"distributed|federated|peer-to-peer|p2p|decentrali|dao|blockchain"),
 ("Storage and file systems", r"storage|file|backup|archive|lifecycle|shelf|retention"),
 ("User interfaces", r"ui\b|ux\b|interface|dashboard|form|wireframe|accessib|frontend|website|app\b"),
 ("Applications", r"application|software|platform|system|app\b|tool|editor|engine"),
 ("Automation", r"automat|workflow|scheduler|script|self-"),
 ("Governance and compliance", r"legal|compliance|regulat|tax|licen|governance|policy|consent|gdpr|permit|audit|contract"),
 ("Testing and verification", r"test|verif|qualif|assess|check|evidence|audit|validation"),
 ("Deployment and distribution", r"deploy|package|publish|marketplace|distribution|payment|checkout|deliver"),
 ("Monitoring and observability", r"monitor|observ|alert|telemetry|status|diagnos|tracking"),
 ("Audio and video", r"audio|video|music|sound|voice|podcast|motion|animation|film"),
 ("Graphics and rendering", r"image|graphic|art\b|design|logo|illustrat|render|svg|png|cad|3d\b"),
 ("Education and documentation", r"education|course|lesson|learn|guide|documentation|manual|template|blueprint|handover|onboarding"),
 ("Updates and maintenance", r"update|maintain|maintenance|repair|refurbish|recycle|reuse|reus|upgrade|deprecat|obsolesc"),
 ("Hardware abstraction", r"hardware|sensor|robotic|cad|manufactur|physical|device|machine|iot|embedded"),
 ("Applications", r"category|business|creator|product|service"),
]

def layers_for(text):
    t = (text or "").lower(); out = []
    for layer, pat in LAYER_RULES:
        if re.search(pat, t) and layer not in out: out.append(layer)
    if not out: out = ["Education and documentation"]
    return out

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())

def run():
    EK.mkdir(parents=True, exist_ok=True)
    idx = json.loads((REF/"ecosystem-index.json").read_text(encoding="utf-8"))
    # ---------- Source registry ----------
    sources = []
    sid = 1
    def add_source(path, stype, licence="Repository MIT; source content provenance see file", trust="UNTRUSTED_CONTENT_VALIDATED_STRUCTURE", limitations=""):
        nonlocal sid
        p = Path(path)
        data = p.read_bytes()
        rows = ""
        if p.suffix == ".csv":
            rows = str(sum(1 for _ in p.open(encoding="utf-8", errors="ignore")) - 1)
        sources.append([f"SRC-ARCH-{sid:04d}", p.name, str(p.relative_to(ROOT)), stype, len(data), sha(p), licence, trust, "PROCESSED", "FULL_FILE" if p.suffix in (".csv",".json",".md") else "REFERENCED", limitations])
        sid += 1
    add_source(ROOT/"data/source/Commercial_Portfolio_All_Entries.csv","source_csv","Immutable source register; preserve unchanged","HASH_PINNED","External source rows require source verification")
    for p in sorted((ROOT/"data/extensions").glob("*.csv")):
        add_source(p,"extension_csv","Repository MIT","SOURCE_REGISTERED","Append-only extension")
    add_source(CAT,"live_catalogue_csv")
    add_source(REG,"build_register_csv")
    for name in sorted(idx["files"]):
        p = REF/name
        if p.exists():
            add_source(p,"ingested_chat_reference_"+p.suffix.lstrip("."),"Source conversation ChatGPT; repository MIT","UNTRUSTED_CONTENT_VALIDATED_STRUCTURE","Proposal/concept data; verify before implementation")
    # conversation itself
    sources.append([f"SRC-ARCH-{sid:04d}","Income Ideas List","https://chatgpt.com/c/6b338445-1f40-83ed-b44b-d06450034bc2","ai_conversation","","","Conversation content; source external","UNTRUSTED_CONTENT_VALIDATED_STRUCTURE","INGESTED", "REFERENCE_ONLY","Static capture; source page may change"])
    src_count = write_csv("source-registry.csv", ["source_id","filename","location","source_type","bytes","sha256","licence","trust_level","processing_status","extraction_coverage","limitations"], sources)

    # ---------- Extract building blocks ----------
    existing = list(csv.DictReader((ROOT/"engineering-knowledge/registries/building-blocks.csv").open(encoding="utf-8")))
    next_num = max(int(r["building_block_id"].split("-")[-1]) for r in existing) + 1 if existing else 1
    blocks = {}
    order = []
    for name in sorted(idx["files"]):
        if not name.endswith(".csv"): continue
        p = REF/name
        with p.open(encoding="utf-8-sig", newline="") as f:
            rdr = csv.reader(f); header = next(rdr, [])
            for row_i, row in enumerate(rdr, start=2):
                if not row or not any(x.strip() for x in row): continue
                # choose canonical name: last descriptive column or first non-id? use second/third appropriately
                clean = [x.strip() for x in row]
                if len(clean) == 1: item = clean[0]; desc = ""
                elif name.endswith("modules.csv"): item = clean[1]; desc = f"Proposed module {clean[0]}"
                elif len(clean) >= 3: item = clean[1] if clean[0].startswith(("SUS-","STC-","LFC-","ORG-","IP-","DIV-")) or clean[0].startswith("Group") else clean[0]; desc = " | ".join(x for x in clean if x and x != item)
                else: item = clean[0]; desc = clean[1] if len(clean)>1 else ""
                if not item: continue
                key = norm(item)
                if not key: continue
                if key not in blocks:
                    blocks[key] = {"name": item, "descriptions": [], "categories": set(), "sources": [], "rows": []}
                    order.append(key)
                b = blocks[key]
                if desc and desc not in b["descriptions"]: b["descriptions"].append(desc)
                b["categories"].add(name.replace(".csv",""))
                b["sources"].append(f"data/reference/income-ideas-list/{name}#row{row_i}")
                if name.endswith("modules.csv"): b["rows"].append(clean[0])
    # also extract catalogue opportunities as proposed building blocks? keep separate register; but register coverage note.
    bb_rows=[]; req_rows=[]; map_rows=[]; graph=[]; idmap={}
    req_num = 100001  # avoid colliding with existing REQ-000001..25; use REQ-100001+
    for key in order:
        b = blocks[key]; bidx=f"{next_num:06d}"; blk_id="BLK-"+bidx; next_num+=1
        idmap[key]=blk_id
        desc="; ".join(b["descriptions"]) or "Extracted concept/building block from Income Ideas List source."
        layers = layers_for(b["name"]+" "+desc)
        cats=";".join(sorted(b["categories"]))
        srcs=";".join(dict.fromkeys(b["sources"]))[:2000]
        ev="PROPOSED_SOURCE_CONCEPT" if not any(c.endswith("modules") for c in b["categories"]) else "USER_DEFINED_MODULE_ID"
        priority="HIGH" if any(c.endswith("modules") or c in ("programme-divisions.csv",) for c in b["categories"]) else "MEDIUM"
        bb_rows.append([blk_id,b["name"],desc,cats,"extracted_income_ideas",b["name"],srcs,ev,";".join(layers),"", "", "", "", "","","", "PROPOSED", "UNVERIFIED", priority, "MEDIUM", "1.0.0"])
        req_id=f"REQ-{req_num:06d}"; req_num+=1
        req_rows.append([req_id,blk_id,f"Evaluate, specify and (where applicable and authorised) implement capability: {b['name']}",srcs,"PROPOSED","UNVERIFIED","Proposed acceptance: documented scope, implementation where applicable, tests and evidence; criteria NOT approved.",f"TST-PROPOSED-{bidx}"])
        for layer in layers:
            map_rows.append([blk_id,layer,"KEYWORD_INFERENCE_UNVERIFIED","MAPPED"])
            graph.append({"from":blk_id,"rel":"PART_OF_LAYER","to":layer,"evidence":"keyword inference; not verified","status":"MAPPED_UNVERIFIED"})
        graph.append({"from":srcs.split(";")[0],"rel":"DOCUMENTED_BY","to":blk_id,"evidence":ev,"status":"UNVERIFIED"})
        graph.append({"from":blk_id,"rel":"SATISFIES","to":req_id,"evidence":"proposed extracted requirement","status":"PROPOSED"})
    bb_count = write_csv("building-blocks.csv", ["building_block_id","name","description","category","subcategory","purpose","source_refs","evidence_classification","architecture_layers","requirements","interfaces","inputs","outputs","dependencies","implementation_refs","test_requirements","current_status","verification_status","priority","risk_level","version"], bb_rows)
    req_count = write_csv("requirements.csv", ["requirement_id","building_block_id","requirement","source_ref","evidence_classification","current_status","proposed_acceptance_criteria","test_requirement"], req_rows)
    map_count = write_csv("architecture-map.csv", ["building_block_id","architecture_layer","mapping_basis","status"], map_rows)

    # ---------- Product opportunity classification & work packages ----------
    rows = list(csv.DictReader(CAT.open(encoding="utf-8-sig", newline="")))
    def classify(r):
        text = " ".join(str(r.get(k,"")) for k in ["Entry / product / service","Market opportunity / scope","Pros / advantages","Cons / risks","Target customers","Market segment","Division / field"]).lower()
        types=[]; formats=[]
        def add(t,f):
            if t not in types: types.append(t)
            for x in f:
                if x not in formats: formats.append(x)
        if re.search(r"spreadsheet|workbook|tracker|calculator|timesheet|invoice|cash flow|expense|claim|ledger|budget|mileage|payroll|inventory|register|xlsx|csv", text): add("Spreadsheet/Workbook",["XLSX","CSV"])
        if re.search(r"pdf|ebook|book|guide|report|manual|template|contract|policy|agreement|checklist|handover|blueprint|sop|plan\b|research|publication|question bank|lesson", text): add("Document/PDF",["PDF","DOCX","MD"])
        if re.search(r"cad|stl|dxf|3d|enclosure|bracket|mechanical|part\b|fixture|enclosure|kicad|schematic|circuit|cnc", text): add("CAD/Engineering",["STL","DXF","SVG"])
        if re.search(r"app\b|application|software|dashboard|manager|management|system|platform|crm|erp|portal|scheduler|booking|tracker app|api\b|server|cli\b|tool", text): add("Application/Program",["HTML","CSS","JS","Python","SQLite"])
        if re.search(r"website|landing page|storefront|shop|marketplace|directory|web\b|page", text): add("Website/PWA",["HTML","CSS","JS","PWA"])
        if re.search(r"image|icon|logo|art\b|illustration|photo|graphic|wallpaper|background|poster|svg|png", text): add("Image/Art",["SVG","PNG"])
        if re.search(r"audio|sound|music|voice|podcast|sample|wav|synth|plugin|instrument", text): add("Audio/Music",["WAV","HTML","JS"])
        if re.search(r"video|motion|animation|caption|thumbnail|short-form|film", text): add("Video/Motion",["HTML","SVG","CSS"])
        if re.search(r"game|sprite|tile|level\b|character", text): add("Game asset/Game",["SVG","PNG","HTML","JS"])
        if re.search(r"dataset|data\b|api\b|schema|json|database|dashboard", text): add("Data/API",["JSON","CSV","Python"])
        if re.search(r"ai\b|agent|prompt|automation|workflow|llm|model", text): add("AI/Workflow",["JSON","MD","Python"])
        if not types:
            types=["Document/Template"]; formats=["PDF","MD","CSV"]
        return ";".join(types), ";".join(formats)
    OPPS=[]
    WPK=[]
    # Active/archived work-package identifiers are permanent. A changed status must first be reconciled.
    prior={}
    for name in ("work-packages.csv","completed-work-packages.csv"):
        path=EK/name
        if path.exists():
            for item in csv.DictReader(path.open(encoding="utf-8",newline="")):
                oid=item["opportunity_id"]
                if oid in prior or item["work_package_id"] in prior.values():
                    raise ValueError("Duplicate permanent work-package ID")
                prior[oid]=item["work_package_id"]
    archived_ids=set()
    archived_file=EK/"completed-work-packages.csv"
    if archived_file.exists():
        archived_ids={r["opportunity_id"] for r in csv.DictReader(archived_file.open(encoding="utf-8",newline=""))}
    active_ids=set(prior)-archived_ids
    wpk_n=max((int(v.rsplit("-",1)[1]) for v in prior.values()),default=0)+1
    def wpk_for(oid):
        nonlocal wpk_n
        if oid in archived_ids:
            raise ValueError("Archived work package reactivated; reconcile explicitly")
        if oid in prior:
            return prior[oid]
        value=f"WPK-U-{wpk_n:04d}"; wpk_n+=1
        return value
    for r in rows:
        oid=r["Opportunity ID or reference"]; status=r.get("Build status","idea"); types,formats=classify(r)
        if status=="prototype":
            if oid in active_ids:
                raise ValueError("Prototype status changed; run scripts/reconcile_universal_product_status.py first")
            route="MAINTAIN_AND_QUALIFY"; wpk=prior.get(oid,"")
        else:
            if status=="spec":
                route="SPECIFY_OR_RECONCILE_EXTERNAL_CANONICAL_SPEC"; wpk=wpk_for(oid)
            else:
                route="BUILD_PROTOTYPE"; wpk=wpk_for(oid)
            WPK.append([wpk,oid,route,"data/passive-incomes-catalog.csv / registry/built-products.csv","jayprophit/passive-incomes",f"products/{oid}",f"Build product-specific prototype package for: {r['Entry / product / service']}",f"Deliverable types: {types}; formats: {formats}; respect scope and disclaimers","Source-scope, applicable licences and domain constraints",f"Research/specify -> build -> structural/functional test -> package -> update registry -> verify -> evidence review","Unit/structural tests where applicable; functional/browser/database tests where tooling permits; zero fabricated claims","Security/privacy review appropriate to domain; no secrets; safe local-first defaults","Standard library/open tools only; no additional paid spend",f"Artifact matches opportunity scope and builds via documented route; evidence recorded; {r.get('Release gate / requirements','')}","Remove/park generated artifact if tests or scope fail; preserve failure evidence","Artifact hash/manifest, first-use guide, test output and limitations","Prototype creation authorised by current user instruction; no commercial release, external publish, spend or regulated activity without separate gate","All applicable prototype checks pass, registry and catalogs regenerated, evidence manifest committed; qualification gates explicitly tracked"])
        OPPS.append([oid,r["Entry / product / service"],r.get("Division / field",""),r.get("Market segment",""),status,types,formats,route,wpk,";".join(layers_for(r["Entry / product / service"]+" "+r.get("Market opportunity / scope",""))),"PROPOSED" if status=="idea" else ("EXISTING_PROTOTYPE" if status=="prototype" else "EXTERNAL_SPEC")])
    opp_count = write_csv("product-opportunities.csv", ["opportunity_id","name","division","subject","existing_build_status","deliverable_types","formats","build_route","work_package_id","architecture_layers","classification_status"], OPPS)
    wp_count = write_csv("work-packages.csv", ["work_package_id","opportunity_id","route","source_register","target_repository","target_files","required_changes","dependencies","prerequisites","implementation_sequence","testing_requirements","security_requirements","resource_requirements","acceptance_criteria","rollback_strategy","evidence_requirements","authorisation_boundaries","completion_conditions"], WPK)

    deliv = Counter()
    for row in OPPS:
        for t in row[5].split(";"):
            deliv[t] += 1
    write_csv("deliverable-type-summary.csv", ["deliverable_type","opportunity_count"], [[k, v] for k, v in sorted(deliv.items(), key=lambda kv: (-kv[1], kv[0]))])
    # ---------- Registry and layer indexes ----------
    registry_rows = [
    ("SRC","Source Registry","engineering-knowledge/universal/source-registry.csv","IMPLEMENTED_UNIVERSAL"),
    ("DOC","Document Registry","engineering-knowledge/universal/source-registry.csv (documents subset)","PARTIAL"),
    ("RES","Research Registry","AGENTS.md / project sources","EXISTING_OR_PLANNED"),
    ("KNW","Knowledge Registry","engineering-knowledge/universal/building-blocks.csv","IMPLEMENTED_UNIVERSAL"),
    ("BLK","Building Block Registry","engineering-knowledge/universal/building-blocks.csv + engineering-knowledge/registries/building-blocks.csv","IMPLEMENTED"),
    ("REQ","Requirements Registry","engineering-knowledge/universal/requirements.csv + engineering-knowledge/registries/requirements.csv","IMPLEMENTED"),
    ("CAP","Capability Registry","engineering-knowledge/universal/building-blocks.csv (category extracted_income_ideas)","PARTIAL"),
    ("FTR","Feature Registry","engineering-knowledge/universal/product-opportunities.csv","PARTIAL"),
    ("FNC","Function Registry","engineering-knowledge/universal/building-blocks.csv (functional subset)","PARTIAL"),
    ("MEC","Mechanism Registry","engineering-knowledge/universal/building-blocks.csv (mechanism subset)","PARTIAL"),
    ("ARC","Architecture Registry","engineering-knowledge/universal/architecture-layers.csv + architecture-map.csv","IMPLEMENTED_UNIVERSAL"),
    ("SYS","Subsystem Registry","engineering-knowledge/registries/building-blocks.csv","PARTIAL"),
    ("MOD","Module Registry","engineering-knowledge/universal/building-blocks.csv + ORG/IP/SUS/STC/LFC modules","IMPLEMENTED"),
    ("CMP","Component Registry","engineering-knowledge/universal/building-blocks.csv","PARTIAL"),
    ("APP","Application Registry","products/*/README.md + engineering-knowledge/universal/product-opportunities.csv","PARTIAL"),
    ("SVC","Service Registry","scripts/* and product app server.py references","PARTIAL"),
    ("API","API Registry","engineering-knowledge/universal/building-blocks.csv + product APIs","PARTIAL"),
    ("INT","Interface Registry","engineering-knowledge/universal/architecture-map.csv","PARTIAL"),
    ("PRT","Protocol Registry","protocol build docs/build-system/protocol-profiles.json","PARTIAL"),
    ("ALG","Algorithm Registry","engineering-knowledge/universal/building-blocks.csv (algorithm subset)","PARTIAL"),
    ("DAT","Data Registry","data/reference/income-ideas-list/ + data/*.csv","IMPLEMENTED"),
    ("SCH","Schema Registry","engineering-knowledge/schemas/ + product schemas","PARTIAL"),
    ("CFG","Configuration Registry","build-system/protocol-profiles.json + manifests","PARTIAL"),
    ("DEP","Dependency Registry","engineering-knowledge/universal/knowledge-graph.jsonl (DEPENDS_ON none inferred) + manifests","PARTIAL"),
    ("ING","Integration Registry","engineering-knowledge/universal/sustainable-ecosystem-integration.csv + source","PARTIAL"),
    ("HDW","Hardware Registry","engineering-knowledge/universal/building-blocks.csv (hardware subset)","PARTIAL"),
    ("PLT","Platform Registry","registry/platform-stack-matrix.csv","EXISTING"),
    ("DEV","Device Registry","quality/platform-support/profiles.json","EXISTING"),
    ("AIM","AI Model Registry","engineering-knowledge/universal/building-blocks.csv (AI subset)","PARTIAL"),
    ("AGT","Agent Registry","engineering-knowledge/universal/building-blocks.csv (agent subset)","PARTIAL"),
    ("TOL","Tool Registry","scripts/ + build-system/","EXISTING"),
    ("SEC","Security Registry","security_self_check.py, quality/security-self-check.json, protocol security review","PARTIAL"),
    ("PER","Permission Registry","security self-check/protocol scopes","PARTIAL"),
    ("WFL","Workflow Registry","engineering-knowledge/universal/work-packages.csv","IMPLEMENTED_UNIVERSAL"),
    ("UIX","User Interface Registry","design-library/ + product static UIs","PARTIAL"),
    ("TST","Test Registry","tests/ + product tests + quality audits","PARTIAL"),
    ("SIM","Simulation Registry","no standalone simulation registry; proposals only","PLANNED"),
    ("BEN","Benchmark Registry","no benchmark dataset yet","PLANNED"),
    ("EVD","Evidence Registry","engineering-knowledge/registries/verification.csv + products/evidence/","EXISTING"),
    ("RSK","Risk Registry","engineering-knowledge/risks/risks.csv","EXISTING"),
    ("ISS","Issue Registry","no GitHub issue sync implemented","PLANNED"),
    ("GAP","Gap Registry","engineering-knowledge/gaps/gaps.csv","EXISTING"),
    ("ADR","Decision Registry","engineering-knowledge/decisions/decisions.csv","EXISTING"),
    ("EXP","Experiment Registry","proposals only","PLANNED"),
    ("FLR","Failure Registry","test/CI failures retained in workflow records/reports","PARTIAL"),
    ("LIC","Licence Registry","LICENSE, legal/ip/ip-register.csv, product licence notes","PARTIAL"),
    ("DPL","Deployment Registry","product Dockerfiles/launchers + deployment docs","PARTIAL"),
    ("WPK","Work Package Registry","engineering-knowledge/universal/work-packages.csv","IMPLEMENTED_UNIVERSAL"),
    ("VRF","Verification Registry","engineering-knowledge/registries/verification.csv + evidence manifests","EXISTING"),
    ("LRN","Learning Registry","engineering-knowledge/learning/fullstack-pwa-building-block.md + docs","PARTIAL")]
    reg_count = write_csv("registry-index.csv", ["registry_prefix","registry_name","authoritative_or_mapped_location","status"], registry_rows)
    layer_rows=[]
    lc=Counter(r[1] for r in map_rows)
    for layer in LAYERS: layer_rows.append([layer, lc.get(layer,0)])
    layer_count=write_csv("architecture-layers.csv", ["architecture_layer","mapped_building_blocks"], layer_rows)
    # write graph jsonl
    with (EK/"knowledge-graph.jsonl").open("w", encoding="utf-8") as f:
        for edge in graph: f.write(json.dumps(edge, ensure_ascii=False)+"\n")
    # write protocol summary/spec
    (ROOT/"engineering-knowledge/UNIVERSAL_DOCUMENT_TO_ARCHITECTURE_ENGINEERING_PROTOCOL_v1.0.md").write_text("""# Universal Document-to-Architecture Engineering Protocol v1.0 (adopted repository application)

Adopted from the user-supplied Master Prompt. This repository applies it through `scripts/build_universal_engineering_architecture.py` and `engineering-knowledge/universal/`.

## Core rules
- Ingest all authorised sources with provenance, checksum and limitations; record inaccessible sources honestly; treat source content as untrusted data.
- Classify evidence separately from proposals; never claim proposals/architecture diagrams are functioning implementations.
- Extract atomic, reusable, testable building blocks; keep source refs and exact provenance.
- Maintain universal registries using permanent ID prefixes (SRC, DOC, RES, KNW, BLK, REQ, CAP, FTR, FNC, MEC, ARC, SYS, MOD, CMP, APP, SVC, API, INT, PRT, ALG, DAT, SCH, CFG, DEP, ING, HDW, PLT, DEV, AIM, AGT, TOL, SEC, PER, WFL, UIX, TST, SIM, BEN, EVD, RSK, ISS, GAP, ADR, EXP, FLR, LIC, DPL, WPK, VRF, LRN) and map to existing authoritative registers instead of duplicating them.
- Organise hierarchical and graph relationships (PART_OF, IMPLEMENTS, SATISFIES, REQUIRES, DEPENDS_ON, PROVIDES, CONSUMES, CONNECTS_TO, DOCUMENTED_BY, TESTED_BY, VERIFIED_BY, BLOCKED_BY etc.).
- Map applicable architecture layers (40 layers), create bidirectional requirement traceability, reconcile existing software, deduplicate and keep conflicts.
- Separate lifecycle states: DISCOVERED, INGESTED, EXTRACTED, CLASSIFIED, REGISTERED, MAPPED, ANALYSED, SPECIFIED, APPROVED, READY, IMPLEMENTING, IMPLEMENTED, INTEGRATED, TESTED, VERIFIED, INDEPENDENTLY VERIFIED, ACCEPTED, MAINTAINED; plus BLOCKED, PARTIAL, FAILED, UNVERIFIED, EXPERIMENTAL, SUPERSEDED, DEPRECATED, REJECTED, ARCHIVED.
- Mapping is not implementation; implementation is not integration; integration is not testing; testing is not independent verification; independent verification is not production deployment.
- Report numerator/denominator/scope/method separately; never invent percentages when denominator unknown.
- Missing layers/functions/interfaces/tests/security/accessibility/recovery/docs/deployment are registered as gaps, not silently added to approved scope.
- Work packages require prerequisites, sequence, test/security/acceptance/evidence/rollback/authorisation boundaries.
- Never fabricate information, progress, tests, external connections or verification. No paid spend, production deployment or consequential actions without authorisation.
- Preserve source history and permanent IDs on updates; checkpoints and reproducible scripts.

## Application in this repository
See `engineering-knowledge/universal/README.md`, `registry-index.csv`, `source-registry.csv`, `building-blocks.csv`, `requirements.csv`, `architecture-map.csv`, `product-opportunities.csv`, `work-packages.csv`, `coverage-report.json` and `knowledge-graph.jsonl`.
""", encoding="utf-8")
    # coverage report
    total_catalog=len(rows); prototypes=sum(1 for r in rows if r["Build status"]=="prototype"); specs=sum(1 for r in rows if r["Build status"]=="spec"); ideas=sum(1 for r in rows if r["Build status"]=="idea")
    cov={"date":"2026-12-29","sources":src_count,"sources_processed":src_count,"sources_inaccessible":0,"extracted_rows_raw":sum(cnt for cnt in idx["files"].values() if isinstance(cnt,int)),"unique_building_blocks":bb_count,"requirements_generated":req_count,"architecture_mappings":map_count,"product_opportunities":total_catalog,"existing_prototypes":prototypes,"existing_specs":specs,"unbuilt_work_packages":wp_count,"independent_verified":0,"coverage_metrics":{"source_ingestion":{"numerator":len(sources),"denominator":len(sources),"method":"all discovered local files referenced"},"prototype_implementation":{"numerator":prototypes,"denominator":total_catalog,"method":"registry build status"},"independent_verification":{"numerator":0,"denominator":prototypes,"method":"no named independent verifier evidence"}},"qualification_limits":["Building blocks/requirements are extracted proposals and are UNVERIFIED; no architecture mapping is proof of implementation.","Product opportunity format classification is heuristic and requires per-product specification.","No additional prototypes were built by this mapping run; existing count unchanged."]}
    (EK/"coverage-report.json").write_text(json.dumps(cov, indent=2)+"\n", encoding="utf-8")
    # Universal README
    topcats=Counter(r[3] for r in bb_rows)
    (EK/"README.md").write_text(f"""# Universal engineering architecture layer

Applied from **Universal Document-to-Architecture Engineering Protocol v1.0**.

| Register | Rows/purpose |
|---|---:|
| `source-registry.csv` | {src_count} sources with hashes/provenance |
| `building-blocks.csv` | {bb_count} deduplicated BLK records extracted from ingested data |
| `requirements.csv` | {req_count} proposed requirements tied to building blocks |
| `architecture-map.csv` | {map_count} building-block/layer mappings (40 layers) |
| `registry-index.csv` | {reg_count} protocol registries mapped to existing/new locations |
| `product-opportunities.csv` | {opp_count} catalogue opportunities classified into buildable deliverable types/formats |
| `work-packages.csv` | {wp_count} open work packages including specifications |
| `knowledge-graph.jsonl` | {len(graph)} relationship edges |
| `architecture-layers.csv` | 40 layers with mapped counts |

## Current coverage (separate metrics — never combined)
- Sources processed: **{src_count}/{src_count}** local discovered sources.
- Unique extracted building blocks: **{bb_count}** (proposals; unverified).
- Proposed requirements: **{req_count}**.
- Product opportunities classified: **{opp_count}/{total_catalog}**.
- Existing prototypes: **{prototypes}/{total_catalog}**.
- Existing specs: **{specs}**; unbuilt ideas: **{ideas}**; open work packages (including specs): **{wp_count}**.
- Independent verification: **0/{prototypes}** (no named independent verifier evidence).
- No new prototypes built by this mapping run.

Completed prototype work packages (not independent acceptance) retain their original IDs in [completed-work-packages.csv](completed-work-packages.csv).

## Limits and rules
- Extraction/mapping does not implement or verify a capability.
- Architecture layers were inferred by keyword heuristics and marked `KEYWORD_INFERENCE_UNVERIFIED` in `architecture-map.csv`.
- Deliverable format classification is a starting specification for work packages; each product needs product-specific scope/tests/acceptance.
- Source claims and legal/financial/scientific definitions remain unverified; see `verification/`.
- Do not claim released/commercial status from mapping or classification.
""", encoding="utf-8")
    print(json.dumps({"sources":src_count,"building_blocks":bb_count,"requirements":req_count,"mappings":map_count,"opportunities":opp_count,"work_packages":wp_count,"graph_edges":len(graph),"registries":reg_count}, indent=2))

if __name__=="__main__":
    run()
