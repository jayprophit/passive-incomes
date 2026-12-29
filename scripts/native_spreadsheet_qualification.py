#!/usr/bin/env python3
"""Run the licensed workbook examples in real LibreOffice Calc.

Only disposable test fixtures are populated; never rewrite a published workbook,
delivery edition or register. Standard library plus an installed soffice binary.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import subprocess
import tempfile
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "products/evidence/batch-006-delivery-editions.json"
SS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("", SS)
ET.register_namespace("r", REL)
NEUTRAL_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
NEUTRAL_TIME = re.compile(r"\d{2}:\d{2}")
CELL = re.compile(r"[A-Z]{1,3}[1-9][0-9]*")


def tag(name):
    return f"{{{SS}}}{name}"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_bytes(root, rel, sha, length):
    path = PurePosixPath(rel)
    target = root / rel
    if path.is_absolute() or ".." in path.parts or "\\" in rel or target.resolve() != target:
        raise ValueError(f"Unsafe artifact path: {rel}")
    data = target.read_bytes()
    if (digest(data), len(data)) != (sha, length):
        raise ValueError(f"Artifact hash/size mismatch: {rel}")
    return data


def archive(raw):
    z = zipfile.ZipFile(io.BytesIO(raw))
    names = z.namelist()
    if (len(names) != len(set(names)) or len(names) > 10000
            or sum(m.file_size for m in z.infolist()) > 64 * 1024 * 1024
            or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts
                   or "\\" in n for n in names)
            or any("vbaproject" in n.lower() or "externallinks/" in n.lower() for n in names)
            or z.testzip() is not None):
        z.close()
        raise ValueError("Unsafe, unsupported, or corrupt archive")
    return z


def sheet_paths(z):
    book = ET.fromstring(z.read("xl/workbook.xml"))
    pr = book.find(tag("workbookPr"))
    if pr is not None and pr.get("date1904") in ("1", "true"):
        raise ValueError("1904 date system not supported by this fixture")
    relations = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in relations if r.tag == f"{{{PKG}}}Relationship"
               and r.get("Type", "").endswith("/worksheet") and r.get("TargetMode") != "External"}
    paths = {}
    for sheet in book.findall(f".//{tag('sheet')}"):
        target = targets[sheet.get(f"{{{REL}}}id")]
        path = posixpath.normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
        if not path.startswith("xl/worksheets/") or path not in z.namelist():
            raise ValueError("Unsafe or absent worksheet")
        paths[sheet.get("name")] = path
    return book, paths


def cells(sheet):
    return {c.get("r"): c for c in sheet.iter(tag("c"))}


def typed_input(value):
    """Use real Excel serial dates/times for documented ISO input conventions."""
    if isinstance(value, bool):
        raise ValueError("Boolean input not supported")
    if isinstance(value, (int, float)) and math.isfinite(value):
        return "n", str(value)
    if isinstance(value, str):
        if NEUTRAL_DATE.fullmatch(value):
            d = date.fromisoformat(value)
            if d < date(1900, 3, 1):
                raise ValueError("Unsupported early Excel serial date")
            return "n", str((d - date(1899, 12, 30)).days)
        if NEUTRAL_TIME.fullmatch(value):
            h, m = map(int, value.split(":"))
            if h >= 24 or m >= 60:
                raise ValueError("Invalid time")
            return "n", str((h * 60 + m) / 1440)
        return "inlineStr", value
    raise ValueError("Unsupported test input")


def fixture_bytes(raw, scenarios):
    """Inject test input into copies only and delete formula caches, forcing recalculation."""
    with archive(raw) as z:
        book, paths = sheet_paths(z)
        if not set(scenarios) <= paths.keys():
            raise ValueError("Unknown example worksheet")
        changed = {}
        for name, path in paths.items():
            sheet = ET.fromstring(z.read(path))
            by_addr = cells(sheet)
            for addr, value in scenarios.get(name, {}).get("inputs", {}).items():
                c = by_addr.get(addr)
                if not CELL.fullmatch(addr) or c is None or c.find(tag("f")) is not None:
                    raise ValueError(f"Input is not an existing non-formula cell: {name}!{addr}")
                for child in list(c):
                    c.remove(child)
                if value is None:
                    c.attrib.pop("t", None)
                    continue
                kind, val = typed_input(value)
                c.set("t", kind)
                if kind == "inlineStr":
                    ET.SubElement(ET.SubElement(c, tag("is")), tag("t")).text = val
                else:
                    ET.SubElement(c, tag("v")).text = val
            for addr in scenarios.get(name, {}).get("expected", {}):
                if addr not in by_addr or by_addr[addr].find(tag("f")) is None:
                    raise ValueError(f"Expected cell is not a formula: {name}!{addr}")
            for c in by_addr.values():
                if c.find(tag("f")) is not None:
                    for cached in c.findall(tag("v")) + c.findall(tag("is")):
                        c.remove(cached)
                    c.attrib.pop("t", None)
            changed[path] = ET.tostring(sheet, encoding="utf-8", xml_declaration=True)
        calc = book.find(tag("calcPr"))
        if calc is None:
            raise ValueError("No calculation settings in original workbook")
        # Fixture only: force a fresh calculation rather than trusting original cached results.
        calc.set("calcMode", "auto")
        calc.set("fullCalcOnLoad", "1")
        calc.set("forceFullCalc", "1")
        changed["xl/workbook.xml"] = ET.tostring(book, encoding="utf-8", xml_declaration=True)
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as target:
            for member in z.infolist():
                target.writestr(member, changed[member.filename] if member.filename in changed else z.read(member))
        return out.getvalue()


def read_value(c, strings):
    if c is None:
        return None
    value = c.findtext(tag("v"))
    kind = c.get("t", "n")
    if kind == "e":
        return {"formula_error": value}
    if kind == "s":
        return strings[int(value)]
    if kind == "inlineStr":
        return "".join(t.text or "" for t in c.iter(tag("t")))
    if kind == "str":
        return value or ""
    if kind == "b":
        return value == "1"
    if value is None or value == "":
        return ""
    return float(value)


def equal(actual, expected):
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                and math.isfinite(actual) and math.isclose(actual, expected, rel_tol=0, abs_tol=1e-7))
    return actual == expected


def inspect_result(raw, scenarios):
    checks, errors = [], []
    with archive(raw) as z:
        _, paths = sheet_paths(z)
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            sst = ET.fromstring(z.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in si.iter(tag("t"))) for si in sst.findall(tag("si"))]
        for name, path in paths.items():
            sheet = ET.fromstring(z.read(path))
            by_addr = cells(sheet)
            for addr, c in by_addr.items():
                if c.get("t") == "e":
                    errors.append({"sheet": name, "cell": addr, "error": c.findtext(tag("v"))})
            for addr, expected in scenarios.get(name, {}).get("expected", {}).items():
                c = by_addr.get(addr)
                present = c is not None and c.find(tag("f")) is not None
                actual = read_value(c, strings)
                checks.append({"sheet": name, "cell": addr, "expected": expected, "actual": actual,
                               "formula_present": present, "result": "PASS" if present and equal(actual, expected) else "FAIL"})
    if len(checks) != sum(len(x.get("expected", {})) for x in scenarios.values()):
        raise ValueError("Output lost one or more expected worksheets")
    return checks, errors


def load_editions(root):
    raw_manifest = (root / MANIFEST).read_bytes()
    manifest = json.loads(raw_manifest)
    workbooks, editions = {}, []
    full_license = (root / "LICENSE").read_bytes()
    for oid, entry in sorted(manifest["editions"].items()):
        raw = checked_bytes(root, entry["path"], entry["sha256"], entry["bytes"])
        original_path = root / entry["original_artifact"]
        original = checked_bytes(root, entry["original_artifact"], entry["original_sha256"], original_path.stat().st_size)
        with archive(raw) as z:
            if z.read("LICENSE.txt") != full_license:
                raise ValueError(f"Licence mismatch: {oid}")
            examples = json.loads(z.read("examples.json"))
            if not examples or len(examples) != len(entry["components"]):
                raise ValueError(f"Example/component count mismatch: {oid}")
            for member, component in entry["components"].items():
                child = member.split("_", 1)[0]
                data = z.read(member)
                if data != checked_bytes(root, component["path"], component["sha256"], component["bytes"]):
                    raise ValueError(f"Component mismatch: {oid}/{member}")
                if len(entry["components"]) == 1:
                    if data != original:
                        raise ValueError(f"Original workbook mismatch: {oid}/{member}")
                else:
                    with archive(original) as bundle:
                        if data != bundle.read(member):
                            raise ValueError(f"Original bundle component mismatch: {oid}/{member}")
                if child not in examples:
                    raise ValueError(f"Missing worked example: {oid}/{child}")
                record = {"sha256": component["sha256"], "bytes": data, "examples": examples[child]}
                if child in workbooks and workbooks[child] != record:
                    raise ValueError(f"Bundle example/byte drift: {oid}/{child}")
                workbooks[child] = record
            editions.append({"opportunity_id": oid, "path": entry["path"], "sha256": entry["sha256"],
                             "components": sorted(examples)})
    if manifest.get("edition_count") != len(editions):
        raise ValueError("Edition count drift")
    return digest(raw_manifest), workbooks, editions


# One additional adverse/boundary scenario per unique workbook. Expected outputs
# are explicitly stated against the current workflow, not derived from Calc.
BOUNDARIES = {
    "OP-001": {"Timesheet": {"inputs": {"F10": 600}, "expected": {
        "M10": "Invalid input", "J10": "", "L10": "", "M11": "OK", "L11": 88,
        "C5": 88, "F5": 5.5, "I5": 1}}},
    "OP-002": {"Cash ledger": {"inputs": {"F10": -1}, "expected": {
        "J10": "Invalid input", "G10": "", "I10": "", "J11": "OK",
        "C5": 0, "E5": 45, "G5": -45, "I5": 1}}},
    "OP-003": {
        "Invoice register": {"inputs": {"G10": 121}, "expected": {
            "I10": "Invalid input", "H10": "", "J10": "", "J11": "Paid",
            "C5": 80, "E5": 80, "G5": 0, "I5": 1}},
        "Invoice draft": {"inputs": {"C10": 0}, "expected": {"E10": 0, "F10": "OK"}}},
    "OP-004": {"Forecast": {"inputs": {"C10": None}, "expected": {
        "I10": "Missing input", "G10": "", "H10": "", "J10": 150, "F5": "", "I5": ""}}},
    "OP-008": {
        "Job register": {"inputs": {}, "expected": {"L10": "OK", "I5": 250}},
        "Action register": {"inputs": {"C10": "MISSING-JOB"}, "expected": {
            "I10": "OK", "J10": "Job not valid", "K10": "Review row", "I5": 0}}},
    "OP-101": {
        "Mileage": {"inputs": {"H10": 999}, "expected": {
            "L10": "Invalid input", "I10": "", "K10": "", "L11": "OK",
            "F5": 0, "I5": 0, "L5": 1}},
        "Vehicle costs": {"inputs": {"G10": 0}, "expected": {
            "K10": "Invalid input", "I10": "", "J10": "", "K11": "OK",
            "C5": 5, "F5": 0, "I5": 1}}},
    "OP-103": {"Training register": {"inputs": {"I10": "Checked"}, "expected": {
        "K10": "Invalid input", "L10": "Review row", "M10": "Review row", "I5": 0, "L5": 0}}},
    "OP-104": {"Asset register": {"inputs": {"B11": "DEMO-A1"}, "expected": {
        "L10": "Duplicate ID", "M10": "Review row", "L11": "Duplicate ID", "M11": "Review row", "I5": 0, "L5": 0}}},
}


def boundary_scenario(oid, documented):
    return {name: {"inputs": {**documented[name]["inputs"], **change["inputs"]},
                   "expected": change["expected"]}
            for name, change in BOUNDARIES[oid].items()}


def execute_one(soffice, oid, scenario_name, record, scenarios):
    # Each calculation has an isolated user profile and a bounded runtime.
    with tempfile.TemporaryDirectory(prefix=f"native-calc-{oid}-") as temp:
        folder = Path(temp)
        source, output = folder / "input.xlsx", folder / "out"
        output.mkdir()
        source.write_bytes(fixture_bytes(record["bytes"], scenarios))
        try:
            process = subprocess.run([soffice, "-env:UserInstallation=" + (folder / "profile").as_uri(),
                                      "--headless", "--nologo", "--nodefault", "--norestore",
                                      "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", str(output), str(source)],
                                     capture_output=True, text=True, timeout=120, check=False)
            result = output / source.name
            if process.returncode or not result.is_file() or not result.stat().st_size:
                raise RuntimeError(f"Calc export missing or return code {process.returncode}")
            checks, errors = inspect_result(result.read_bytes(), scenarios)
            return {"opportunity_id": oid, "scenario": scenario_name, "artifact_sha256": record["sha256"],
                    "checks": checks, "formula_error_cells": errors,
                    "result": "PASS" if checks and all(c["result"] == "PASS" for c in checks) and not errors else "FAIL"}
        except (subprocess.TimeoutExpired, RuntimeError, ValueError, OSError, zipfile.BadZipFile) as exc:
            # Preserve individual failures. Do not count unexecuted cells as passing.
            message = "Native calculation timed out" if isinstance(exc, subprocess.TimeoutExpired) else str(exc)
            return {"opportunity_id": oid, "scenario": scenario_name, "artifact_sha256": record["sha256"],
                    "checks": [], "formula_error_cells": [], "result": "FAIL", "execution_error": message}


def execute_batch(soffice, workbooks, scenario, workers):
    jobs = []
    for oid, record in sorted(workbooks.items()):
        if scenario in ("documented", "both"):
            jobs.append((oid, "documented-example", record, record["examples"]))
        if scenario in ("adverse", "both"):
            jobs.append((oid, "adverse-boundary", record, boundary_scenario(oid, record["examples"])))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(execute_one, soffice, *job) for job in jobs]
        return [f.result() for f in futures]


def run(root, soffice, scenario="both", workers=2):
    root = root.resolve()
    version = subprocess.run([soffice, "--version"], capture_output=True, text=True, timeout=20, check=True).stdout.strip()
    man_sha, workbooks, editions = load_editions(root)
    if set(workbooks) != set(BOUNDARIES):
        raise ValueError("Extend native boundary coverage for changed workbook set")
    results = execute_batch(soffice, workbooks, scenario, workers)
    return {"scope": "Real headless LibreOffice Calc recalculation of disposable populated copies of manifest-pinned workbooks; not Microsoft Excel, GUI, customer or production release qualification.",
            "engine": version, "scenario_selection": scenario, "workers": workers, "manifest_sha256": man_sha, "editions": editions,
            "summary": {"editions_verified": len(editions), "unique_workbooks": len(workbooks),
                        "scenarios": len(results), "cell_checks": sum(len(r["checks"]) for r in results),
                        "passed": sum(c["result"] == "PASS" for r in results for c in r["checks"]),
                        "failed": sum(c["result"] != "PASS" for r in results for c in r["checks"]),
                        "formula_error_cells": sum(len(r["formula_error_cells"]) for r in results),
                        "failed_scenarios": sum(r["result"] != "PASS" for r in results)},
            "results": results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT)
    p.add_argument("--soffice", default=shutil.which("soffice") or shutil.which("libreoffice"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--scenario", choices=("documented","adverse","both"), default="both")
    p.add_argument("--workers", type=int, choices=(1,2,3,4), default=2)
    args = p.parse_args()
    if not args.soffice:
        p.error("A real LibreOffice Calc installation is required; no synthetic fallback")
    report = run(args.root, args.soffice, args.scenario, args.workers)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2))
    if report["summary"]["failed_scenarios"]:
        for result in report["results"]:
            if result["result"] != "PASS":
                print(result["opportunity_id"], result["scenario"], result.get("execution_error"), [c for c in result["checks"] if c["result"] != "PASS"], result["formula_error_cells"][:12])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
