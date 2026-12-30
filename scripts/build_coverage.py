#!/usr/bin/env python3
"""Build build-coverage gap tables from data/passive-incomes-catalog.csv.

Outputs:
  data/build-coverage-by-category.csv
  data/build-coverage-by-subject.csv
  data/build-coverage-by-wave.csv
  data/build-coverage-summary.json
  README.md (live summary only)
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data" / "passive-incomes-catalog.csv"
DATA = ROOT / "data"

BUILT_STATUSES = {"prototype", "beta", "built", "released"}
RELEASED_STATUSES = {"released"}


def wave_of(row):
    return row.get("Launch phase", "").strip().split()[0] if row.get("Launch phase", "").strip() else ""


def pct(n, d):
    return round(100.0 * n / d, 2) if d else 0.0


def summarise(rows):
    statuses = Counter(r.get("Build status", "idea") for r in rows)
    return {
        "products": len(rows),
        "prototype": statuses.get("prototype", 0),
        "beta": statuses.get("beta", 0),
        "built": statuses.get("built", 0),
        "released": statuses.get("released", 0),
        "idea": statuses.get("idea", 0),
        "spec": statuses.get("spec", 0),
        "building": statuses.get("building", 0),
        "blocked": statuses.get("blocked", 0),
        "archived": statuses.get("archived", 0),
        "any_implementation": sum(v for k, v in statuses.items() if k in BUILT_STATUSES),
        "released_count": sum(v for k, v in statuses.items() if k in RELEASED_STATUSES),
        "audit_required": sum(1 for r in rows if r.get("Commercial status", "").strip() == "Audit required"),
    }


def write_group(name, key_fn, rows):
    groups = defaultdict(list)
    for r in rows:
        groups[key_fn(r)].append(r)
    out = []
    for key in sorted(groups):
        s = summarise(groups[key])
        out.append({
            "name": key,
            **s,
            "implementation_coverage_pct": pct(s["any_implementation"], s["products"]),
            "release_coverage_pct": pct(s["released_count"], s["products"]),
        })
    cols = ["name", "products", "prototype", "beta", "built", "released", "idea", "spec", "any_implementation", "implementation_coverage_pct", "audit_required"]
    with (DATA / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in out:
            w.writerow(r)
    return out



START = "<!-- live-portfolio:start -->"
END = "<!-- live-portfolio:end -->"


def live_summary(summary):
    total = summary["products"]
    prototypes = summary["prototype_count"]
    return "\n".join([
        START,
        f'[![Catalogue](https://img.shields.io/badge/catalogue-{total}_opportunities-green)](master/README.md)',
        f'[![Prototypes](https://img.shields.io/badge/prototypes-{prototypes}%2F{total}-orange)](registry/BUILD_STATUS.md)',
        "",
        f'**{prototypes} prototype entries out of {total} opportunities** '
        f'({pct(prototypes, total):.2f}%). The catalogue also tracks {summary["spec_count"]} specifications, '
        f'{summary["unbuilt_ideas"]} ideas and {summary["released"]} commercial releases.',
        "",
        f'[Browse {summary["categories_total"]} categories and {summary["subjects_total"]} subjects](master/README.md) '
        'or [check each build](registry/BUILD_STATUS.md). Several entries share an implementation.',
        END,
    ])


def refresh_readme(text, summary):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Expected one live-portfolio section in README.md")
    return text.split(START)[0] + live_summary(summary) + text.split(END)[1]


def main():
    with CATALOG.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("No catalogue rows found")
    cats = write_group("build-coverage-by-category.csv", lambda r: r["Division / field"], rows)
    subs = write_group("build-coverage-by-subject.csv", lambda r: r["Market segment"], rows)
    waves = write_group("build-coverage-by-wave.csv", wave_of, rows)
    st = summarise(rows)
    summary = {
        "as_of": max(r["Built at"] for r in rows),
        "products": st["products"],
        "build_status_counts": Counter(r.get("Build status", "idea") for r in rows),
        "prototype_count": st["prototype"],
        "spec_count": st["spec"],
        "any_implementation": st["any_implementation"],
        "released": st["released_count"],
        "implementation_coverage_pct": pct(st["any_implementation"], st["products"]),
        "release_coverage_pct": pct(st["released_count"], st["products"]),
        "unbuilt_ideas": st["idea"],
        "unimplemented_total": st["products"] - st["any_implementation"],
        "categories_total": len(cats),
        "categories_with_any_implementation": sum(1 for c in cats if c["any_implementation"] > 0),
        "categories_with_zero_implementation": [c["name"] for c in cats if c["any_implementation"] == 0],
        "subjects_total": len(subs),
        "subjects_with_any_implementation": sum(1 for c in subs if c["any_implementation"] > 0),
        "subjects_with_zero_implementation": [c["name"] for c in subs if c["any_implementation"] == 0],
        "audit_required_source_status": st["audit_required"],
        "no_price_items": sum(1 for r in rows if not r.get("Price low (£)", "").strip()),
        "market_sizing_missing": sum(1 for r in rows if r.get("Market sizing input status", "").strip() == "Missing assumptions"),
    }
    summary["build_status_counts"] = dict(summary["build_status_counts"])
    (DATA / "build-coverage-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    readme = ROOT / "README.md"
    readme.write_text(refresh_readme(readme.read_text(encoding="utf-8"), summary), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("\nCategories:")
    for c in cats:
        print(f"  {c['name']}: {c['any_implementation']}/{c['products']} ({c['implementation_coverage_pct']}%)")
    print("\nSubjects with implementation:")
    for s in subs:
        if s["any_implementation"]:
            print(f"  {s['name']}: {s['prototype']}/{s['products']} ({s['implementation_coverage_pct']}%)")
    print("\nWaves:")
    for w in waves:
        print(f"  {w['name']}: {w['any_implementation']}/{w['products']} ({w['implementation_coverage_pct']}%)")


if __name__ == "__main__":
    main()
