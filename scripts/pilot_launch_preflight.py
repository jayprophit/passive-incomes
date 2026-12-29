#!/usr/bin/env python3
"""Read-only evidence reconciliation for the first three spreadsheet offers.

Reconcile the current bytes with already recorded Calc and synthetic delivery
evidence. Does not execute Calc, contact buyers, take payment or release a product.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from native_spreadsheet_qualification import (
    MANIFEST, ROOT, archive, boundary_scenario, checked_bytes, digest, equal,
    load_editions,
)
from pilot_checkout import price_pence

CALC = "quality/dispositions/spreadsheet-native/stable-libreoffice-rehearsal.json"
OFFERS = "commercial/offer-previews/offers.json"
DELIVERY = "commercial/offer-previews/simulated-delivery-evidence.json"
PILOTS = ("OP-001", "OP-010", "OP-011")
PENDING = (
    "Native Microsoft Excel and target device/application first-use qualification",
    "Independent quality, accessibility and rights review",
    "Real consented customer feedback and willingness-to-pay validation",
    "Approved storefront, actual provider test-mode checkout, delivery and refund evidence",
    "Explicit commercial release authority and operating/support readiness",
)


def unique(items, key):
    result = {}
    for item in items:
        value = key(item)
        if value in result:
            raise ValueError(f"Duplicate evidence key: {value}")
        result[value] = item
    return result


def verify_native(report, manifest_hash, workbooks, editions):
    if (report["manifest_sha256"] != manifest_hash or report["editions"] != editions
            or report["scenario_selection"] != "both"
            or not isinstance(report["engine"], str) or not report["engine"].startswith("LibreOffice ")):
        raise ValueError("Native report no longer binds the current edition manifest")
    results = unique(report["results"], lambda r: (r["opportunity_id"], r["scenario"]))
    expected_keys = {(oid, scenario) for oid in workbooks
                     for scenario in ("documented-example", "adverse-boundary")}
    if set(results) != expected_keys:
        raise ValueError("Native scenario coverage mismatch")
    counts = {}
    for oid, workbook in workbooks.items():
        for scenario, fixture in (
            ("documented-example", workbook["examples"]),
            ("adverse-boundary", boundary_scenario(oid, workbook["examples"])),
        ):
            row = results[oid, scenario]
            expected = {(sheet, cell): value for sheet, data in fixture.items()
                        for cell, value in data["expected"].items()}
            checks = unique(row["checks"], lambda c: (c["sheet"], c["cell"]))
            if (row["result"] != "PASS" or row["artifact_sha256"] != workbook["sha256"]
                    or row["formula_error_cells"] != [] or set(checks) != set(expected)
                    or "execution_error" in row):
                raise ValueError(f"Failed or stale native scenario: {oid}/{scenario}")
            for key, wanted in expected.items():
                check = checks[key]
                if (check["formula_present"] is not True or check["result"] != "PASS"
                        or not equal(check["expected"], wanted) or not equal(check["actual"], wanted)):
                    raise ValueError(f"Native cell evidence failed: {oid}/{scenario}/{key}")
            counts[oid] = counts.get(oid, 0) + len(expected)
    total = sum(counts.values())
    summary = {"editions_verified": len(editions), "unique_workbooks": len(workbooks),
               "scenarios": len(expected_keys), "cell_checks": total, "passed": total,
               "failed": 0, "formula_error_cells": 0, "failed_scenarios": 0}
    if report["summary"] != summary:
        raise ValueError("Native summary disagrees with individual exact checks")
    return counts


def preflight(root):
    root = Path(root).resolve()
    manifest_hash, workbooks, editions = load_editions(root)
    report_raw = (root / CALC).read_bytes()
    report = json.loads(report_raw)
    counts = verify_native(report, manifest_hash, workbooks, editions)
    manifests = json.loads((root / MANIFEST).read_bytes())["editions"]
    offers_raw = (root / OFFERS).read_bytes()
    offers = unique(json.loads(offers_raw), lambda r: r["id"])
    delivery_raw = (root / DELIVERY).read_bytes()
    delivered = unique(json.loads(delivery_raw)["tests"], lambda r: r["receipt"])
    by_id = unique(editions, lambda r: r["opportunity_id"])
    pilots = []
    for oid in PILOTS:
        item, current, manifest = offers[oid], by_id[oid], manifests[oid]
        amount = price_pence(item["test_price_low_gbp"])
        if (item["offer_id"] != "OFFER-" + oid or item["stage"] != "prototype"
                or item["checkout"] != "not enabled" or item["delivery"] != "local rehearsal only"
                or amount != price_pence(item["test_price_high_gbp"])
                or item["delivery_path"] != current["path"]
                or item["delivery_sha256"] != current["sha256"]
                or item["delivery_bytes"] != manifest["bytes"]
                or item["artifact_path"] != manifest["original_artifact"]
                or item["sha256"] != manifest["original_sha256"]):
            raise ValueError(f"Offer information not bound to current prototype: {oid}")
        raw = checked_bytes(root, item["delivery_path"], item["delivery_sha256"], item["delivery_bytes"])
        checked_bytes(root, item["artifact_path"], item["sha256"], item["bytes"])
        with archive(raw) as package:
            expected_members = {"LICENSE.txt", "START_HERE.md", "examples.json", *manifest["components"]}
            if set(package.namelist()) != expected_members or not package.read("START_HERE.md").strip():
                raise ValueError(f"Package instructions or contents mismatch: {oid}")
        receipt = delivered["SIMULATED-" + oid]
        if (receipt["result"] != "PASS" or receipt["delivery_path"] != current["path"]
                or receipt["delivery_sha256"] != current["sha256"]
                or receipt["artifact_sha256"] != item["sha256"] or receipt["bytes"] != len(raw)
                or receipt["archive_entries"] != len(expected_members)):
            raise ValueError(f"Synthetic delivery receipt does not match: {oid}")
        pilots.append({"opportunity_id": oid, "title": item["title"],
                       "public_delivery_path": current["path"], "delivery_sha256": current["sha256"],
                       "byte_count": len(raw), "components": current["components"],
                       "recorded_calc_scenarios": 2 * len(current["components"]),
                       "recorded_calc_cell_checks": sum(counts[x] for x in current["components"]),
                       "test_quote_gbp_pence": amount, "synthetic_delivery": "recorded_exact_bytes_match",
                       "build_stage": "prototype", "commercial_release_ready": False,
                       "remaining_gates": list(PENDING)})
    return {"schema": "passive-incomes.pilot-launch-preflight/v1",
            "scope": "Read-only reconciliation of existing recorded evidence, not new native, commercial or independent qualification",
            "technical_evidence_consistent": True, "commercial_release_ready": False,
            "native_engine_as_recorded": report["engine"], "unique_workbooks": len(workbooks),
            "unique_recorded_cell_checks": sum(counts.values()),
            "evidence_sha256": {MANIFEST: manifest_hash, CALC: digest(report_raw),
                               OFFERS: digest(offers_raw), DELIVERY: digest(delivery_raw)},
            "pilots": pilots}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = preflight(args.root)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print("FAIL: " + str(exc))
        return 1
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
