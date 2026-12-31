#!/usr/bin/env python3
"""Portfolio-wide target/format/stack planning and evidence gate; never infer compatibility."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = "quality/platform-support/profiles.json"
REG_PATH = "registry/platform-stack-matrix.csv"
SOURCE_PATH = "registry/built-products.csv"
QUALITY_PATH = "registry/product-quality-register.csv"
SUPPORTED = {"verified", "partial", "untested", "unsupported", "not_applicable"}
ID = re.compile(r"OP-\d{3,}")
SHA = re.compile(r"[0-9a-f]{64}")
# Curated routes for the current actual pilots and packaged formats; routes are proposals, not support.
CURATED = {
    "spreadsheet": [1,2,3,4,8,10,11,101,103,104],
    "ai_agent_workflow": [6,7,12],
    "document_template": [13,14,15,16,19,90,91,97,105,777,790,791],
    "cad_manufacturing": [17,96,244,245,248,249,275],
    "electronics_schematic": [398],
    "game_asset": [100,285,286,287,458,459],
    "audio_sound": [438,467],
    "video_motion": [447,448,455],
    "local_software": [18,98],
    "data_toolkit": [89,176,177,178,179,180,181,182,183,184,185,188,189,197,768,769,771,772,773,774,775,778,779,781,782,783,786,788,792,793,795],
    "web_template": [92,94],
    "web_app": [99,126,190,195,196,198,201,202,203,212,213,214,215,216,299,307,446,456,471,794],
    "visual_stock": [95,259,272],
    "financial_research": list(range(743,768)) + [770,776,780,787,789],
    "plugin_extension": [443,453,784,785],
}
CURATED_ROUTE = {f"OP-{n:03d}": profile for profile, ns in CURATED.items() for n in ns}
RULES = [
    ("electronics_schematic", r"\b(?:PCB|schematic|circuit|electronics development kit|electronic design)"),
    ("cad_manufacturing", r"\b(?:CAD|STL|STEP design|3MF|DXF|CNC|laser cutting|3D print|blueprint|enclosure|fabrication|manufacturing jig|manufacturing fixture)"),
    ("game_asset", r"\b(?:game assets?|game characters?|game environments?|game UI|3D models?|textures?)\b"),
    ("plugin_extension", r"\b(?:plugins?|browser extensions?|add-ons?|presets? manager)\b"),
    ("audio_sound", r"\b(?:audio|sound|sample libraries?|sample packs?|sound banks?|music instruments?|one-shot|presets?|MIDI|waveform)\b"),
    ("video_motion", r"\b(?:video|motion|animation|film|storyboards?)\b"),
    ("visual_stock", r"\b(?:stock images?|stock illustrations?|photography|backgrounds?|wallpapers?|icons?|SVG|graphics design assets?|illustrations?|posters?)\b"),
    ("game_application", r"\b(?:game|gaming)\b"),
    ("spreadsheet", r"\b(?:spreadsheet|workbook|XLSX|Excel)\b"),
    ("ai_agent_workflow", r"\b(?:AI agents?|prompt|AI agent teams?|orchestration|AI model|inference|hive mind)\b"),
    ("document_template", r"\b(?:template|guide|checklist|notebook|planner|reference cards?|e-books?|publication)\b"),
    ("financial_research", r"\b(?:investments?|bonds?|equities|shares|mortgage|funds?|cash flow|pension|rental|valuation|interest|dividends?|trading|finance|financial)\b"),
    ("platform_infrastructure", r"\b(?:operating system|infrastructure|cloud|marketplace|platform|server|SDK|API)\b"),
    ("physical_product", r"\b(?:hardware|robotics|wearable|sensor|device|physical product|household invention|prototype)\b"),
    ("web_app", r"\b(?:website|web app|dashboard|portal|management application|online store)\b"),
    ("data_toolkit", r"\b(?:registry|register|tracker|database|dataset|ledger|data export)\b"),
    ("local_software", r"\b(?:software|application|utility|toolkit|script|editor|simulator|calculator)\b"),
]
DIVISION_ROUTES = {
    "Digital products": "document_template", "Software": "local_software",
    "Artificial intelligence": "ai_agent_workflow", "Scientific intelligence": "scientific_reference",
    "Engineering": "physical_product", "Sustainability": "scientific_reference",
    "Creative technology": "visual_stock", "Education": "document_template",
    "Business technology": "business_service", "Infrastructure": "platform_infrastructure",
    "Gaming": "game_application", "Commerce": "platform_infrastructure",
    "Research and development": "scientific_reference", "Intellectual property": "scientific_reference",
}


def read_table(root, relative):
    with (root/relative).open(encoding="utf-8-sig", newline="") as stream:
        out = {}
        for row in csv.DictReader(stream):
            oid = row["Item ID"]
            if not ID.fullmatch(oid) or oid in out:
                raise ValueError("Missing/duplicate/invalid opportunity ID")
            out[oid] = row
        return out


def profile_for(oid, row):
    if oid in CURATED_ROUTE:
        return CURATED_ROUTE[oid], "curated"
    for profile, regex in RULES:
        if re.search(regex, row["Opportunity"], re.I):
            return profile, "title_plan"
    return DIVISION_ROUTES.get(row["Division"], "scope_required"), "division_plan"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence_ref(root, ref):
    if not isinstance(ref, dict):
        raise ValueError("Invalid evidence reference")
    rel, want = ref.get("path"), ref.get("sha256")
    if not isinstance(rel, str) or not SHA.fullmatch(str(want)):
        raise ValueError("Missing evidence path/hash")
    p = PurePosixPath(rel)
    target = root/rel
    if p.is_absolute() or ".." in p.parts or "\\" in rel or not target.is_file() or target.resolve() != target:
        raise ValueError("Unsafe or missing evidence path")
    if sha(target) != want:
        raise ValueError("Evidence hash mismatch")


def require_evidence(root, item):
    refs = item.get("evidence")
    if not isinstance(refs, list) or not refs:
        raise ValueError("Evidence required")
    for ref in refs:
        evidence_ref(root, ref)


def require_text(item, field):
    if not isinstance(item.get(field), str) or not item[field].strip():
        raise ValueError("Missing " + field)


def validate_record(root, oid, profile_name, spec, registry_row, quality_row, record):
    """Verify record structure and pinned evidence, not the truth of reviewer claims."""
    if record.get("opportunity_id") != oid or record.get("profile") != profile_name:
        raise ValueError("Wrong opportunity/profile")
    artifact = quality_row.get("Artifact SHA256", "")
    prefix = "https://github.com/jayprophit/passive-incomes/blob/main/"
    url = registry_row.get("Artifact or app URL","")
    if url.startswith(prefix):
        local = root/url[len(prefix):]
        if not local.is_file() or local.resolve()!=local or not local.is_relative_to(root/"products"/oid):
            raise ValueError("Missing or unsafe canonical local artifact")
        actual = sha(local)
        if artifact and artifact != actual:
            raise ValueError("Quality register artifact mismatch")
        artifact = actual
    if SHA.fullmatch(artifact):
        if record.get("artifact_sha256") != artifact:
            raise ValueError("Record not bound to current artifact")
    else:
        if not re.fullmatch(r"[0-9a-f]{40,64}", str(record.get("source_revision", ""))):
            raise ValueError("Exact external source revision required")
        if record.get("canonical_source") != registry_row.get("Repository URL") or not record.get("canonical_source"):
            raise ValueError("Canonical source mismatch")
    require_text(record, "scope")
    require_text(record, "reviewer")
    targets = record.get("targets", {})
    if set(targets) != set(spec["targets"]):
        raise ValueError("Every platform/device target must have an explicit disposition")
    verified_targets = {t for t, row in targets.items() if row.get("status") == "verified"}
    if not verified_targets:
        raise ValueError("No verified end-to-end target")
    for t, row in targets.items():
        status = row.get("status")
        if status not in SUPPORTED or status in {"partial", "untested"}:
            raise ValueError("Unresolved target: " + t)
        if status == "verified":
            for field in ("environment", "workflow", "result"):
                require_text(row, field)
            require_evidence(root, row)
        else:
            # Unsupported/specialty target must be transparent, justified and have a
            # genuinely verified alternate path or explicit approved scope exception.
            require_text(row, "reason")
            alternate = row.get("alternate_verified_target")
            if alternate not in verified_targets:
                require_evidence(root, row.get("approved_scope_exception", {}))
    choices = record.get("delivery_options", [])
    if not isinstance(choices, list) or len(choices) < 2:
        raise ValueError("At least two delivery options must be assessed")
    names, usable = set(), 0
    for c in choices:
        require_text(c, "format")
        if c["format"] in names:
            raise ValueError("Duplicate format option")
        names.add(c["format"])
        if c.get("status") == "verified":
            usable += 1
            require_evidence(root, c)
        elif c.get("status") in {"unsupported", "not_applicable"}:
            require_text(c, "reason")
            require_evidence(root, c.get("approved_scope_exception", {}))
        else:
            raise ValueError("Unresolved format choice")
    if not usable:
        raise ValueError("No verified delivery option")
    if usable < 2:
        require_evidence(root, record.get("single_format_exception", {}))
    profile = spec["profiles"][profile_name]
    layers = record.get("layers", {})
    all_layers = set(spec["core_layers"] + spec["additional_layers"])
    required = set(spec["core_layers"] + profile["required_layers"])
    if set(layers) != all_layers:
        raise ValueError("Every stack layer must have an explicit disposition")
    for layer, row in layers.items():
        if row.get("status") == "verified":
            require_evidence(root, row)
        elif row.get("status") == "not_applicable" and layer not in required:
            require_text(row, "reason")
            require_evidence(root, row)
        else:
            raise ValueError("Incomplete or required stack layer: " + layer)


def build(root):
    root = root.resolve()
    spec = json.loads((root/SPEC_PATH).read_text())
    registry = read_table(root, SOURCE_PATH)
    quality = read_table(root, QUALITY_PATH)
    if not registry or set(registry) != set(quality):
        raise ValueError("Build and quality register IDs differ")
    rows, blockers = [], []
    for oid, row in sorted(registry.items()):
        stage = row["Build status"]
        profile, basis = profile_for(oid, row)
        if profile not in spec["profiles"]:
            raise ValueError("Unknown profile")
        if quality[oid]["Build stage"] != stage:
            raise ValueError("Build/quality stage drift: " + oid)
        record_path = root/"quality/platform-support/records"/(oid+".json")
        status = "unqualified"
        if stage in {"built", "released"}:
            try:
                validate_record(root, oid, profile, spec, row, quality[oid], json.loads(record_path.read_text()))
                status = "evidence_structure_checked"
            except (ValueError, OSError, TypeError, AttributeError, KeyError) as exc:
                blockers.append({"opportunity_id": oid, "reason": str(exc)})
        elif record_path.is_file():
            status = "review_record_pending"
        rows.append({"opportunity_id": oid, "build_stage": stage, "delivery_profile": profile,
                     "profile_basis": basis, "platform_coverage": status,
                     "full_stack_completion": status,
                     "format_options": status})
    return rows, blockers


def write_csv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true", help="Fail on stale committed matrix")
    p.add_argument("--output", type=Path, help="Write expanded all-ID JSON evidence report")
    a = p.parse_args()
    rows, blockers = build(ROOT)
    data = write_csv(rows)
    matrix = ROOT/REG_PATH
    if a.check:
        if matrix.read_text(encoding="utf-8") != data:
            blockers.append({"reason":"Stale platform/stack matrix; regenerate"})
    else:
        matrix.write_text(data, encoding="utf-8")
    if a.output:
        spec = json.loads((ROOT/SPEC_PATH).read_text())
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps({"scope":"Planning routes only; no universal compatibility or full-stack completion asserted",
            "targets":spec["targets"],"profiles":spec["profiles"],"products":rows,"blockers":blockers},indent=2)+"\n")
    print(json.dumps({"opportunities":len(rows),"profiles":len({x["delivery_profile"] for x in rows}),
                      "unqualified":sum(x["platform_coverage"]=="unqualified" for x in rows),
                      "blockers":blockers},indent=2))
    return int(bool(blockers))


if __name__ == "__main__":
    raise SystemExit(main())
