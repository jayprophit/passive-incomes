import csv, hashlib, json, re, shutil, zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = '2026-12-30'

# ---------- load manifests / artifacts ----------
manifest_files = {}
for p in sorted((ROOT / 'products/evidence').glob('batch-*-manifest.json')):
    try:
        doc = json.loads(p.read_text())
    except Exception:
        continue
    for rel, meta in doc.get('files', {}).items():
        manifest_files[rel] = {'manifest': str(p.relative_to(ROOT)), 'meta': meta}

def artifact_rel(url):
    prefix = 'https://github.com/jayprophit/passive-incomes/blob/main/'
    if url.startswith(prefix):
        return url[len(prefix):]
    return ''

rows = list(csv.DictReader((ROOT / 'data/passive-incomes-catalog.csv').open(encoding='utf-8-sig')))
assert len(rows) == 882, len(rows)

# ---------- family inference ----------
def infer_family(r):
    div = r.get('Division / field', '')
    subj = r.get('Market segment', '')
    name = r.get('Entry / product / service', '')
    art = artifact_rel(r.get('Artifact or app URL', ''))
    ext = Path(art).suffix.lower() if art else ''
    blob = f'{div} {subj} {name}'.lower()
    if 'ai and automation' in subj.lower() or 'artificial intelligence' in div.lower():
        return 'Artificial intelligence'
    if 'cybersecurity' in blob or 'security' in blob:
        return 'Full-stack software'
    if 'education' in div.lower() or 'education' in subj.lower() or 'course' in blob or 'worksheet' in blob:
        return 'Education'
    if 'creative audio' in subj.lower() or 'audio' in blob or 'sound' in blob or 'music' in blob:
        return 'Audio'
    if 'video' in blob or 'motion' in blob or ext in ('.mp4', '.webm'):
        return 'Video'
    if 'photograph' in blob or 'stock image' in blob or 'icon' in blob:
        return 'Photography / graphics'
    if 'gaming' in div.lower() or 'original games' in subj.lower() or 'game' in blob and 'asset' in blob:
        return 'Gaming'
    if 'engineering' in div.lower() or 'construction' in subj.lower() or 'physical' in subj.lower() or 'manufactur' in blob or 'cad' in blob:
        return 'Engineering / manufacturing'
    if 'sustainab' in div.lower() or 'sustainability' in subj.lower():
        return 'Sustainability'
    if 'intellectual property' in div.lower() or 'licens' in blob or 'rights' in blob:
        return 'Intellectual property'
    if 'financial' in subj.lower() or 'finance' in blob or 'invoice' in blob or 'account' in blob:
        return 'Finance'
    if 'research and development' in div.lower() or 'research' in subj.lower():
        return 'Research'
    if 'commerce' in div.lower() or 'marketplace' in subj.lower():
        return 'Business / commerce'
    if 'developer' in subj.lower() or 'software' in div.lower() or 'plugin' in blob or 'api' in blob:
        return 'Developer products / software'
    if 'professional administration' in subj.lower() or 'small business' in subj.lower():
        return 'Business / operations'
    if ext in ('.xlsx', '.csv') or 'template' in blob or 'tracker' in blob or 'checklist' in blob:
        return 'Templates / spreadsheets'
    if ext == '.zip' or 'app' in blob:
        return 'Full-stack software'
    return 'Unclassified / review'

# ---------- duplicates ----------
def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()

by_name = defaultdict(list)
for r in rows:
    by_name[norm(r.get('Entry / product / service', ''))].append(r['Opportunity ID or reference'])
dup_ids = {}
for k, ids in by_name.items():
    if len(ids) > 1:
        for i in ids:
            dup_ids[i] = ','.join(ids)

lifecycle = []
for r in rows:
    oid = r['Opportunity ID or reference']
    status = r.get('Build status', 'idea')
    stage_map = {'idea': (1, 'Opportunity discovered'), 'spec': (3, 'Requirements registered'), 'building': (4, 'Product designed / building'), 'prototype': (5, 'Product built (prototype)'), 'beta': (7, 'Functionality tested (beta)'), 'built': (8, 'Quality refined (claimed)'), 'released': (12, 'Listed or distributed (claimed)'), 'blocked': (1, 'Blocked'), 'archived': (1, 'Archived')}
    stage, stage_label = stage_map.get(status, (1, 'Unknown'))
    art_rel = artifact_rel(r.get('Artifact or app URL', ''))
    art_exists = bool(art_rel and (ROOT / art_rel).is_file())
    man = manifest_files.get(art_rel)
    sha = man['meta'].get('sha256', '') if man else ''
    if sha and art_exists:
        sha = hashlib.sha256((ROOT / art_rel).read_bytes()).hexdigest()
    man_path = man['manifest'] if man else ''
    batch = man_path.split('batch-')[-1].split('-manifest')[0] if man_path else ''
    tests = []
    if batch:
        tests = [str(p.relative_to(ROOT)) for p in sorted((ROOT / 'products/evidence').glob(f'batch-{batch}-*tests.json'))]
    browser = 'yes' if oid in ('OP-881', 'OP-882') else 'not evidenced'
    licence = 'Repo MIT; artifact-level rights/licence verification pending' if status in ('prototype', 'beta', 'built', 'released') else 'Not evidenced'
    if status == 'prototype' and art_exists:
        note = 'Prototype artifact present; independent qualification, commercial packaging, distribution and revenue not evidenced.'
    elif status == 'spec':
        note = 'Specification only; implementation and commercial evidence not evidenced.'
    else:
        note = 'Idea/opportunity record only; no built artifact evidenced.'
    if oid in dup_ids:
        note += ' Exact title duplicate group: ' + dup_ids[oid] + '.'
    lifecycle.append({
        'opportunity_id': oid, 'name': r.get('Entry / product / service', ''), 'division': r.get('Division / field', ''),
        'subject': r.get('Market segment', ''), 'product_family': infer_family(r), 'build_status': status,
        'lifecycle_stage': stage, 'lifecycle_stage_label': stage_label, 'local_artifact_path': art_rel if art_exists else '',
        'artifact_sha256': sha, 'evidence_manifest': man_path,
        'package_test_evidence': ';'.join(tests), 'browser_qualified': browser,
        'licence_status': licence, 'independently_qualified': 'no', 'commercial_packaging': 'not evidenced',
        'listed_or_distributed': 'no', 'actual_revenue_gbp': '0', 'revenue_evidence': 'none recorded',
        'duplicate_group': dup_ids.get(oid, ''), 'reconciliation_note': note,
    })

with (ROOT / 'registry/opportunity-lifecycle.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(lifecycle[0]))
    w.writeheader(); w.writerows(lifecycle)

# ---------- summary ----------
stage_counts = Counter((r['lifecycle_stage'], r['lifecycle_stage_label']) for r in lifecycle)
family_counts = Counter(r['product_family'] for r in lifecycle)
status_counts = Counter(r['build_status'] for r in lifecycle)
summary = {
    'date': DATE,
    'scope': 'Conservative reconciliation of all registered opportunities against catalog, registry, local artifacts, evidence manifests and known qualification evidence. Not an independent audit or revenue verification.',
    'registered_opportunities': len(lifecycle),
    'source_rows_preserved': 921,
    'local_artifact_present': sum(1 for r in lifecycle if r['local_artifact_path']),
    'artifact_manifest_matched': sum(1 for r in lifecycle if r['evidence_manifest']),
    'build_status_counts': dict(status_counts),
    'lifecycle_stage_counts': {f'{k[0]}: {k[1]}': v for k, v in sorted(stage_counts.items())},
    'product_family_counts': dict(sorted(family_counts.items())),
    'browser_qualified_products': sum(1 for r in lifecycle if r['browser_qualified'] == 'yes'),
    'independently_qualified_products': 0,
    'commercially_packaged_products_evidenced': 0,
    'listed_or_distributed_products_evidenced': 0,
    'actual_revenue_gbp': 0,
    'exact_duplicate_title_groups': sum(1 for ids in by_name.values() if len(ids) > 1),
    'exact_duplicate_opportunities': sum(len(ids) for ids in by_name.values() if len(ids) > 1),
    'limitations': ['No actual sales/revenue evidence exists in the repository.', 'Prototype links are not verified product completion percentages.', 'Independent qualification, accessibility/security certification and production readiness are not evidenced.', 'Market sizing and price fields remain hypotheses/missing assumptions.'],
}
(ROOT / 'registry/portfolio-reconciliation-summary.json').write_text(json.dumps(summary, indent=2) + '\n')

# ---------- quality gates ----------
gates = [
    ('G01', 'Deslop', 'No filler, duplicated boilerplate or unsupported marketing language in deliverable / README; bounded scan and human review recorded.', 'Review record + scan output'),
    ('G02', 'Humanisation', 'Purpose, audience, limitations and instructions are clear and written for actual users; no unedited generation traces.', 'Human review record'),
    ('G03', 'De-duplication', 'Exact/near-duplicate check within product family and against catalogue performed; differences documented.', 'Duplicate check output'),
    ('G04', 'De-fluffing / de-bloating', 'No empty sections, placeholder paragraphs, excessive files or unused assets; size/contents reviewed.', 'Manifest summary + review'),
    ('G05', 'Fact-checking', 'External facts, figures, standards and claims cited with source/date or labelled unverified/hypothesis.', 'Claims register + citations'),
    ('G06', 'Functional testing', 'Documented deterministic tests pass for the deliverable purpose; failures and limits recorded.', 'Test output + log'),
    ('G07', 'Design refinement', 'Layout/content review against intended use and constraints; issues resolved or tracked.', 'Design review record'),
    ('G08', 'Accessibility', 'Keyboard, contrast, labels, semantics and viewport checks appropriate to format; remediation recorded.', 'Accessibility checklist/evidence'),
    ('G09', 'Licence verification', 'Artifact assets, code and third-party inputs have recorded rights/licence status.', 'Licence/rights register'),
    ('G10', 'Security review', 'Threat model/checklist, secrets scan, dependency/input validation and applicable controls reviewed.', 'Security review record'),
    ('G11', 'Performance optimisation', 'Measured or bounded size, response time, memory, load or compute limits stated; no unsupported speed claims.', 'Performance evidence'),
    ('G12', 'Cross-platform testing', 'Target OS/browser/device matrix tested or compatibility limitations stated.', 'Qualification matrix/evidence'),
    ('G13', 'Documentation', 'First-use guide, requirements, limits, backup/recovery (if software) and support/contact route documented.', 'Doc links'),
    ('G14', 'Commercial packaging', 'Price hypotheses, licence terms, delivery, refunds, support, tax/invoice and checkout route prepared and reviewed.', 'Commercial pack review'),
    ('G15', 'Independent verification', 'A qualified person/system not responsible for the build reviews acceptance and records result.', 'Independent acceptance record'),
    ('G16', 'Evidence manifest', 'Artifact hashes, file sizes, versions, commit SHA and test links recorded.', 'Manifest + commit reference'),
]
with (ROOT / 'registry/quality-gates.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['gate_id', 'gate', 'measurable_acceptance_criterion', 'required_evidence', 'default_status'])
    for g in gates: w.writerow(list(g) + ['not evidenced'])
print('lifecycle rows', len(lifecycle))
print(json.dumps(summary, indent=2))
