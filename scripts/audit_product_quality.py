#!/usr/bin/env python3
"""Deterministic quality screening for the entire portfolio; never a fact-check sign-off."""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import unicodedata
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "https://github.com/jayprophit/passive-incomes/blob/main/"
OP = re.compile(r"OP-[0-9]{3,}", re.ASCII)
SHA = re.compile(r"[0-9a-f]{64}", re.ASCII)
STAGES = ("generate", "deslop", "deduplicate", "ground", "fact_check", "refine", "validate", "verify", "publish")
PROSE_FIELDS = ("Market opportunity / scope", "Pros / advantages", "Cons / risks",
                "Market validation action", "Next action", "Release gate / requirements")
REQUIRED_FIELDS = ("Entry / product / service", "Target customers", "Origin / canonical owner",
                   "First revenue route", "Source entry ID", "Original discussion / provenance",
                   "Release gate / requirements")
PATTERNS = {
    "generic_marketing": re.compile(r"\b(?:game[- ]changer|revolutionary|unlock (?:your|the) potential|"
                                     r"in today.s fast[- ]paced world|cutting[- ]edge|seamlessly)\b", re.I),
    "placeholder_or_unfinished": re.compile(r"\b(?:TODO|TBD|TBC|FIXME|lorem ipsum|insert text here)\b", re.I),
    "strong_claim_requires_evidence": re.compile(r"\b(?:guaranteed (?:profits?|returns?|income|results?)|"
                                                 r"100\s*%\s*(?:accurate|secure|safe)|risk[- ]free)\b", re.I),
}
TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".py", ".html", ".css", ".js", ".mjs", ".ts", ".yaml", ".yml"}
CODE_SUFFIXES = {".py", ".js", ".mjs", ".ts"}
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 10000


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def signals(text):
    return sorted(name for name, pattern in PATTERNS.items() if pattern.search(text))


def unique_csv(path, key):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    result = {}
    for row in rows:
        identifier = row[key]
        if not identifier or identifier in result:
            raise ValueError(f"Duplicate or missing {key} in {path.name}")
        result[identifier] = row
    return result


def safe_file(root, rel):
    if not isinstance(rel, str) or not rel or chr(92) in rel:
        raise ValueError("Invalid relative path")
    p = PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts or "." in p.parts:
        raise ValueError("Path escapes evidence root")
    target = root / rel
    if target.resolve() != target or not target.is_file():
        raise ValueError(f"Missing or symbolic file: {rel}")
    return target


def screen_archive(raw, suffix):
    """Inspect bytes without extracting or executing untrusted package content."""
    result = {"members": 0, "text_files": 0, "source_code_files": 0,
              "formula_cells": 0, "nested_workbooks": 0, "signals": [], "blockers": []}
    flagged = []

    def inspect(data, kind, label, depth):
        if depth > 1:
            raise ValueError("Nested archive depth limit")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            info = z.infolist()
            if not info or len(info) > MAX_ENTRIES or sum(x.file_size for x in info) > MAX_ARCHIVE_BYTES:
                raise ValueError("Archive size or member limit failed")
            seen = set()
            for member in info:
                name = member.filename
                path = PurePosixPath(name)
                portable_name = name.rstrip("/").casefold()
                if (path.is_absolute() or ".." in path.parts or chr(92) in name
                        or re.match(r"^[A-Za-z]:", name) or portable_name in seen
                        or stat.S_ISLNK(member.external_attr >> 16) or member.flag_bits & 1):
                    raise ValueError("Unsafe, encrypted or duplicate archive member")
                seen.add(portable_name)
            if z.testzip() is not None:
                raise ValueError("ZIP integrity failed")
            result["members"] += len(info)
            if kind == ".xlsx":
                if any("externallinks/" in x.filename.lower() or "vbaproject" in x.filename.lower() for x in info):
                    raise ValueError("Unexpected external links or macro")
                if "xl/workbook.xml" not in z.namelist():
                    raise ValueError("Missing workbook XML")
                ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
                for member in info:
                    if member.filename.startswith("xl/worksheets/sheet") and member.filename.endswith(".xml"):
                        sheet = ET.fromstring(z.read(member))
                        if any(cell.get("t") == "e" for cell in sheet.findall(".//s:c", ns)):
                            raise ValueError("Cached spreadsheet error cell")
                        result["formula_cells"] += len(sheet.findall(".//s:f", ns))
                return

            for member in info:
                if member.is_dir():
                    continue
                ext = PurePosixPath(member.filename).suffix.lower()
                if ext == ".xlsx":
                    result["nested_workbooks"] += 1
                    inspect(z.read(member), ext, label + "/" + member.filename, depth + 1)
                    continue
                if ext not in TEXT_SUFFIXES:
                    continue
                text = z.read(member).decode("utf-8-sig")
                result["text_files"] += 1
                found = signals(text)
                if ext in CODE_SUFFIXES:
                    result["source_code_files"] += 1
                if ext == ".py":
                    tree = ast.parse(text, filename=member.filename)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            body = node.body
                            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                                body = body[1:]
                            if (len(body) == 1 and isinstance(body[0], ast.Pass)) or any(
                                    isinstance(item, ast.Raise) and (
                                        isinstance(item.exc, ast.Name) and item.exc.id == "NotImplementedError"
                                        or isinstance(item.exc, ast.Call) and isinstance(item.exc.func, ast.Name)
                                        and item.exc.func.id == "NotImplementedError")
                                    for item in body):
                                found.append("possible_stub_or_unimplemented_function")
                elif ext == ".json":
                    json.loads(text)
                if found:
                    flagged.append({"member": label + "/" + member.filename, "signals": sorted(set(found))})

    try:
        inspect(raw, suffix, "artifact", 0)
    except (ValueError, OSError, zipfile.BadZipFile, RuntimeError, SyntaxError, UnicodeError, ET.ParseError) as exc:
        result["blockers"].append(str(exc))
    result["signals"] = flagged
    return result


def read_manifests(root):
    result = {}
    for path in sorted((root / "products/evidence").glob("batch-*-manifest.json")):
        for rel, meta in json.loads(path.read_text(encoding="utf-8")).get("files", {}).items():
            if rel in result:
                raise ValueError(f"Duplicate artifact manifest: {rel}")
            result[rel] = meta
    return result


def validate_review(root, oid, artifact_sha, local_review):
    """Check record shape and evidence hashes, not reviewer identity or factual truth."""
    path = root / "quality/reviews" / (oid + ".json")
    if not path.is_file():
        return ["missing_quality_review_record"]
    errors = []
    try:
        review = json.loads(safe_file(root, f"quality/reviews/{oid}.json").read_text(encoding="utf-8"))
        if review.get("opportunity_id") != oid:
            errors.append("review_id_mismatch")
        if local_review:
            if not artifact_sha or review.get("artifact_sha256") != artifact_sha:
                errors.append("review_artifact_mismatch")
        elif not re.fullmatch(r"[0-9a-f]{40,64}", str(review.get("source_revision", ""))):
            errors.append("missing_pinned_external_revision")
        refined_by = review.get("refined_by")
        verified_by = review.get("verified_by")
        if (not isinstance(refined_by, str) or not isinstance(verified_by, str) or not refined_by.strip()
                or not verified_by.strip() or normalize(refined_by) == normalize(verified_by)):
            errors.append("separate_reviewers_required")
        checks = review.get("stages", {})
        for stage in STAGES:
            item = checks.get(stage, {})
            if item.get("status") != "verified":
                errors.append("stage_not_verified:" + stage)
                continue
            evidence = item.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                errors.append("missing_evidence:" + stage)
                continue
            for ref in evidence:
                try:
                    digest = ref["sha256"]
                    if (not isinstance(digest, str) or not SHA.fullmatch(digest)
                            or sha(safe_file(root, ref["path"]).read_bytes()) != digest):
                        raise ValueError("Evidence hash mismatch")
                except (KeyError, TypeError, OSError, ValueError):
                    errors.append("invalid_evidence:" + stage)
    except (ValueError, OSError, TypeError, AttributeError):
        errors.append("invalid_quality_review_record")
    return errors


def audit(root=ROOT):
    root = Path(root).resolve()
    catalog = unique_csv(root / "data/passive-incomes-catalog.csv", "Opportunity ID or reference")
    registry = unique_csv(root / "registry/built-products.csv", "Item ID")
    offers = unique_csv(root / "commercial/offer-candidates.csv", "offer_id")
    if set(catalog) != set(registry) or not catalog:
        raise ValueError("Catalogue and registry IDs differ")
    manifests = read_manifests(root)
    repeated = {field: Counter(normalize(row[field]) for row in catalog.values() if row[field].strip())
                for field in PROSE_FIELDS}
    titles = defaultdict(list)
    for oid, row in catalog.items():
        title = re.sub(r"[^\w]+", " ", normalize(row["Entry / product / service"])).strip()
        titles[title].append(oid)
    results = []
    all_blockers = []
    linked = defaultdict(list)
    offer_results = []
    for offer_id, offer in offers.items():
        refs = offer["opportunity_ids"].split(";")
        if not refs or len(refs) != len(set(refs)) or any(ref not in catalog for ref in refs):
            all_blockers.append({"offer_id": offer_id, "code": "invalid_opportunity_reference"})
        for oid in refs:
            linked[oid].append(offer_id)
        offer_results.append({"offer_id": offer_id, "opportunity_ids": refs,
                              "signals": {field: values for field in ("offer_name", "proposed_paid_value",
                                            "required_next_evidence") if (values := signals(offer[field]))},
                              "review_status": "screened_only"})
    for oid, row in catalog.items():
        reg = registry[oid]
        result = {"opportunity_id": oid, "build_stage": reg["Build status"], "review_status": "screened_only",
                  "commercial_offers": sorted(linked[oid]), "signals": [], "blockers": [],
                  "artifact": None, "review_gate": "semantic_and_functional_review_required"}
        if not OP.fullmatch(oid):
            result["blockers"].append("invalid_opportunity_id")
        if row["Build status"] != reg["Build status"]:
            result["blockers"].append("registry_stage_drift")
        for field in REQUIRED_FIELDS:
            if not row[field].strip():
                result["signals"].append({"code": "missing_specific_context", "field": field})
        for field in PROSE_FIELDS:
            text = row[field]
            count = repeated[field][normalize(text)] if text.strip() else 0
            if count >= 5:
                result["signals"].append({"code": "shared_boilerplate_review", "field": field, "count": count})
            for signal in signals(text):
                result["signals"].append({"code": signal, "field": field})
        title = re.sub(r"[^\w]+", " ", normalize(row["Entry / product / service"])).strip()
        if len(titles[title]) > 1:
            result["signals"].append({"code": "possible_duplicate_title", "related_ids": titles[title]})
        if row.get("Market sizing input status") == "Missing assumptions":
            result["signals"].append({"code": "market_assumptions_open"})
        try:
            record = safe_file(root, row["Product folder"])
            result["catalogue_record_sha256"] = sha(record.read_bytes())
        except (ValueError, OSError):
            result["blockers"].append("missing_catalogue_record")

        url = reg["Artifact or app URL"]
        if url.startswith(PREFIX):
            rel = url[len(PREFIX):]
            try:
                path = safe_file(root, rel)
                if not path.is_relative_to(root / "products" / oid):
                    raise ValueError("Local artifact has wrong opportunity path")
                data = path.read_bytes()
                digest = sha(data)
                meta = manifests[rel]
                if digest != meta["sha256"] or len(data) != meta["bytes"]:
                    raise ValueError("Manifest hash/length mismatch")
                package = screen_archive(data, path.suffix.lower())
                result["artifact"] = {"path": rel, "sha256": digest, "bytes": len(data), **package}
                result["blockers"].extend("package:" + x for x in package["blockers"])
                readme = safe_file(root, f"products/{oid}/README.md")
                result["artifact"]["readme_sha256"] = sha(readme.read_bytes())
                result["artifact"]["readme_signals"] = signals(readme.read_text(encoding="utf-8"))
            except (OSError, ValueError, KeyError):
                result["blockers"].append("unverified_local_artifact_or_readme")
        else:
            result["signals"].append({"code": "canonical_asset_review_required" if url else "no_local_artifact_to_review"})
        if reg["Build status"] in {"built", "released"}:
            digest = (result["artifact"] or {}).get("sha256")
            errors = validate_review(root, oid, digest, url.startswith(PREFIX))
            result["blockers"].extend(errors)
            if not errors:
                result["review_gate"] = "evidence_structure_verified_manual_truth_review_still_required"
        for blocker in result["blockers"]:
            all_blockers.append({"opportunity_id": oid, "code": blocker})
        results.append(result)

    n = len(results)
    local = [r for r in results if r["artifact"] is not None]
    counter = Counter(s["code"] for r in results for s in r["signals"])
    return {
        "scope": "Automated screening only; no humanisation, factual, independent or commercial acceptance asserted",
        "pipeline": list(STAGES),
        "summary": {
            "catalogue_entries_screened": n, "local_artifacts_screened": len(local),
            "commercial_offers_screened": len(offers),
            "build_stages": dict(sorted(Counter(r["build_stage"] for r in results).items())),
            "entries_with_review_signals": sum(bool(r["signals"]) for r in results),
            "entries_with_shared_boilerplate": sum(any(s["code"] == "shared_boilerplate_review"
                                                       for s in r["signals"]) for r in results),
            "artifact_text_files_screened": sum(r["artifact"]["text_files"] for r in local),
            "artifact_source_code_files_screened": sum(r["artifact"]["source_code_files"] for r in local),
            "artifact_formula_cells_screened": sum(r["artifact"]["formula_cells"] for r in local),
            "artifact_members_with_review_signals": sum(len(r["artifact"]["signals"]) for r in local),
            "review_signals": dict(sorted(counter.items())),
            "structural_blockers": len(all_blockers),
        },
        "blockers": all_blockers, "products": results, "offers": offer_results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the entire per-ID JSON report")
    args = parser.parse_args()
    try:
        result = audit()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    if result["blockers"]:
        print(json.dumps(result["blockers"], indent=2), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
