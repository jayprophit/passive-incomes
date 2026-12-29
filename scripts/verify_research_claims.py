#!/usr/bin/env python3
"""Offline verification register checker (structural only; no network browsing)."""
from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {
    "claims-register.csv": {"verified_internal_check", "verified_structural_check", "verified_with_primary_source", "pending", "unverified_secondary_source", "educational_only", "template_not_legal_advice", "verified_absence_of_evidence"},
    "creator-platform-source-register.csv": {"pending_primary_source_verification", "verified_with_primary_source"},
    "blockchain-model-source-register.csv": {"pending_primary_and_legal_review", "verified_with_primary_source", "needs_legal_review"},
    "source-register.csv": {"pending", "verified_with_primary_source", "structural-only"},
}

def main():
    base = ROOT / "verification"
    summary = {"date": "2026-12-29", "scope": "Offline structural validation of verification registers; NOT primary-source or independent verification", "files": {}}
    errors = []
    for name, allowed in ALLOWED.items():
        rows = list(csv.DictReader((base / name).open(encoding="utf-8-sig", newline="")))
        counts = Counter()
        for i, r in enumerate(rows, 2):
            status = (r.get("status") or r.get("verification_status") or "").strip()
            counts[status] += 1
            if status not in allowed:
                errors.append(f"{name}:{i}: unexpected status {status!r}")
        summary["files"][name] = {"rows": len(rows), "status_counts": dict(sorted(counts.items()))}
    summary["errors"] = errors
    summary["result"] = "PASS_STRUCTURAL" if not errors else "FAIL"
    (base / "verification-report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
