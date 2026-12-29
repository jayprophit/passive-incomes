#!/usr/bin/env python3
"""Fail-closed structural and artifact integrity checks; no network or spend."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse
from xml.etree import ElementTree as ET

import build_catalog as catalog

ROOT = catalog.ROOT
REPO = "https://github.com/jayprophit/passive-incomes"
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
LOCAL_STAGES = {"prototype", "beta", "built", "released"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def unique(rows, key):
    out = {}
    for row in rows:
        value = row[key].strip()
        require(value and value not in out, f"Duplicate/empty {key}: {value}")
        out[value] = row
    return out


def local_path(url, prefix):
    if not url.startswith(prefix):
        return None
    rel = unquote(url[len(prefix):])
    p = (ROOT / rel).resolve()
    require(p.is_relative_to(ROOT.resolve()), f"Unsafe path: {url}")
    return p


def verify_xlsx(p):
    with zipfile.ZipFile(p) as z:
        require(z.testzip() is None, f"Invalid XLSX archive: {p}")
        require(not any("externalLinks/" in n or "vbaProject" in n for n in z.namelist()),
                f"Unexpected external link or macro: {p}")
        formula_count = 0
        for name in z.namelist():
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"):
                sheet = ET.fromstring(z.read(name))
                require(not any(c.get("t") == "e" for c in sheet.findall(".//s:c", NS)),
                        f"Cached formula error: {p}/{name}")
                formula_count += len(sheet.findall(".//s:f", NS))
        require(formula_count > 0, f"No formulas: {p}")
        return formula_count


def verify():
    lock = json.loads((ROOT / "data/source/source.lock.json").read_text())
    require(sha256(catalog.SOURCE) == lock["sha256"], "Original source snapshot changed")
    original = read_csv(catalog.SOURCE)
    require(len(original) == lock["rows"], "Original source row count changed")
    fields, source = catalog.load_source()
    opps = unique([r for r in source if r["Record type"] == "Opportunity / component"],
                  "Opportunity ID or reference")
    registry = unique(read_csv(catalog.REGISTRY), "Item ID")
    combined = unique(read_csv(ROOT / "data/passive-incomes-catalog.csv"), "Opportunity ID or reference")
    require(opps.keys() == combined.keys() == registry.keys(), "Source / catalogue / registry ID mismatch")
    queue = unique(read_csv(ROOT / "registry/build-queue.csv"), "Item ID")
    expected_open = {oid for oid, row in registry.items() if row["Build status"] not in {"released", "archived"}}
    require(set(queue) == expected_open, "Open build queue is stale")
    seen_paths = set()
    for oid, row in opps.items():
        require(re.fullmatch(r"OP-\d{3,}", oid), f"Invalid ID: {oid}")
        require(all(row[key] == combined[oid][key] for key in fields), f"Source data mismatch on {oid}")
        r = registry[oid]
        require(r["Build status"] in catalog.BUILD_STATUSES, f"Invalid stage: {oid}")
        for field, target in [("Build status", "Build status"), ("Repository URL", "Repository built"),
                              ("Artifact or app URL", "Artifact or app URL"), ("Built by", "Built by"),
                              ("Built at", "Built at"), ("Notes", "Build notes")]:
            require(r[field] == combined[oid][target], f"Registry drift: {oid}/{field}")
        path = catalog.product_folder_path(row)
        require(path == combined[oid]["Product folder"] and path not in seen_paths and (ROOT/path).is_file(),
                f"Catalogue path mismatch: {oid}")
        seen_paths.add(path)
        require(f'id: "{oid}"' in (ROOT/path).read_text(encoding="utf-8"), f"Incorrect record ID: {oid}")

    manifests = {}
    for p in sorted((ROOT/"products/evidence").glob("batch-*-manifest.json")):
        document = json.loads(p.read_text())
        for rel, meta in document.get("files", {}).items():
            target = (ROOT/rel).resolve()
            require(target.is_relative_to(ROOT/"products") and target.is_file(), f"Missing/unsafe artifact: {rel}")
            require(sha256(target) == meta["sha256"] and target.stat().st_size == meta["bytes"], f"Artifact hash/size mismatch: {rel}")
            require(rel not in manifests, f"Duplicate current artifact manifest: {rel}")
            manifests[rel] = meta
            if target.suffix == ".xlsx":
                require(verify_xlsx(target) == meta["formula_cells"], f"Formula count mismatch: {rel}")
            elif target.suffix == ".zip":
                with zipfile.ZipFile(target) as z:
                    require(z.testzip() is None, f"Invalid bundle: {rel}")
                    for member, src in meta.get("components", {}).items():
                        require((ROOT/src).resolve().is_relative_to(ROOT/"products"), f"Unsafe bundle component: {src}")
                        require(z.read(member) == (ROOT/src).read_bytes(), f"Bundle component mismatch: {member}")
    local_count = 0
    for oid, r in registry.items():
        if r["Build status"] not in LOCAL_STAGES:
            continue
        require(r["Repository URL"] and r["Notes"] and r["Built at"], f"Missing implementation evidence: {oid}")
        require(urlparse(r["Repository URL"]).scheme == "https", f"Invalid repository URL: {oid}")
        if r["Repository URL"].startswith(REPO + "/tree/main/products/"):
            expected = ROOT/"products"/oid
            require(local_path(r["Repository URL"], REPO+"/tree/main/") == expected, f"Wrong canonical product directory: {oid}")
            target = local_path(r["Artifact or app URL"], REPO+"/blob/main/")
            require(target is not None and target.is_relative_to(expected) and target.is_file()
                    and (expected/"README.md").is_file(), f"Missing local product artifact: {oid}")
            require(str(target.relative_to(ROOT)) in manifests, f"Untracked local artifact: {oid}")
            local_count += 1
    print(f"PASS: {len(original)} immutable source rows, {len(opps)} unique opportunities, "
          f"{len(queue)} open queue entries, {local_count} local product links, {len(manifests)} artifact hashes")


if __name__ == "__main__":
    try:
        verify()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        raise SystemExit(1)
