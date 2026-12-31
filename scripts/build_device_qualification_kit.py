#!/usr/bin/env python3
"""Build/check a disposable, licence-preserving manual spreadsheet test kit.

No proprietary spreadsheet engine is executed here. The seeded workbooks are
NOT the product downloads and do not count as native execution or acceptance.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
from pathlib import Path
import zipfile

from native_spreadsheet_qualification import (
    ROOT, archive, boundary_scenario, digest, fixture_bytes, load_editions,
)

KIT = "quality/dispositions/spreadsheet-native/device-qualification-kit-v0.2.zip"


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def content_digest(raw):
    """Compare actual OOXML member contents, not Python/zlib compression bytes."""
    with archive(raw) as z:
        members = {n: digest(z.read(n)) for n in sorted(z.namelist())}
    return digest(json_bytes(members))


def expected_cases(root):
    root = Path(root).resolve()
    manifest_sha, workbooks, editions = load_editions(root)
    cases = {}
    for oid, original in sorted(workbooks.items()):
        for scenario, data in (
            ("documented-example", original["examples"]),
            ("adverse-boundary", boundary_scenario(oid, original["examples"])),
        ):
            name = f"fixtures/{oid}-{scenario}.xlsx"
            seeded = fixture_bytes(original["bytes"], data)
            cases[name] = {
                "seeded": seeded,
                "metadata": {
                    "opportunity_id": oid, "scenario": scenario,
                    "source_workbook_sha256": original["sha256"],
                    "fixture_members_sha256": content_digest(seeded),
                    "expected": data,
                },
            }
    return manifest_sha, editions, cases


def comparison_csv(cases):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(["Fixture", "Worksheet", "Cell", "Expected value",
                     "Expected kind", "Observed value", "Formula present?",
                     "PASS/FAIL/NOT TESTED", "Evidence reference / notes"])
    for name, record in cases.items():
        for sheet, block in sorted(record["metadata"]["expected"].items()):
            for cell, expected in block["expected"].items():
                kind = "blank display" if expected == "" else "number" if type(expected) in (int, float) else "text"
                # Expected samples are controlled source data; protect formulas
                # in the observation CSV if new examples are later added.
                value = str(expected)
                if kind == "text" and value.startswith(("=", "+", "-", "@", "\t", "\r", "\n")):
                    value = "'" + value
                writer.writerow([name, sheet, cell, value, kind, "", "", "NOT TESTED", ""])
    return out.getvalue().encode("utf-8-sig")


def manual_page(cases):
    e = lambda value: html.escape(str(value), quote=True)
    groups = []
    for name, record in cases.items():
        meta = record["metadata"]
        rows = []
        inputs = []
        for sheet, block in sorted(meta["expected"].items()):
            for cell, value in block["inputs"].items():
                shown = "(clear cell)" if value is None else value if value != "" else "(blank)"
                inputs.append(f"<tr><td>{e(sheet)}</td><td>{e(cell)}</td><td>{e(shown)}</td></tr>")
            for cell, value in block["expected"].items():
                shown = "(blank display, not zero)" if value == "" else value
                rows.append(f"<tr><td>{e(sheet)}</td><td>{e(cell)}</td><td>{e(shown)}</td></tr>")
        groups.append(
            f"<section><h2>{e(meta['opportunity_id'])}: {e(meta['scenario'])}</h2>"
            f"<p><a href=\"{e(name)}\">{e(name.rsplit('/', 1)[1])}</a></p>"
            "<details><summary>Seeded input cells (for original-workbook manual entry)</summary>"
            "<table><thead><tr><th scope=\"col\">Sheet</th><th scope=\"col\">Cell</th><th scope=\"col\">Input</th></tr></thead>"
            f"<tbody>{''.join(inputs)}</tbody></table></details>"
            "<h3>Expected after actual native recalculation</h3>"
            "<table><thead><tr><th scope=\"col\">Sheet</th><th scope=\"col\">Cell</th><th scope=\"col\">Expected</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table></section>")
    return ("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Disposable spreadsheet device qualification kit</title>
<style>body{font:1rem/1.55 system-ui,sans-serif;color:#17242f;background:#fff;margin:auto;padding:1.1rem;max-width:60rem}
h1,h2,h3{line-height:1.2}a{color:#075b9b;overflow-wrap:anywhere}section{margin:2rem 0;padding-top:1rem;border-top:2px solid #bcc8d4}
table{border-collapse:collapse;width:100%;table-layout:fixed}th,td{border:1px solid #aab6c1;text-align:left;padding:.45rem;overflow-wrap:anywhere}
th{background:#eff4f8}th:nth-child(2){width:16%}summary{font-weight:bold} .notice{border:2px solid #955600;padding:1rem;border-radius:.3rem}
@media print{body{font-size:10pt;padding:0}section{break-before:page}tr{break-inside:avoid}a{color:#000}}</style></head>
<body><main><h1>Spreadsheet device qualification kit</h1>
<p class="notice"><strong>Not tested on Microsoft Excel or iPad by this kit.</strong> These disposable synthetic files are not the sellable/product workbooks. No result is premarked as passed.</p>
<h2>Use on the target device</h2><ol>
<li>Extract this ZIP locally. Keep the included licence with the files. Open one seeded workbook directly in the intended spreadsheet application, not in a file preview.</li>
<li>Record exact device, OS, application/version and calculation mode. Make a working copy; force a full recalculation if available. If it does not open, prompts for repair, or shows stale/empty results, record that failure.</li>
<li>Compare each expected result below and in <a href="observations.csv">observations.csv</a>. Record observed values, formula presence and failures rather than assuming correct values. Blank means blank display rather than zero.</li>
<li>Separately open the original licensed edition workbooks and repeat manual input entry, data validation, layout, freeze panes, print/PDF/export, and file-open checks. Seeded copies do not qualify original files or their manual workflows.</li>
<li>Save evidence privately, with the workbook and kit hashes. Do not include customer/business data. A named reviewer must assess actual evidence; this kit is not acceptance, delivery, professional advice or a commercial release.</li>
</ol><p>The manifest records source and seeded workbook hashes and expected scenarios. A blank observation is not a passing result.</p>
""" + "".join(groups) + "\n</main></body></html>\n").encode("utf-8")


def make_entries(root, actual_fixtures=None):
    manifest_sha, editions, cases = expected_cases(root)
    source = Path(root).resolve()
    if actual_fixtures is not None and set(actual_fixtures) != set(cases):
        raise ValueError("Kit fixture coverage mismatch")
    static = {
        "LICENSE.txt": (source / "LICENSE").read_bytes(),
        "START_HERE.html": manual_page(cases),
        "observations.csv": comparison_csv(cases),
    }
    files = dict(static)
    records = []
    for name, record in cases.items():
        expected = record["metadata"]
        raw = record["seeded"] if actual_fixtures is None else actual_fixtures[name]
        if content_digest(raw) != expected["fixture_members_sha256"]:
            raise ValueError(f"Fixture OOXML content differs from expected seed: {name}")
        files[name] = raw
        records.append({
            **expected, "fixture_path": name, "fixture_sha256": digest(raw),
            "fixture_bytes": len(raw),
            "expected_cell_checks": sum(len(block["expected"]) for block in expected["expected"].values()),
        })
    manifest = {
        "schema": "passive-incomes.spreadsheet-device-qualification-kit/v1",
        "source_delivery_manifest_sha256": manifest_sha,
        "source_editions": editions,
        "test_status": "NOT TESTED ON TARGET DEVICE",
        "commercial_release_ready": False, "independent_acceptance": False,
        "fixture_count": len(records),
        "expected_cell_checks": sum(r["expected_cell_checks"] for r in records),
        "static_member_sha256": {name: digest(raw) for name, raw in static.items()},
        "fixtures": records,
    }
    files["manifest.json"] = json_bytes(manifest)
    return files, manifest


def build(root):
    files, manifest = make_entries(root)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 29, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data)
    return out.getvalue(), manifest


def verify(root, raw):
    with archive(raw) as package:
        names = set(package.namelist())
        fixtures = {n: package.read(n) for n in names if n.startswith("fixtures/")}
        expected_files, manifest = make_entries(root, fixtures)
        if names != set(expected_files):
            raise ValueError("Kit fixture or member coverage mismatch")
        for name, expected in expected_files.items():
            if package.read(name) != expected:
                raise ValueError(f"Kit member differs from source-derived expectation: {name}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.output:
        data, _ = build(args.root)
        manifest = verify(args.root, data)
        args.output.write_bytes(data)
    else:
        data = args.check.read_bytes()
        manifest = verify(args.root, data)
    print(json.dumps({
        "sha256": digest(data), "bytes": len(data), "fixture_count": manifest["fixture_count"],
        "expected_cell_checks": manifest["expected_cell_checks"], "test_status": manifest["test_status"],
        "commercial_release_ready": False,
    }, indent=2))


if __name__ == "__main__":
    main()
