#!/usr/bin/env python3
"""Build an unsigned product manifest (draft schema 0.1) for a local product artifact.

Usage: python3 scripts/build_product_manifest.py OP-881 [OP-882 ...]
No keys, signing, broadcasting or blockchain transaction is performed.
"""
import hashlib, json, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOUNDARIES = [
    "Unsigned manifest only; no key, signature, broadcast or blockchain transaction.",
    "Not commercial packaging, independent qualification or compliance certification.",
    "No private customer data, credentials or sensitive financial records.",
]


def main(ids):
    evidence = {}
    for p in (ROOT / 'products/evidence').glob('batch-*-manifest.json'):
        try:
            doc = json.loads(p.read_text())
        except Exception:
            continue
        for rel, meta in doc.get('files', {}).items():
            evidence[rel] = (str(p.relative_to(ROOT)), meta)
    outdir = ROOT / 'factory/decentralised'
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for oid in ids:
        prod = ROOT / 'products' / oid
        zips = [p for p in sorted(prod.glob('*.zip')) if p.is_file()]
        if not zips:
            print(f'{oid}: no ZIP artifact; skipped')
            continue
        art = zips[0]
        rel = str(art.relative_to(ROOT))
        ev_path, meta = evidence.get(rel, ('', {}))
        sha = hashlib.sha256(art.read_bytes()).hexdigest()
        components = []
        with zipfile.ZipFile(art) as z:
            if z.testzip() is not None:
                raise SystemExit(f'{rel}: corrupt ZIP')
            for n in sorted(z.namelist()):
                raw = z.read(n)
                components.append({'name': n, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)})
        manifest = {
            'schema_version': '0.1',
            'product_id': oid,
            'title': oid + ' prototype artifact',
            'version': '0.1.0-prototype',
            'license': 'Repository MIT; embedded artifact licence requires verification',
            'artifact': {'path': rel, 'sha256': sha, 'bytes': art.stat().st_size},
            'components': components,
            'evidence': {'artifact_manifest': ev_path, 'package_tests': 'see products/evidence and product README', 'browser_qualification': 'platform-browser-evidence.json (OP-881/OP-882 narrow UI flow only)' if oid in ('OP-881', 'OP-882') else 'not evidenced', 'independent_qualification': 'not evidenced'},
            'boundaries': BOUNDARIES,
            'optional_nostr_event': None,
            'optional_blockchain_anchor': None,
            'signatures': {'status': 'unsigned'},
            'generated_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        }
        out = outdir / f'{oid}.manifest.json'
        out.write_text(json.dumps(manifest, indent=2) + '\n')
        written.append(str(out.relative_to(ROOT)))
    print('wrote:', ', '.join(written) if written else 'none')


if __name__ == '__main__':
    main(sys.argv[1:])
