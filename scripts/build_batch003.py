#!/usr/bin/env python3
"""Build original, self-contained digital starter products for Batch 003.

No network, credentials, financial execution, external providers or paid services.
Deterministic ZIP packages contain the editable source and usage instructions.
"""
from __future__ import annotations
import csv
import hashlib
import io
import json
import math
import struct
import inspect
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAMP = (2026, 12, 29, 0, 0, 0)
PACKAGES = {}

def md(s):
    return inspect.cleandoc(s) + "\n"

def js(s):
    return json.dumps(s, indent=2, ensure_ascii=False) + "\n"

def csvtext(header, rows=()):
    f = io.StringIO(newline="")
    w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
    return f.getvalue()

def add(oid, name, description, files):
    assert oid not in PACKAGES
    files = dict(files)
    files["LICENSE.txt"] = (ROOT/"LICENSE").read_text() if (ROOT/"LICENSE").is_file() else (
        "MIT License\n\nCopyright (c) 2026 Jonathan Powell\n\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy "
        "of this software and associated documentation files (the \"Software\"), to deal "
        "in the Software without restriction, including without limitation the rights "
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies "
        "of the Software, and to permit persons to whom the Software is furnished to do "
        "so, subject to the following conditions:\n\nThe above copyright notice and this "
        "permission notice shall be included in all copies or substantial portions of "
        "the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, "
        "EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, "
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS "
        "OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER "
        "IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION "
        "WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n")
    PACKAGES[oid] = (name,description,files)

# OP-006: prompt library scoped to independent engineering tasks.
prompt_topics = [
 ("01-scope","Scope and acceptance criteria","Given the product idea and existing requirements, state measurable outcomes, exclusions and acceptance checks. Separate mandatory, optional and unknown requirements. Identify blockers and dependencies; do not invent owner decisions."),
 ("02-architecture","Architecture and interfaces","Map inputs, outputs, data ownership, modules, contracts, failure modes and integration boundaries. Propose the smallest change compatible with the existing architecture. Give interface examples, migration implications and verification plan."),
 ("03-repository-audit","Repository and asset audit","Inventory actual files, tests, branches and dependencies. Cross-reference each requirement to path and evidence. Mark implemented, partial, absent and unverified distinctly. Do not claim an existing module works solely because it exists."),
 ("04-implementation","Bounded implementation","Implement only the approved scope in the supplied workspace. Preserve unrelated files and public contracts, use existing dependencies and write tests. Stop on missing credentials, paid execution or dangerous migration; return a reproducible diff and test commands."),
 ("05-defect","Defect reproduction","Reproduce the reported symptom using the smallest deterministic case. Record expected versus observed behavior, exact environment, and root cause evidence. Propose a regression test before fixing; avoid broad refactors."),
 ("06-tests","Functional and adversarial tests","Construct normal, boundary, invalid, duplicate, stale and recovery cases. Define observable passing criteria and test isolation. Report each actual command and result including skips, failures and unsupported coverage."),
 ("07-security","Security and privacy review","Identify trust boundaries, secrets, data flows, dependencies and permission checks. Review validation, access control, error handling and data minimisation. Only test authorised systems; record reproducible findings and mitigation evidence."),
 ("08-independent-review","Independent verification","Use supplied requirements and exact candidate revision, not the author's assertions. Re-run applicable checks in the available environment. Separate verified findings, missing evidence, limitations and acceptance recommendation; never fabricate independent approval."),
 ("09-migration","Migration and data preservation","Map old to new identifiers and contracts. Define backup, rollback, preservation tests, compatibility and an explicit cutover gate. Do not delete or retire originals without evidence and authorisation."),
 ("10-release","Release readiness","Check exact build identity, functionality, licences, security, documentation, delivery and support. Separate prototype, release candidate, qualified build and commercial availability. List blockers and real evidence; do not claim deployment without verification."),
 ("11-commercial","Product extraction","Find a minimally scoped reusable capability and its original asset owner. Define customer workflow, proof-of-value experiment, delivery package and commercial readiness checks. Distinguish proposed prices from measured sales."),
 ("12-handoff","Engineering handoff","Provide current revision, completed work, actual test results, unresolved defects, next bounded task, inputs needed and permitted execution limits. Preserve permanent IDs and cite files or commits; do not include credentials or private internal reasoning."),
]
prompt_files={"README.md":md("""
    # AI engineering prompt pack
    Twelve reusable, provider-independent prompts. Fill the bracketed fields with actual project context. Use the prompt appropriate to your current task; never send secrets or confidential data to an unauthorised model. These templates do not grant tool access or certify engineering results.
    """),"PROMPT-INPUTS.md":md("""
    # Input sheet
    Project and repository: [ ] | candidate revision: [ ] | required output: [ ]
    Approved scope: [ ] | requirements/acceptance evidence: [ ] | constraints: [ ]
    Available tools: [ ] | permitted network/writes: [ ] | expenditure limit: [ ]
    Existing findings: [ ] | expected handoff format: [ ]
    """)}
for slug,title,instructions in prompt_topics:
    prompt_files[f"prompts/{slug}.md"]=md(f"""
    # {title}
    Project: [project and revision]
    Task and evidence: [requirements, files, observations]
    Constraints: [permissions, budget, data handling, exclusions]
    ## Work
    {instructions}
    ## Return
    1. Outcome and scope.
    2. Observations supported by file, command or source reference.
    3. Proposed or completed changes, explicitly distinguished.
    4. Verification attempted and results (including failures).
    5. Open risks, next action and required permission.
    """)
add("OP-006","AI_Engineering_Prompt_Pack","Twelve reusable engineering prompts with input and evidence templates.",prompt_files)

# OP-007: declarative workflow with fail-closed transition example.
stages=["discover","specify","design","build","test","review","release_review","released"]
workflow={"version":1,"initial":"discover","stages":[{"id":s,"required_evidence":e} for s,e in zip(stages,[[],["scope"],["criteria"],["architecture"],["diff"],["test_results"],["independent_review","rights_review"],["delivery_test","release_authorization"]])],"transitions":{a:[b] for a,b in zip(stages,stages[1:])},"terminal":["released"],"default_spend_limit_gbp":0,"external_actions":"require explicit authorisation"}
gate_code=md('''
    """Offline transition verifier; does not execute commands."""
    import json
    from pathlib import Path
    def transition(config, current, target, evidence):
        if target not in config["transitions"].get(current, []):
            raise ValueError("Transition is not permitted")
        spec=next(s for s in config["stages"] if s["id"]==target)
        missing=[k for k in spec["required_evidence"] if not isinstance(evidence.get(k),str) or not evidence[k].strip()]
        if missing: raise ValueError("Missing evidence: "+", ".join(missing))
        return target
    if __name__=="__main__":
        import argparse
        p=argparse.ArgumentParser()
        p.add_argument("current");p.add_argument("target");p.add_argument("evidence")
        a=p.parse_args()
        print(transition(json.loads(Path(__file__).with_name("workflow.json").read_text()),a.current,a.target,json.loads(a.evidence)))
    ''')
add("OP-007","Autonomous_Development_Workflow_Templates","Editable workflow definition, stage checklist, handoff and offline transition validation.",{
 "README.md":md("""# Autonomous development workflow
    The JSON defines a bounded, human-governed lifecycle. Edit it for your project. The Python example verifies sequential transitions using evidence references; it does not establish that evidence is true, run agents, deploy or spend money. Run python3 gate.py discover specify '{"scope":"scope.md"}'.
    """),
 "workflow.json":js(workflow),"gate.py":gate_code,"evidence-record.json":js({"work_id":"","revision":"","stage":"","evidence":{},"owner":"","limitations":[]}),"HANDOFF.md":md("""
    # Work package handoff
    ID / revision: [ ]
    Requirements / acceptance tests: [ ]
    Current stage / evidence: [ ]
    Failed or missing checks: [ ]
    Next permitted transition: [ ]
    Approval / expenditure boundary: [ ]
    """),"CHECKLIST.md":md("""
    # Stage checklist
    - Discover source work and ownership.
    - Specify requirements and acceptance checks.
    - Design interfaces, migrations and rollback.
    - Build a bounded change and preserve unrelated files.
    - Test actual workflows, report failures and limitations.
    - Independently review the exact candidate.
    - Confirm rights, release requirements and delivery.
    - Record authorised release evidence.
    """)})

# OP-012: portable role and communication configurations (not a live agent platform).
profile_roles={"planner":{"can":["read","propose"],"cannot":["deploy","spend"]},"builder":{"can":["read","write_workspace","run_local_tests"],"cannot":["deploy","spend"]},"reviewer":{"can":["read","run_local_tests","review"],"cannot":["approve_own_work","deploy","spend"]}}
profiles={}
for name,agents in [("solo-assisted",[("a-plan","planner"),("a-build","builder"),("human-review","reviewer")]),("three-role-team",[("a-plan","planner"),("a-build","builder"),("a-review","reviewer")]),("five-role-team",[("a-plan","planner"),("a-build-1","builder"),("a-build-2","builder"),("a-review-1","reviewer"),("a-review-2","reviewer")])]:
    profiles[f"profiles/{name}.json"]=js({"name":name,"provider":"user-selected","budget_gbp":0,"allow_network":False,"agents":[{"id":id,"role":role} for id,role in agents],"roles":profile_roles,"message_schema":{"task_id":"string","from":"agent_id","to":"agent_id","revision":"string","evidence":"list of file/commit references","status":"proposed|in_progress|tested|blocked|reviewed"}})
add("OP-012","AI_Agent_Team_Configuration_Pack","Three portable team configurations, explicit role boundaries and handoff schema.",{
 **profiles,"README.md":md("""
    # AI agent teams
    Three editable JSON profiles for solo-assisted, three-role and five-role workflows. Map role IDs to your authorised agent runtime and provider. Default budget is zero and network is disabled; no credentials or runtime execution is included. Use separate reviewer identity and qualify actual runtime authorization before deployment.
    """),"TASK.json":js({"task_id":"","scope":"","candidate_revision":"","assigned_builder":"","assigned_reviewer":"","required_evidence":[],"budget_gbp":0,"network_allowed":False,"status":"proposed"}),
 "validate.py":md('''
    import json,sys
    from pathlib import Path
    def validate(d):
        ids=[a["id"] for a in d["agents"]]
        assert len(set(ids))==len(ids) and d["budget_gbp"]==0 and not d["allow_network"]
        assert all(a["role"] in d["roles"] for a in d["agents"])
        assert any(a["role"]=="builder" for a in d["agents"]) and any(a["role"]=="reviewer" for a in d["agents"])
        for role in d["roles"].values():
            assert "spend" not in role["can"] and "deploy" not in role["can"]
        return len(ids)
    if __name__=="__main__":
        for p in Path(sys.argv[1]).glob("*.json"):
            print(p.name,validate(json.loads(p.read_text())))
    ''')})

# OP-015: editable business documents; no invented legal boilerplate.
doc_templates={
 "project-brief.md":("# Project brief",["Customer and contact","Problem and desired outcome","In scope","Out of scope","Deliverables and milestones","Constraints","Acceptance checks","Approval and unresolved questions"]),
 "quote-scope.md":("# Quote and scope worksheet",["Customer / project","Deliverable and quantity","Price and pricing basis","Assumptions and exclusions","Delivery dates","Change-request process","Acceptance and expiry of quote","Review before issuing"]),
 "change-request.md":("# Change request",["Request ID and current revision","Requested change","Reason and requester","Time / cost / scope impact","Alternatives","Decision and owner","Acceptance checks"]),
 "meeting-actions.md":("# Meeting and action record",["Date and attendees","Purpose","Decisions and evidence","Open questions","Actions and owners","Next review"]),
 "handover.md":("# Delivery handover",["Deliverable, version and link","Acceptance checks and results","How to use","Known limitations","Support route","Customer receipt / feedback"]),
 "risk-register.md":("# Risk and issue register",["Risk ID / description","Likelihood / impact (defined by project)","Mitigation","Owner / due date","Evidence and current status"]),
 "service-offer.md":("# Service offer worksheet",["Customer problem","Narrow deliverable","Price hypothesis","Inputs required","Delivery workflow","Limitations","Evidence of quality","Pilot feedback"]),
}
add("OP-015","Business_Document_Template_Bundle","Seven editable operational documents and an action register.",{
 "README.md":md("""# Business administration templates
    Duplicate the Markdown files for each engagement. Fill fields with verified facts. These are operational worksheets, not legal contracts or statutory documents. Review scope, applicable terms, tax and regulatory requirements before use.
    """),
 **{k:md(v[0]+"\n\n"+"\n\n".join("## "+s+"\n[Complete here]" for s in v[1])) for k,v in doc_templates.items()},
 "actions.csv":csvtext(["Action_ID","Project_ID","Owner","Action","Due_date","Status","Evidence","Next_review"])})

# OP-017: original desk cable organiser, closed triangulated mesh, mm.
def cable_mesh(length=84,width=30,base=3,height=14,teeth=((0,5),(16,22),(34,40),(54,60),(78,84))):
    voxels={(x,y,z) for x in range(length) for y in range(width) for z in range(base)}
    voxels.update((x,y,z) for lo,hi in teeth for x in range(lo,hi) for y in range(width) for z in range(base,height))
    # Each exposed quad has outward vertex winding.
    faces=[((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
           ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,1,0),[(0,1,0),(0,1,1),(1,1,1),(1,1,0)]),
           ((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)]),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)])]
    verts=[];lookup={};tri=[]
    for x,y,z in sorted(voxels):
        for (dx,dy,dz),quad in faces:
            if (x+dx,y+dy,z+dz) in voxels:continue
            ids=[]
            for a,b,c in quad:
                point=(x+a,y+b,z+c)
                if point not in lookup:lookup[point]=len(verts);verts.append(point)
                ids.append(lookup[point])
            tri.extend([(ids[0],ids[1],ids[2]),(ids[0],ids[2],ids[3])])
    return verts,tri,len(voxels)
def mesh_stl(v,t):
    buffer=io.BytesIO();buffer.write(b"Passive Incomes OP-017 original cable organiser".ljust(80,b" "));buffer.write(struct.pack("<I",len(t)))
    for x,y,z in t:
        a,b,c=v[x],v[y],v[z];ab=[b[i]-a[i] for i in range(3)];ac=[c[i]-a[i] for i in range(3)]
        normal=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
        buffer.write(struct.pack("<12fH",*normal,*a,*b,*c,0))
    return buffer.getvalue()
def archive(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(files.items()):
            entry=zipfile.ZipInfo(name,STAMP);entry.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(entry,data.encode("utf-8") if isinstance(data,str) else data)
    return b.getvalue()
v,t,volume=cable_mesh()
model='<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="1" type="model"><mesh><vertices>'+''.join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a,b,c in v)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in t)+'</triangles></mesh></object></resources><build><item objectid="1"/></build></model>'
three=archive({"[Content_Types].xml":'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',"_rels/.rels":'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',"3D/3dmodel.model":model})
add("OP-017","Original_CAD_Cable_Organiser","Original parametric cable organiser, printable STL and 3MF mesh with dimensions.",{
 "README.md":md("""# Desk cable organiser
    Original 84 × 30 × 14 mm open-slot desktop cable sorting design, with a 3 mm base and four nominal gaps of 11, 12, 14 and 18 mm. Use for loose low-voltage accessory cables only; not a clamp, electrical enclosure, strain relief or load-bearing device. Parametric SCAD, STL and 3MF are supplied. Check the actual cable diameter, slicer and printer tolerances; fabrication and functional testing have not been performed.
    """),"cable-organiser.scad":md("""
    // Millimetres. Base and teeth form one solid.
    length=84; width=30; base=3; height=14;
    tooth_ranges=[[0,5],[16,22],[34,40],[54,60],[78,84]];
    union() {
      cube([length,width,base]);
      for (r=tooth_ranges) translate([r[0],0,0]) cube([r[1]-r[0],width,height]);
    }
    """),"cable-organiser.stl":mesh_stl(v,t),"cable-organiser.3mf":three,
 "dimensions.json":js({"units":"mm","bounds":[84,30,14],"base":3,"nominal_open_gaps":[11,12,14,18],"mesh_vertices":len(v),"mesh_triangles":len(t),"solid_volume_mm3":volume})})

# OP-018: original runnable standard-library developer starter.
app=md('''
    """Example local-only service layer: task completion status."""
    from dataclasses import dataclass
    @dataclass(frozen=True)
    class Task:
        id: str
        title: str
        state: str = "open"
        def __post_init__(self):
            if not self.id.strip() or not self.title.strip() or self.state not in {"open","done"}:
                raise ValueError("invalid task")
    def summarise(tasks):
        ids=[t.id for t in tasks]
        if len(ids)!=len(set(ids)): raise ValueError("duplicate ID")
        return {"total":len(tasks),"open":sum(t.state=="open" for t in tasks),"done":sum(t.state=="done" for t in tasks)}
    ''')
add("OP-018","Developer_Starter_Kit","Runnable Python standard-library example, tests, CLI and repository structure.",{
 "README.md":md("""# Python developer starter
    Run python3 -m unittest discover -s tests -v and python3 -m starter.cli examples/tasks.json. The small task-summary app demonstrates a pure service layer, schema validation, CLI and tests. No network or third-party packages. Copy into your own repo and extend its domain logic.
    """),"starter/__init__.py":"","starter/core.py":app,"starter/cli.py":md('''
    import argparse,json
    from pathlib import Path
    from .core import Task,summarise
    def main():
        p=argparse.ArgumentParser();p.add_argument("input");a=p.parse_args()
        raw=json.loads(Path(a.input).read_text())
        print(json.dumps(summarise([Task(**r) for r in raw]),sort_keys=True))
    if __name__=="__main__":main()
    '''),
 "tests/test_core.py":md('''
    import unittest
    from starter.core import Task,summarise
    class CoreTests(unittest.TestCase):
        def test_empty(self):self.assertEqual(summarise([]),{"total":0,"open":0,"done":0})
        def test_mixed(self):self.assertEqual(summarise([Task("1","A"),Task("2","B","done")])["done"],1)
        def test_duplicate(self):
            with self.assertRaises(ValueError):summarise([Task("1","A"),Task("1","B")])
        def test_invalid_state(self):
            with self.assertRaises(ValueError):Task("1","A","unknown")
        def test_missing_title(self):
            with self.assertRaises(ValueError):Task("1","")
    '''),
 "examples/tasks.json":js([{"id":"T1","title":"Example task","state":"open"},{"id":"T2","title":"Example completed task","state":"done"}]),
 ".gitignore":"__pycache__/\n*.pyc\n.venv/\n.env\n",
 "pyproject.toml":'[project]\nname = "local-task-starter"\nversion = "0.1.0"\nrequires-python = ">=3.10"\ndependencies = []\n'})

# OP-090: open local research vault with no proprietary plugin dependency.
add("OP-090","Research_Vault_Markdown_Templates","Portable Obsidian-compatible Markdown vault with structured source and experiment records.",{
 "README.md":md("""# Research vault starter
    Extract the archive and open this folder as a vault or in a Markdown editor. Copy the templates into working folders. No plugin or account required. Keep private records outside any public repository.
    """),
 "START-HERE.md":md("""# Research workspace
    - [[Inbox]] captures questions before they become projects.
    - [[Projects]] tracks active work.
    - [[Sources]] records evidence, provenance and limitations.
    - [[Experiments]] records methods, observations and reproducibility.
    - [[Decisions]] keeps design choices and their evidence.
    """),
 "Inbox.md":"# Inbox\n\n- [ ] Record a research question.\n","Projects.md":"# Projects\n\nCopy Templates/Project.md when beginning a project.\n","Sources.md":"# Sources\n\nCopy Templates/Source.md for each source.\n","Experiments.md":"# Experiments\n\nCopy Templates/Experiment.md for each test.\n","Decisions.md":"# Decisions\n\nCopy Templates/Decision.md for each design decision.\n",
 "Templates/Project.md":md("""# Project: [title]
    ID: [ ] | Owner: [ ] | Status: [ ]
    ## Question and scope
    ## Acceptance criteria and dependencies
    ## Evidence and uncertainty
    ## Next test and decision"""),
 "Templates/Source.md":md("""# Source: [title]
    Author / publisher: [ ] | Date: [ ] | URL or identifier: [ ] | Accessed: [ ]
    ## Observation or claim
    ## Evidence quality and limitations
    ## Relevance, rights and attribution
    ## Follow-up verification"""),
 "Templates/Experiment.md":md("""# Experiment: [ID]
    Date / version / environment: [ ]
    ## Hypothesis
    ## Controls and method
    ## Raw observations
    ## Analysis and uncertainty
    ## Reproduction and next step"""),
 "Templates/Decision.md":md("""# Decision: [ID]
    Date / status: [ ]
    ## Context
    ## Options and tradeoffs
    ## Selected option and evidence
    ## Revisit conditions""")})

# OP-095: individually drawn original SVG glyphs with a contact sheet.
glyphs={
 "asset-box":'<path d="M4 7l8-4 8 4v10l-8 4-8-4z M4 7l8 4 8-4 M12 11v10"/>',
 "evidence-pin":'<path d="M4 4h12v14H4z M8 8h4 M8 12h4 M17 12l4 7-4-1-2 3-1-7"/>',
 "build-steps":'<path d="M3 20h5v-5h5v-5h5V4h3 M3 4h6v6H3z"/>',
 "module-link":'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><path d="M10 6.5h5v4M17.5 14V10"/>',
 "cash-flow":'<path d="M3 8h16l-4-4 M19 8l-4 4 M21 16H5l4-4 M5 16l4 4"/>',
 "ledger":'<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 3v18M12 7h5M12 11h5M12 15h5"/>',
 "research-flask":'<path d="M8 3h8M10 3v7L4 19c-.5 1 .1 2 1.5 2h13c1.4 0 2-1 1.5-2l-6-9V3M7 15h10"/><circle cx="11" cy="18" r=".7"/>',
 "signal-check":'<path d="M3 18h3v-5h4v-5h4V4h4 M13 16l3 3 5-6"/>',
 "project-map":'<rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4H6v4m6-4h6v4"/>',
 "document-stack":'<path d="M7 3h12v15H7z M4 6v15h12M10 7h6M10 11h6M10 15h4"/>',
 "time-block":'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 8h18M9 3v5m6-5v5M7 12h4v5H7zM15 12h2m-2 5h2"/>',
 "creative-frame":'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M5 17l5-6 4 4 3-3 4 5"/><circle cx="16" cy="8" r="1.5"/>',
}
svgs={f"icons/{name}.svg":f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" role="img"><title>{name.replace("-"," ")}</title>{body}</svg>\n' for name,body in glyphs.items()}
contact='<!doctype html><html lang="en"><meta charset="utf-8"><title>Original icon collection</title><style>body{font:16px system-ui;background:#fafafa;color:#17324a;margin:32px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:16px}figure{background:white;border:1px solid #d8e1e8;border-radius:10px;padding:18px;margin:0;text-align:center}img{width:42px;height:42px}figcaption{margin-top:10px}</style><h1>Utility icon set</h1><main>'+''.join(f'<figure><img src="icons/{n}.svg" alt="{n.replace("-"," ")}"><figcaption>{n.replace("-"," ")}</figcaption></figure>' for n in glyphs)+'</main></html>'
add("OP-095","Original_Utility_SVG_Icon_Pack","Twelve original scalable utility SVG icons with a local contact sheet.",{"README.md":"# Original utility icons\nTwelve original 24 × 24 viewBox outline icons. SVG sources use currentColor, so embedding can inherit a text colour. Open preview.html for the local contact sheet.\n","preview.html":contact,**svgs})

# OP-097: distinct engineering notebook pack rather than a generic research vault.
add("OP-097","Digital_Engineering_Notebook","Requirements, experiment, design revision, instrument and failure-evidence worksheets.",{
 "README.md":"# Engineering notebook\nUse one stable ID per requirement, test, design revision or instrument. These blank records are administrative tools, not safety or conformity certification.\n",
 "requirements.csv":csvtext(["Requirement_ID","Requirement","Source","Acceptance_criterion","Verification_method","Evidence","Status"]),
 "test-results.csv":csvtext(["Test_ID","Requirement_ID","Candidate_revision","Environment","Expected","Observed","Result","Evidence_Path","Retest"]),
 "instrument-register.csv":csvtext(["Instrument_ID","Description","Measurement_range","Calibration_reference","Calibration_date","Next_review","Limitations"]),
 "design-revision.md":md("""# Design revision
    Revision and predecessor: [ ]
    ## Problem and constraints
    ## Drawings and parameters
    ## Assumptions, calculations and tolerances
    ## Manufacturing / integration plan
    ## Verification and remaining risks"""),
 "failure-record.md":md("""# Failure record
    Failure ID / test / revision: [ ]
    ## Expected and observed behavior
    ## Reproduction
    ## Suspected versus confirmed cause
    ## Corrective action and regression test
    ## Verification and disposition""")})

# OP-098: safe local checksum inventory utility; no external actions.
inventory=md('''
    """Read-only SHA-256 inventory of a directory, excluding symlinks."""
    import argparse,hashlib,json
    from pathlib import Path
    def inventory(root):
        root=Path(root).resolve()
        if not root.is_dir():raise ValueError("directory required")
        out=[]
        for p in sorted(root.rglob("*")):
            if p.is_symlink() or not p.is_file() or any(x.is_symlink() for x in p.parents if x!=root and root in x.parents):continue
            rel=p.relative_to(root)
            if any(x in {".git",".env","__pycache__"} for x in rel.parts) or p.name.startswith(".env."):continue
            h=hashlib.sha256()
            with p.open("rb") as f:
                for chunk in iter(lambda:f.read(65536),b""):h.update(chunk)
            out.append({"path":rel.as_posix(),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
        return out
    if __name__=="__main__":
        p=argparse.ArgumentParser();p.add_argument("directory");a=p.parse_args()
        print(json.dumps(inventory(a.directory),indent=2))
    ''')
add("OP-098","Local_Automation_Checksum_Toolkit","Runnable read-only artifact inventory and SHA-256 manifest utility.",{
 "README.md":"# Local checksum inventory\nRun python3 inventory.py PATH to print an ordered JSON inventory of regular local files. Symlinks and common secret/config directories are skipped. Review output paths before sharing; no upload, deletion, file mutation or networking.\n",
 "inventory.py":inventory,"test_inventory.py":md('''
    import tempfile,unittest
    from pathlib import Path
    from inventory import inventory
    class InventoryTests(unittest.TestCase):
        def test_hash_and_exclusions(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d);(p/"a.txt").write_text("abc");(p/".env").write_text("example");(p/"z").symlink_to(p/"a.txt")
                r=inventory(p)
                self.assertEqual([x["path"] for x in r],["a.txt"])
                self.assertEqual(r[0]["sha256"],"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        def test_empty(self):
            with tempfile.TemporaryDirectory() as d:self.assertEqual(inventory(d),[])
    if __name__=="__main__":unittest.main()
    ''')})

# Small, original, local-only calculators. Pure functions are separately testable;
# rendered HTML loads classic scripts (works from file:// without a server).
def calculator(title,description,inputs,outputs,kernel,test_cases,notes):
    fields="".join(f'<label for="{key}">{label}<input id="{key}" name="{key}" type="number" step="{step}" required></label>' for key,label,step in inputs)
    results="".join(f'<dt>{label}</dt><dd id="out-{key}">—</dd>' for key,label in outputs)
    ids=js([key for key,_,_ in inputs]).strip()
    output_ids=js([key for key,_ in outputs]).strip()
    html=md(f"""
      <!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
      <style>
      :root{{color-scheme:light;--ink:#17324a;--muted:#526679;--line:#cbd6e0;--accent:#1e5b6d}}
      *{{box-sizing:border-box}}body{{margin:0;background:#f1f5f7;color:var(--ink);font:16px/1.55 system-ui,sans-serif}}main{{max-width:1040px;margin:auto;padding:32px 20px}}h1{{font-size:clamp(1.65rem,3vw,2.3rem);margin:0 0 8px}}p{{margin:0 0 20px;color:var(--muted)}}.layout{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}section{{border:1px solid var(--line);background:white;border-radius:12px;padding:22px}}h2{{font-size:1.15rem;margin:0 0 16px}}label{{display:block;font-weight:600;margin:0 0 15px}}input{{display:block;width:100%;border:1px solid #8196a7;background:#fff;border-radius:5px;padding:10px;font:inherit;margin-top:5px;color:var(--ink)}}button{{border:0;border-radius:5px;background:var(--accent);color:white;font:inherit;padding:11px 20px;cursor:pointer}}dl{{margin:0}}dt{{color:var(--muted);font-weight:500}}dd{{margin:0 0 14px;font-weight:700;font-size:1.25rem}}#error{{color:#9c2525;margin:12px 0 0}}.note{{font-size:.9rem;margin-top:20px}}@media(max-width:680px){{.layout{{grid-template-columns:1fr}}}}
      </style></head><body><main><h1>{title}</h1><p>{description}</p><div class="layout"><section><h2>Scenario inputs</h2><form id="scenario">{fields}<button type="submit">Calculate</button><p id="error" role="alert"></p></form></section>
      <section aria-live="polite"><h2>Calculated scenario</h2><dl>{results}</dl></section></div><p class="note">{notes}</p></main><script src="calc.js"></script><script>
      const ids={ids};const outputs={output_ids};const form=document.getElementById("scenario");
      function reset(){{for(const k of outputs)document.getElementById("out-"+k).textContent="—";}}
      form.addEventListener("input",()=>{{reset();document.getElementById("error").textContent="";}});
      form.addEventListener("submit",e=>{{e.preventDefault();reset();try{{const data={{}};for(const k of ids){{const v=document.getElementById(k).value;if(v.trim()==="")throw Error("Complete every input.");data[k]=Number(v);}}const r=calculate(data);for(const k of outputs)document.getElementById("out-"+k).textContent=typeof r[k]==="number"?r[k].toLocaleString("en-GB",{{maximumFractionDigits:2,minimumFractionDigits:k==="payments"||k==="units"||k==="breakeven"?0:2}}):r[k];document.getElementById("error").textContent="";}}catch(err){{document.getElementById("error").textContent=err.message;}}}});
      </script></body></html>
      """)
    test=md(f"""
    const assert=require("node:assert/strict");
    const vm=require("node:vm"),fs=require("node:fs");
    const context=vm.createContext({{}});
    vm.runInContext(fs.readFileSync("calc.js","utf8"),context);
    const cases={js(test_cases)};
    let checks=0;
    for(const item of cases) {{
      context.input=item.input;
      if(item.error){{assert.throws(()=>vm.runInContext("calculate(input)",context));checks++;continue;}}
      const r=vm.runInContext("calculate(input)",context);
      for(const [k,v] of Object.entries(item.expected)){{if(typeof v==="number")assert.ok(Math.abs(r[k]-v)<1e-8,k);else assert.equal(r[k],v);checks++;}}
    }}
    console.log(checks+" calculation checks passed");
    """)
    return {"index.html":html,"calc.js":kernel,"test.cjs":test,"README.md":f"# {title}\nOpen index.html locally in a browser. All inputs are editable and blank on load. No external APIs, prices or personal advice. Run node test.cjs for deterministic example calculations.\n\n{notes}\n"}

bond_kernel=md("""
    function calculate(d){
      const {face,coupon,frequency,years,price}=d;
      if(![face,coupon,frequency,years,price].every(Number.isFinite)||face<=0||price<=0||coupon<0||coupon>100||![1,2,4,12].includes(frequency)||!Number.isInteger(years)||years<1||years>100)throw Error("Enter positive face/price, 0–100% coupon, frequency 1, 2, 4 or 12, and 1–100 whole years.");
      const payments=frequency*years,payment=face*coupon/100/frequency,coupons=payment*payments;
      return {payments,payment,coupons,principal:face,total:face+coupons,net:face+coupons-price};
    }
    """)
add("OP-743","Bond_and_Gilt_Cashflow_Calculator","Offline fixed-coupon cash-flow scenario calculator; no live pricing or recommendations.",calculator(
 "Bond cash-flow scenario","Model simple fixed coupons and face-value redemption using your own hypothetical terms.",
 [("face","Face value (£)","0.01"),("coupon","Annual coupon rate (%)","0.01"),("frequency","Payments per year (1, 2, 4 or 12)","1"),("years","Whole years to maturity","1"),("price","Purchase price (£)","0.01")],
 [("payments","Number of coupon payments"),("payment","Coupon per payment (£)"),("coupons","Total coupons (£)"),("principal","Redemption principal (£)"),("total","Total nominal receipts (£)"),("net","Receipts less purchase price (£)")],bond_kernel,
 [{"input":{"face":1000,"coupon":4,"frequency":2,"years":3,"price":980},"expected":{"payments":6,"payment":20,"coupons":120,"principal":1000,"total":1120,"net":140}},{"input":{"face":1000,"coupon":0,"frequency":1,"years":2,"price":900},"expected":{"payment":0,"net":100}},{"input":{"face":1000,"coupon":4,"frequency":5,"years":2,"price":900},"error":True},{"input":{"face":0,"coupon":4,"frequency":1,"years":2,"price":900},"error":True}],
 "Simplified nominal cash flow: assumes all promised payments and full redemption, equal payment intervals, no accrued interest, fees, default, inflation, tax or reinvestment. Not a yield-to-maturity calculator or investment recommendation."))

# OP-744: positions and cash records only, Decimal arithmetic.
ledger=md('''
    import csv,json,argparse
    from decimal import Decimal,InvalidOperation
    from datetime import date
    from pathlib import Path
    def summarise(rows):
        ids=set();positions={};last=None
        for row in rows:
            ref=row["Trade_ID"].strip();symbol=row["Symbol"].strip().upper();currency=row["Currency"].strip().upper()
            day=date.fromisoformat(row["Date"]);side=row["Side"].strip().upper()
            if last and day<last:raise ValueError("Sort rows by date, preserving order within each date")
            last=day
            if not ref or ref in ids or not symbol or len(currency)!=3 or not currency.isalpha() or side not in {"BUY","SELL"}:raise ValueError("Invalid or duplicate trade")
            ids.add(ref)
            try: qty,price,fee=[Decimal(row[k]) for k in ("Quantity","Unit_price","Fee")]
            except InvalidOperation as e:raise ValueError("Invalid amount") from e
            if not all(x.is_finite() for x in (qty,price,fee)) or qty<=0 or price<0 or fee<0:raise ValueError("Invalid amount")
            key=(symbol,currency);p=positions.setdefault(key,{"units":Decimal(0),"net_cash":Decimal(0)})
            if side=="BUY":p["units"]+=qty;p["net_cash"]-=qty*price+fee
            else:
                if qty>p["units"]:raise ValueError("Sale exceeds recorded holdings")
                p["units"]-=qty;p["net_cash"]+=qty*price-fee
        return [{"symbol":k[0],"currency":k[1],"units":str(v["units"]),"net_cash":str(v["net_cash"])} for k,v in sorted(positions.items())]
    if __name__=="__main__":
        p=argparse.ArgumentParser();p.add_argument("csv");a=p.parse_args()
        with Path(a.csv).open(newline="",encoding="utf-8-sig") as f:print(json.dumps(summarise(csv.DictReader(f)),indent=2))
    ''')
add("OP-744","Shares_and_Equities_Transaction_Ledger","CSV transaction ledger and tested read-only holdings/cash reconciliation CLI.",{
 "README.md":"# Shares and equities ledger\nComplete trades.csv in date order. Run python3 ledger.py trades.csv. Units and net transaction cash are summarised separately by symbol and currency. Negative cash indicates net outflow. No FX conversion, market price, realised gains, cost-basis accounting, stock splits or recommendation; retain separate evidence. Short selling and overselling are rejected.\n",
 "trades.csv":csvtext(["Trade_ID","Date","Symbol","Side","Quantity","Unit_price","Fee","Currency"]),
 "corporate-actions.csv":csvtext(["Event_ID","Date","Symbol","Currency","Event_type","Source","Units_before","Units_after","Notes"]),
 "ledger.py":ledger,"test_ledger.py":md('''
    import unittest
    from ledger import summarise
    def row(id,side,qty,price,fee="0",symbol="EXAMPLE",currency="GBP",day="2026-01-01"):
        return dict(Trade_ID=id,Date=day,Symbol=symbol,Side=side,Quantity=str(qty),Unit_price=str(price),Fee=str(fee),Currency=currency)
    class LedgerTests(unittest.TestCase):
        def test_buy_sell(self):self.assertEqual(summarise([row("1","BUY",10,5,1),row("2","SELL",4,7,1)])[0],{"symbol":"EXAMPLE","currency":"GBP","units":"6","net_cash":"-24"})
        def test_duplicate(self):
            with self.assertRaises(ValueError):summarise([row("1","BUY",1,5),row("1","BUY",1,5)])
        def test_oversell(self):
            with self.assertRaises(ValueError):summarise([row("1","SELL",1,5)])
        def test_currency(self):self.assertEqual(len(summarise([row("1","BUY",1,5),row("2","BUY",1,5,currency="USD")])),2)
        def test_nan(self):
            with self.assertRaises(ValueError):summarise([row("1","BUY","NaN",5)])
        def test_order(self):
            with self.assertRaises(ValueError):summarise([row("1","BUY",1,5,day="2026-02-01"),row("2","BUY",1,5)])
    if __name__=="__main__":unittest.main()
    ''')})

property_kernel=md("""
    function calculate(d){
      const {purchase,deposit,setup,rent,occupancy,expenses,mortgage}=d;
      if(!Object.values(d).every(Number.isFinite)||purchase<=0||deposit<0||deposit>purchase||setup<0||rent<0||occupancy<0||occupancy>100||expenses<0||mortgage<0||deposit===purchase&&mortgage!==0)throw Error("Check nonnegative amounts, deposit at most purchase price, occupancy 0–100%, and zero mortgage payment for a fully cash purchase.");
      const capital=deposit+setup,loan=purchase-deposit,receipts=rent*12*occupancy/100,payments=mortgage*12,net=receipts-expenses-payments;
      return {capital,loan,receipts,payments,net};
    }
    """)
add("OP-753","Property_Rental_Cashflow_Scenario","Offline property purchase and rental cash-flow scenario tool with no default market assumptions.",calculator(
 "Property acquisition and rental cash-flow scenario","Enter your own hypothetical purchase and annual operating assumptions.",
 [("purchase","Property purchase price (£)","0.01"),("deposit","Cash deposit / equity (£)","0.01"),("setup","Other initial cash costs (£)","0.01"),("rent","Monthly rent at full occupancy (£)","0.01"),("occupancy","Occupancy (%)","0.01"),("expenses","Annual operating expenses (£)","0.01"),("mortgage","Monthly mortgage cash payment (£)","0.01")],
 [("capital","Initial cash requirement (£)"),("loan","Financed purchase amount (£)"),("receipts","Annual rent receipts (£)"),("payments","Annual mortgage payments (£)"),("net","Annual cash before tax (£)")],property_kernel,
 [{"input":{"purchase":200000,"deposit":50000,"setup":5000,"rent":1000,"occupancy":90,"expenses":1800,"mortgage":600},"expected":{"capital":55000,"loan":150000,"receipts":10800,"payments":7200,"net":1800}},{"input":{"purchase":100000,"deposit":100000,"setup":1000,"rent":0,"occupancy":0,"expenses":100,"mortgage":0},"expected":{"net":-100,"loan":0}},{"input":{"purchase":100,"deposit":110,"setup":0,"rent":1,"occupancy":100,"expenses":0,"mortgage":0},"error":True},{"input":{"purchase":100,"deposit":100,"setup":0,"rent":1,"occupancy":100,"expenses":0,"mortgage":1},"error":True}],
 "Illustration only: does not determine affordability, market rent, valuation, statutory charges, taxes or legal obligations. Mortgage amount and payment are separate user inputs, not an amortisation model. Net cash is not profit, equity growth or an expected return."))

startup_kernel=md("""
    function calculate(d){
      const {price,variable,fixed,units}=d;
      if(![price,variable,fixed,units].every(Number.isFinite)||price<0||variable<0||fixed<0||units<0||!Number.isInteger(units))throw Error("Use nonnegative amounts and whole planned units.");
      const contribution=price-variable,revenue=price*units,totalVariable=variable*units,net=revenue-totalVariable-fixed;
      const breakeven=contribution>0?Math.ceil(fixed/contribution):(fixed===0&&contribution===0?"0 (no positive margin)":"Not attainable");
      return {contribution,revenue,totalVariable,net,breakeven};
    }
    """)
add("OP-758","Startup_Unit_Economics_and_Breakeven","Offline startup contribution and break-even scenario calculator.",calculator(
 "Startup unit economics","Explore the cost and sales assumptions for a single hypothetical product.",
 [("price","Selling price per unit (£)","0.01"),("variable","Variable cost per unit (£)","0.01"),("fixed","Fixed costs for the period (£)","0.01"),("units","Planned sales units","1")],
 [("contribution","Contribution per unit (£)"),("revenue","Scenario gross revenue (£)"),("totalVariable","Scenario variable costs (£)"),("net","Scenario result before tax (£)"),("breakeven","Break-even sales units")],startup_kernel,
 [{"input":{"price":20,"variable":8,"fixed":100,"units":10},"expected":{"contribution":12,"revenue":200,"totalVariable":80,"net":20,"breakeven":9}},{"input":{"price":5,"variable":5,"fixed":100,"units":10},"expected":{"net":-100,"breakeven":"Not attainable"}},{"input":{"price":5,"variable":2,"fixed":0,"units":0},"expected":{"breakeven":0,"net":0}},{"input":{"price":3,"variable":4,"fixed":0,"units":5},"expected":{"net":-5,"breakeven":"Not attainable"}},{"input":{"price":5,"variable":2,"fixed":0,"units":1.5},"error":True}],
 "Scenario arithmetic only, not a sales forecast or guarantee. Include all applicable fees and fulfilment costs in the user's cost inputs. Single-product, single-period assumptions; tax, financing and working capital are excluded."))

# OP-768: creator manager with editable templates, original asset and publication checks.
add("OP-768","Creator_Editorial_and_Production_Kit","Content calendar, original brief, publication checklist, and analytics CSVs.",{
 "README.md":"# Creator editorial and production kit\nUse the stable Content_ID across all CSV files. Plan original content; verify permissions, audience disclosures and factual accuracy before publishing. Record owned analytics only. No scraping, account access or automated publishing.\n",
 "editorial-calendar.csv":csvtext(["Content_ID","Working_title","Channel","Audience","Content_goal","Owner","Draft_due","Review_due","Planned_publish","Actual_publish","Status","Source_and_rights","Final_URL"]),
 "asset-register.csv":csvtext(["Asset_ID","Content_ID","Description","Owner_or_source","Licence_or_permission","Restrictions","Evidence","Review_status"]),
 "performance.csv":csvtext(["Content_ID","Channel","Period_start","Period_end","Impressions","Views","Clicks","Conversions","Attributed_revenue_GBP","Source","Notes"]),
 "brief.md":md("""# Original content brief
    Content ID / audience / goal: [ ]
    ## Original angle and reader value
    ## Facts to verify and sources
    ## Outline and channel format
    ## Owned or authorised assets
    ## Call to action and disclosures
    ## Review and success measure
    """),
 "publish-checklist.md":md("""# Publication checklist
    - [ ] Original or authorised source material identified.
    - [ ] Rights, attribution and required disclosures checked.
    - [ ] Facts and claims verified; unnecessary personal data removed.
    - [ ] Title, metadata, accessibility and platform-specific constraints reviewed.
    - [ ] Final version approved and publication recorded.
    - [ ] Actual performance captured from authorised analytics.
    """)})

# OP-785: genuine local browser extension, original visual design, no host permissions.
manifest={"manifest_version":3,"name":"Local Focus Checklist","version":"0.1.0","description":"A small local-only checklist for a focused browser session.","permissions":["storage"],"action":{"default_popup":"popup.html"}}
popup=md("""
    <!doctype html><html lang="en"><head><meta charset="utf-8"><title>Local Focus Checklist</title><link rel="stylesheet" href="popup.css"></head>
    <body><main><h1>Focus checklist</h1><p>Keep a short local task list.</p><form id="task-form"><label for="title">New task</label><div class="entry"><input id="title" name="title" maxlength="120" required><button type="submit">Add</button></div></form><div id="status" role="status"></div><ul id="tasks" aria-label="Tasks"></ul></main><script src="model.js"></script><script src="popup.js"></script></body></html>
    """)
model_js=md("""
    function addTask(items,title,id){
      title=String(title).trim();if(!title||title.length>120||items.length>=100||items.some(t=>t.id===id))throw Error("Invalid task or list full");
      return [...items,{id,title,done:false}];
    }
    function toggleTask(items,id){return items.map(t=>t.id===id?{...t,done:!t.done}:t);}
    function removeTask(items,id){return items.filter(t=>t.id!==id);}
    """)
popup_js=md("""
    const list=document.getElementById("tasks"),status=document.getElementById("status"),form=document.getElementById("task-form");
    let items=[],busy=true,initialised=false;
    function render(){
      list.replaceChildren();for(const task of items){const li=document.createElement("li"),check=document.createElement("input"),label=document.createElement("span"),remove=document.createElement("button");check.type="checkbox";check.checked=task.done;check.setAttribute("aria-label","Complete "+task.title);label.textContent=task.title;if(task.done)label.className="done";remove.textContent="Remove";remove.type="button";
      check.addEventListener("change",()=>change(()=>toggleTask(items,task.id)));
      remove.addEventListener("click",()=>change(()=>removeTask(items,task.id)));
      li.append(check,label,remove);list.append(li);}
    }
    async function change(fn){if(busy||!initialised)return;busy=true;try{const proposed=fn();await chrome.storage.local.set({items:proposed});items=proposed;render();status.textContent="Saved locally";}catch(e){status.textContent=e.message;render();}finally{busy=false;}}
    form.addEventListener("submit",e=>{e.preventDefault();const v=document.getElementById("title");change(()=>addTask(items,v.value,crypto.randomUUID()));v.value="";});
    (async()=>{try{const data=await chrome.storage.local.get("items");items=Array.isArray(data.items)?data.items.filter(t=>t&&typeof t.id==="string"&&typeof t.title==="string"&&typeof t.done==="boolean").slice(0,100):[];initialised=true;render();}catch(e){status.textContent="Local storage unavailable";}finally{busy=false;}})();
    """)
add("OP-785","Browser_Extension_Local_Focus_Starter","Original Manifest V3 local checklist extension, source, tests and permissions review.",{
 "README.md":"# Local Focus Checklist\nExtract the folder. In a compatible Chromium development environment, use its extension-development load-unpacked flow and select this folder. Only local storage permission is requested; no hosts, page reads, browsing history, background worker or network access. Node model tests do not establish native browser installation or store qualification. Never publish without platform and rights review.\n",
 "manifest.json":js(manifest),"popup.html":popup,"model.js":model_js,"popup.js":popup_js,
 "popup.css":"*{box-sizing:border-box}body{width:340px;margin:0;padding:18px;background:#f2f5f7;color:#20384c;font:14px/1.4 system-ui,sans-serif}h1{font-size:20px;margin:0}p{color:#506374;margin:4px 0 16px}label{font-weight:600}.entry{display:flex;gap:8px;margin-top:5px}input:not([type=checkbox]){flex:1;min-width:0;border:1px solid #8094a3;border-radius:5px;padding:7px}button{border:0;border-radius:5px;padding:7px 10px;background:#1e5b6d;color:white}ul{padding:0;list-style:none}li{display:flex;align-items:center;gap:8px;background:white;padding:8px;border:1px solid #d9e1e8;border-radius:6px;margin-bottom:7px}li span{flex:1;overflow-wrap:anywhere}.done{text-decoration:line-through;color:#526679}li button{background:#edf2f5;color:#263b4a}#status{font-size:12px;margin-top:8px;color:#526679}",
 "test.cjs":md("""
    const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
    const c=vm.createContext({});vm.runInContext(fs.readFileSync("model.js","utf8"),c);
    assert.equal(vm.runInContext('addTask([]," Task ","id")[0].title',c),"Task");
    assert.equal(vm.runInContext('toggleTask(addTask([],"x","id"),"id")[0].done',c),true);
    assert.equal(vm.runInContext('removeTask(addTask([],"x","id"),"id").length',c),0);
    assert.throws(()=>vm.runInContext('addTask([]," ","id")',c));
    assert.throws(()=>vm.runInContext('addTask(addTask([],"x","id"),"y","id")',c));
    console.log("5 task model checks passed");
    """)}
)

add("OP-773","Affiliate_Link_and_Disclosure_Kit","Affiliate offer register, link review, commission reconciliation and disclosure checklists.",{
 "README.md":"# Affiliate operations kit\nUse stable Offer_ID and Link_ID across the records. Track authorised programme links, offer expiry, disclosure review, and actual receipts. No automatic publishing or affiliate account access. Check applicable rules and programme terms before publishing.\n",
 "offers.csv":csvtext(["Offer_ID","Programme","Merchant","Approved_offer_URL","Source_date","Offer_expiry","Commission_basis","Programme_terms_ref","Approval_status"]),
 "links.csv":csvtext(["Link_ID","Offer_ID","Content_ID","Destination_URL","Disclosure_location","Disclosure_review_date","Link_checked_date","Review_status"]),
 "commissions.csv":csvtext(["Statement_ID","Offer_ID","Period_start","Period_end","Currency","Reported_commission","Adjustments","Net_reported","Actual_received","Receipt_date","Evidence"]),
 "review-checklist.md":md("""# Affiliate content review
    - [ ] Offer, URL and expiry checked against authorised source.
    - [ ] Commercial relationship and disclosure reviewed for applicable rules.
    - [ ] Claims, pricing and restrictions verified.
    - [ ] Actual receipts reconciled against programme statement.
    - [ ] Old or invalid links corrected; no unauthorised tracking or unsolicited distribution.
    """)})

subscription_kernel=md("""
    function calculate(d){
      const {begin,newSignups,churn,price,variable,fixed}=d;
      if(!Object.values(d).every(Number.isFinite)||!Number.isInteger(begin)||!Number.isInteger(newSignups)||begin<0||newSignups<0||churn<0||churn>100||price<0||variable<0||fixed<0)throw Error("Use nonnegative whole subscriber counts, churn 0–100%, and nonnegative prices/costs.");
      const lost=Math.round(begin*churn/100),closing=begin-lost+newSignups,mrr=closing*price,cost=closing*variable+fixed;
      return {lost,closing,mrr,cost,result:mrr-cost};
    }
    """)
add("OP-780","Subscription_and_MicroSaaS_Economics","Offline subscriber-count and recurring revenue scenario calculator.",calculator(
 "Subscription unit economics","Explore an illustrative single-month subscription scenario using your own estimates.",
 [("begin","Opening paying subscribers","1"),("newSignups","New paying subscribers","1"),("churn","Opening cohort churn (%)","0.01"),("price","Monthly price per subscriber (£)","0.01"),("variable","Monthly variable cost per closing subscriber (£)","0.01"),("fixed","Monthly fixed costs (£)","0.01")],
 [("lost","Illustrative churned subscribers"),("closing","Closing subscribers"),("mrr","Closing recurring revenue run rate (£/month)"),("cost","Closing-cohort scenario costs (£/month)"),("result","Run-rate revenue less scenario costs (£/month)")],subscription_kernel,
 [{"input":{"begin":100,"newSignups":20,"churn":5,"price":10,"variable":2,"fixed":300},"expected":{"lost":5,"closing":115,"mrr":1150,"cost":530,"result":620}},{"input":{"begin":100,"newSignups":0,"churn":100,"price":10,"variable":2,"fixed":300},"expected":{"closing":0,"mrr":0,"result":-300}},{"input":{"begin":0,"newSignups":3,"churn":0,"price":5,"variable":1,"fixed":0},"expected":{"closing":3,"mrr":15,"result":12}},{"input":{"begin":5,"newSignups":1,"churn":101,"price":2,"variable":1,"fixed":0},"error":True}],
 "Illustration only. Churned subscribers round to whole counts and apply only to the opening cohort. Closing MRR is a point-in-time run rate, not recognised revenue or cash collected; actual billing, discounts, refunds, taxes and timing may differ."))

add("OP-786","Plugin_Release_and_Compatibility_Kit","Versioned plugin release manifest, compatibility matrix, review checks and release notes.",{
 "README.md":"# Plugin release management\nUse one product ID and exact candidate version for every release. Complete the compatibility matrix in real supported host versions and environments; a declared support target is not a successful test. Confirm rights, permissions, security, upgrade/rollback and actual distribution requirements.\n",
 "release-manifest.json":js({"product_id":"","version":"","candidate_commit":"","artifact_sha256":"","host_targets":[],"dependencies":[],"permissions":[],"test_evidence":[],"rights_review":"","delivery_review":"","release_authorization":"","qualification_status":"unverified"}),
 "compatibility.csv":csvtext(["Product_ID","Candidate_version","Host","Host_version","OS_or_runtime","Feature","Expected","Observed","Result","Evidence"]),
 "dependency-and-rights.csv":csvtext(["Component","Version","Source","Licence","Permission_scope","Review_date","Review_status","Evidence"]),
 "release-checklist.md":md("""# Plugin release checklist
    - [ ] Candidate, hash and source revision fixed.
    - [ ] Host/runtime installation and core workflows tested.
    - [ ] Permission set minimised and authorised.
    - [ ] Dependencies, licences and distribution rights checked.
    - [ ] Upgrade, rollback and compatibility failures exercised.
    - [ ] Documentation, support and delivery reviewed.
    - [ ] Actual release approval and receipt retained.
    """),"release-notes.md":md("""# Release [version]
    ## New features
    ## Changes and compatibility
    ## Fixed issues
    ## Known limitations
    ## Installation, update and rollback
    ## Evidence and release status
    """)})

def build():
    output={}
    for oid,(name,description,files) in PACKAGES.items():
        directory=ROOT/"products"/oid;directory.mkdir(parents=True,exist_ok=True)
        target=directory/f"{oid}_{name}.zip"
        target.write_bytes(archive(files))
        output[oid]={"path":str(target.relative_to(ROOT)),"description":description,"members":list(sorted(files)),"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"bytes":target.stat().st_size}
    return output

if __name__=="__main__":
    print(json.dumps(build(),indent=2))
