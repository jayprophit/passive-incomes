#!/usr/bin/env python3
"""Build the Passive Incomes catalogue from the source register.

Source of truth
---------------
data/source/Commercial_Portfolio_All_Entries.csv
    The 921-row commercial portfolio register (742 opportunities/components plus
    159 taxonomy/context rows and 20 alias rows).

Optional build tracking
-----------------------
registry/built-products.csv
    One row per opportunity (OP-001 ... OP-742). Fill in the build fields as
    products get built; re-running this script propagates the values into every
    generated item page, subject folder and the combined catalogue CSV.

Outputs
-------
master/<category>/README.md
master/<category>/<subject>/README.md
master/<category>/<subject>/entries.csv
master/<category>/<subject>/<product-folder>/README.md
master/README.md
data/passive-incomes-catalog.csv
data/divisions.csv
data/subjects.csv
registry/built-products.csv  (created on first run; never overwrites values)

No third-party packages are required. Python 3.9+.
"""

from __future__ import annotations

import csv
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "source" / "Commercial_Portfolio_All_Entries.csv"
EXTENSIONS = ROOT / "data" / "extensions"
MASTER = ROOT / "master"
LEGACY_CATALOG = ROOT / "catalog"
DATA = ROOT / "data"
REGISTRY = ROOT / "registry" / "built-products.csv"

REPO = "jayprophit/passive-incomes"
REPO_URL = f"https://github.com/{REPO}"

TRACKING_COLUMNS = [
    "Build status",
    "Repository built",
    "Artifact or app URL",
    "Built by",
    "Built at",
    "Build notes",
]

EXPORT_COLUMNS = TRACKING_COLUMNS + ["Product folder"]

REGISTRY_COLUMNS = [
    "Item ID",
    "Opportunity",
    "Division",
    "Subject",
    "Build status",
    "Repository URL",
    "Artifact or app URL",
    "Built by",
    "Built at",
    "Notes",
]

DEFAULT_STATUS = "idea"
BUILD_STATUSES = {"idea", "spec", "building", "prototype", "beta", "built",
                  "released", "blocked", "archived"}

# Divisions are presented in the order recorded in the master portfolio
# (Division rows, Order 875-888). Any division found only in opportunity rows
# is appended alphabetically.
DIVISION_ORDER = [
    "Digital products",
    "Software",
    "Artificial intelligence",
    "Scientific intelligence",
    "Engineering",
    "Sustainability",
    "Creative technology",
    "Education",
    "Business technology",
    "Infrastructure",
    "Gaming",
    "Commerce",
    "Research and development",
    "Intellectual property",
]

PHASE_ORDER = [
    "W1 Digital products",
    "W2 Paid services",
    "W3 Standalone software",
    "W4 Scalable platforms",
    "W5 Major ecosystems",
]

PHASE_LABELS = {
    "W1": "W1 — Digital products (1–14 days)",
    "W2": "W2 — Paid services (advertise within 1–7 days)",
    "W3": "W3 — Standalone software (1–12 weeks)",
    "W4": "W4 — Scalable platforms (1–12 months)",
    "W5": "W5 — Major ecosystems (6 months to multi-year R&D)",
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def slugify(value: str) -> str:
    """Lower-case, ASCII, hyphen-separated slug."""
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = value.replace("&", " and ")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def product_folder(row) -> str:
    """Folder name for one product: op-001-timesheet-and-pay-tracker."""
    item_id = row["Opportunity ID or reference"].strip().lower()
    return f"{item_id}-{slugify(row['Entry / product / service'].strip())}"


def product_folder_path(row) -> str:
    """Repo-relative link to the product's README.md."""
    division_slug = slugify(row["Division / field"].strip())
    subject_slug = slugify(row["Market segment"].strip())
    return f"master/{division_slug}/{subject_slug}/{product_folder(row)}/README.md"


def export_row(r, tracking_row) -> dict:
    """One catalogue row with build-tracking columns and product folder path."""
    out = dict(r)
    out.update(
        {
            "Build status": tracking_row.get("Build status", DEFAULT_STATUS),
            "Repository built": tracking_row.get("Repository URL", ""),
            "Artifact or app URL": tracking_row.get("Artifact or app URL", ""),
            "Built by": tracking_row.get("Built by", ""),
            "Built at": tracking_row.get("Built at", ""),
            "Build notes": tracking_row.get("Notes", ""),
            "Product folder": product_folder_path(r),
        }
    )
    return out


def esc(value) -> str:
    """Escape text for a Markdown table cell."""
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def dash(value) -> str:
    """Return an em dash for empty values."""
    text = "" if value is None else str(value).strip()
    return text if text else "—"


def indent_block(value: str, prefix: str = "> ") -> str:
    text = (value or "").strip()
    if not text:
        return f"{prefix}—"
    return "\n".join(prefix + line for line in text.splitlines())


def phase_short(phase: str) -> str:
    phase = (phase or "").strip()
    return phase.split()[0] if phase else "—"


def wave_of(row) -> str:
    return phase_short(row.get("Launch phase", ""))


def price_value(text: str):
    text = (text or "").strip()
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    return int(number) if number.is_integer() else number


def price_range(row) -> str:
    """Human-readable proposed price, e.g. '£5–£20 per licence'."""
    low, high = row.get("Price low (£)", "").strip(), row.get("Price high (£)", "").strip()
    billing = row.get("Billing unit / model", "").strip()
    if low and high:
        amount = f"£{low}" if low == high else f"£{low}–£{high}"
    elif low:
        amount = f"£{low}+"
    elif high:
        amount = f"up to £{high}"
    else:
        amount = "—"
    if amount != "—" and billing:
        amount = f"{amount} {billing}"
    return amount


def price_bounds(rows):
    lows = [float(r["Price low (£)"]) for r in rows if r.get("Price low (£)", "").strip()]
    highs = [float(r["Price high (£)"]) for r in rows if r.get("Price high (£)", "").strip()]
    if not lows or not highs:
        return None
    return min(lows), max(highs)


def fmt_money(number) -> str:
    if number is None:
        return "—"
    return f"£{int(number):,}" if float(number).is_integer() else f"£{number:,.2f}"


def yaml_value(value) -> str:
    """Serialise a scalar for the small YAML front matter block."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(yaml_value(v) for v in value) + "]"
    return json.dumps(str(value), ensure_ascii=False)


def md_list(values) -> str:
    return ", ".join(f"`{v}`" for v in values) if values else "—"


# --------------------------------------------------------------------------
# Load source records
# --------------------------------------------------------------------------

def load_source():
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    # Preserve the imported snapshot. Add opportunities through append-only CSVs
    # with the same schema, permanent IDs, unique order and source entry IDs.
    seen_order = {int(r["Order"]) for r in rows}
    seen_source = {r["Source entry ID"].strip() for r in rows}
    for extension in sorted(EXTENSIONS.glob("*.csv")):
        with extension.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if list(reader.fieldnames or []) != fieldnames:
                raise SystemExit(f"Extension schema mismatch: {extension.name}")
            for row in reader:
                if row.get("Record type") != "Opportunity / component":
                    raise SystemExit(f"Only new opportunity records are allowed: {extension.name}")
                order = (row.get("Order") or "").strip()
                source_id = (row.get("Source entry ID") or "").strip()
                if not order.isdigit() or int(order) in seen_order or not source_id or source_id in seen_source:
                    raise SystemExit(f"Duplicate or invalid Order / Source entry ID: {extension.name}")
                seen_order.add(int(order))
                seen_source.add(source_id)
                rows.append(row)
    return fieldnames, rows


def build_registry(opps):
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if REGISTRY.exists():
        with REGISTRY.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                key = row.get("Item ID", "").strip()
                if not key or key in existing:
                    raise SystemExit(f"Blank or duplicate registry ID: {key!r}")
                status = (row.get("Build status") or DEFAULT_STATUS).strip()
                if status not in BUILD_STATUSES:
                    raise SystemExit(f"Invalid build status for {key}: {status}")
                existing[key] = row
    removed = set(existing) - {r["Opportunity ID or reference"].strip() for r in opps}
    if removed:
        raise SystemExit("Source omits registered IDs; preserve or explicitly migrate them: "
                         + ", ".join(sorted(removed)))

    out_rows = []
    for r in opps:
        item_id = r["Opportunity ID or reference"].strip()
        old = existing.get(item_id, {})
        out_rows.append(
            {
                "Item ID": item_id,
                "Opportunity": r["Entry / product / service"],
                "Division": r["Division / field"],
                "Subject": r["Market segment"],
                "Build status": (old.get("Build status") or DEFAULT_STATUS).strip() or DEFAULT_STATUS,
                "Repository URL": (old.get("Repository URL") or "").strip(),
                "Artifact or app URL": (old.get("Artifact or app URL") or "").strip(),
                "Built by": (old.get("Built by") or "").strip(),
                "Built at": (old.get("Built at") or "").strip(),
                "Notes": (old.get("Notes") or "").strip(),
            }
        )

    with REGISTRY.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REGISTRY_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)

    return {row["Item ID"]: row for row in out_rows}


# --------------------------------------------------------------------------
# Renderers
# --------------------------------------------------------------------------

def item_front_matter(r, tracking) -> str:
    evidence = [part.strip() for part in r.get("Sector evidence IDs", "").split(";") if part.strip()]
    fields = [
        ("id", r["Opportunity ID or reference"].strip()),
        ("title", r["Entry / product / service"].strip()),
        ("record_type", r["Record type"].strip()),
        ("division", r["Division / field"].strip()),
        ("division_slug", slugify(r["Division / field"])),
        ("subject", r["Market segment"].strip()),
        ("subject_slug", slugify(r["Market segment"])),
        ("price_low", price_value(r.get("Price low (£)", ""))),
        ("price_high", price_value(r.get("Price high (£)", ""))),
        ("currency", "GBP"),
        ("billing_model", r.get("Billing unit / model", "").strip() or None),
        ("launch_phase", r.get("Launch phase", "").strip() or None),
        ("launch_wave", wave_of(r) if wave_of(r) != "—" else None),
        ("development_estimate", r.get("Development estimate", "").strip() or None),
        ("launch_estimate", r.get("Launch estimate", "").strip() or None),
        ("adoption_after_launch", r.get("Adoption scenario after launch", "").strip() or None),
        ("origin", r.get("Origin / canonical owner", "").strip() or None),
        ("commercial_status", r.get("Commercial status", "").strip() or None),
        ("readiness_evidence", r.get("Readiness / evidence", "").strip() or None),
        ("target_customers", r.get("Target customers", "").strip() or None),
        ("market_segment", r.get("Market segment", "").strip() or None),
        ("first_revenue_route", r.get("First revenue route", "").strip() or None),
        ("market_sizing_status", r.get("Market sizing input status", "").strip() or None),
        ("sector_evidence_ids", evidence),
        ("source_entry_id", r.get("Source entry ID", "").strip() or None),
        ("provenance", r.get("Original discussion / provenance", "").strip() or None),
        ("trace_resolution", r.get("Trace resolution", "").strip() or None),
        ("product_folder", f"master/{slugify(r['Division / field'])}/{slugify(r['Market segment'])}/{product_folder(r)}/"),
        ("build_status", (tracking.get("Build status") or DEFAULT_STATUS).strip()),
        ("repository_built", (tracking.get("Repository URL") or "").strip() or None),
        ("artifact_url", (tracking.get("Artifact or app URL") or "").strip() or None),
        ("built_by", (tracking.get("Built by") or "").strip() or None),
        ("built_at", (tracking.get("Built at") or "").strip() or None),
        ("build_notes", (tracking.get("Notes") or "").strip() or None),
    ]
    lines = ["---"]
    for key, value in fields:
        lines.append(f"{key}: {yaml_value(value)}")
    lines.append("---")
    return "\n".join(lines)


def load_prototype_briefs(ids, path=REGISTRY.parent/"prototype-briefs.csv",
                          offers_path=ROOT/"commercial/offer-candidates.csv"):
    """Opt-in current notes. Never assign into the source, build register or CSV exports."""
    if not path.is_file():
        return {}
    with offers_path.open(encoding="utf-8", newline="") as f:
        offers = {row["offer_id"]:row for row in csv.DictReader(f)}
    briefs = {}
    fields = ["Item ID","Audience","Workflow","Limit","Trial","Check","Offer ID"]
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise SystemExit("Unexpected prototype brief columns")
        for row in reader:
            oid = row["Item ID"]
            if (oid not in ids or oid in briefs or None in row or
                    any(not value or not value.strip() for value in row.values())):
                raise SystemExit(f"Invalid or duplicate prototype brief for {oid}")
            offer = offers.get(row["Offer ID"])
            if not offer or oid not in offer["opportunity_ids"].split(";"):
                raise SystemExit(f"Offer does not include {oid}")
            briefs[oid] = {**row,"Offer":offer}
    return briefs


def render_prototype(r, tracking, brief):
    oid = r["Opportunity ID or reference"]
    offer = brief["Offer"]
    current = {**r, "Commercial status":offer["status"],
               "Readiness / evidence":tracking["Notes"], "Target customers":brief["Audience"],
               "First revenue route":offer["offer_name"]}
    # Keep estimates available in the original CSV without showing them as live prices.
    for key in ("Price low (£)", "Price high (£)", "Billing unit / model", "Development estimate",
                "Launch estimate", "Adoption scenario after launch"):
        current[key] = ""
    low, high = offer["price_low_gbp"], offer["price_high_gbp"]
    price = f"£{low}" if low == high else f"£{low}–£{high}"
    body = f"""# {oid} — {r['Entry / product / service']}

[← {r['Market segment']}](../README.md) · [Master index](../../../README.md)

**{tracking['Build status'].capitalize()} · {tracking['Built at']}** · [Open the guide and worksheet](../../../../products/{oid}/README.md) · [View package]({tracking['Artifact or app URL']})

## {brief['Audience']}

{brief['Workflow']}

{brief['Limit']}

## Try it with fictional data

{brief['Trial']}

{brief['Check']}

## Commercial proposal

**{offer['offer_name']}** · {price} {offer['billing_basis'].replace('_',' ')} to test · [{offer['offer_id']}](../../../../commercial/offer-candidates.csv)

{offer['proposed_paid_value']}

{offer['required_next_evidence']}

## Build and provenance

{tracking['Notes']}

[Build register](../../../../registry/built-products.csv) · [Source entry {r['Source entry ID']}](../../../../data/passive-incomes-catalog.csv) · [Trial notes](../../../../registry/prototype-briefs.csv)

The catalogue CSV preserves the original price estimates and planning status alongside the current build columns. Demand and the proposed service price still need testing.
"""
    return item_front_matter(current, tracking) + "\n\n" + body


def render_item(r, tracking, brief=None) -> str:
    if brief and tracking["Build status"] == "prototype" and brief["Offer"]["status"] == "proposal_only":
        return render_prototype(r, tracking, brief)
    item_id = r["Opportunity ID or reference"].strip()
    title = r["Entry / product / service"].strip()
    division = r["Division / field"].strip()
    subject = r["Market segment"].strip()
    division_slug = slugify(division)
    subject_slug = slugify(subject)
    phase = r.get("Launch phase", "").strip()
    wave = wave_of(r)
    repo_url = (tracking.get("Repository URL") or "").strip()
    artifact = (tracking.get("Artifact or app URL") or "").strip()
    built_by = (tracking.get("Built by") or "").strip()
    built_at = (tracking.get("Built at") or "").strip()
    notes = (tracking.get("Notes") or "").strip()
    status = (tracking.get("Build status") or DEFAULT_STATUS).strip()

    evidence_ids = [part.strip() for part in r.get("Sector evidence IDs", "").split(";") if part.strip()]
    evidence_links = ", ".join(
        f"[{eid}](../../../../docs/market-evidence.md)" for eid in evidence_ids
    ) or "—"

    repo_display = f"<{repo_url}>" if repo_url else "_not yet built_"
    artifact_display = f"<{artifact}>" if artifact else "_none_"

    body = f"""# {item_id} — {title}

[← {esc(subject)}](../README.md) · [← {esc(division)}](../../README.md) · [Master index](../../../README.md)

**Division:** {esc(division)} · **Subject:** {esc(subject)} · **Launch phase:** {esc(dash(phase))}

**Product folder:** `master/{division_slug}/{subject_slug}/{product_folder(r)}/`

## At a glance

| Field | Value |
|---|---|
| Opportunity ID | `{item_id}` |
| Proposed price | {esc(price_range(r))} |
| Billing model | {esc(dash(r.get("Billing unit / model")))} |
| Development estimate | {esc(dash(r.get("Development estimate")))} |
| Launch estimate | {esc(dash(r.get("Launch estimate")))} |
| Adoption horizon after launch | {esc(dash(r.get("Adoption scenario after launch")))} |
| Launch phase | {esc(dash(phase))} |
| Origin / canonical owner | {esc(dash(r.get("Origin / canonical owner")))} |
| Commercial status | {esc(dash(r.get("Commercial status")))} |
| Readiness / evidence | {esc(dash(r.get("Readiness / evidence")))} |
| First revenue route | {esc(dash(r.get("First revenue route")))} |

## Market opportunity

- **Target customers:** {dash(r.get("Target customers"))}
- **Market segment:** {dash(subject)}
- **Opportunity scope:** {dash(r.get("Market opportunity / scope"))}
- **Sector evidence IDs:** {evidence_links}
- **Market capitalisation:** {dash(r.get("Market cap"))}
- **Product-specific market size:** {dash(r.get("Product-specific market size"))}
- **TAM / SAM / SOM (£/yr):** {dash(r.get("Scenario TAM (£/yr)"))} / {dash(r.get("Scenario SAM (£/yr)"))} / {dash(r.get("Scenario SOM (£/yr)"))} — *{dash(r.get("Market sizing input status"))}*

## Commercial assessment

**Pros / advantages**

{indent_block(r.get("Pros / advantages", ""))}

**Cons / risks**

{indent_block(r.get("Cons / risks", ""))}

**Competitive alternatives**

{indent_block(r.get("Competitive alternatives", ""))}

## Validation and next action

- **Market validation action:** {dash(r.get("Market validation action"))}
- **Next action:** {dash(r.get("Next action"))}
- **Release gate / requirements:** {dash(r.get("Release gate / requirements"))}

## Provenance

| Field | Value |
|---|---|
| Source entry | `{dash(r.get("Source entry ID"))}` |
| Original discussion / provenance | {esc(dash(r.get("Original discussion / provenance")))} |
| Trace resolution | {esc(dash(r.get("Trace resolution")))} |

## Build tracker

| Field | Value |
|---|---|
| Build status | `{esc(status)}` |
| Repository built | {repo_display} |
| Artifact / app URL | {artifact_display} |
| Built by | {esc(dash(built_by))} |
| Built at | {esc(dash(built_at))} |
| Notes | {esc(dash(notes))} |

**Is this built?** Add the repository URL (and optional app URL) to
[`registry/built-products.csv`](../../../../registry/built-products.csv) and open a pull request,
or use the *Register a built item* issue template. Re-running `scripts/build_catalog.py`
updates this page.

## Citation

If this item is not yet built, cite the Passive Incomes catalogue record:

> Powell, J. *Passive Incomes* (catalogue item {item_id}). {REPO_URL}

If you build it, replace that citation with the repository you created and record the URL above.
"""
    return item_front_matter(r, tracking) + "\n\n" + body


def render_subject_readme(division, subject, rows, division_slug, subject_slug, tracking, division_scope="") -> str:
    waves = Counter(wave_of(r) for r in rows)
    wave_text = ", ".join(f"{w}: {waves[w]}" for w in sorted(waves))
    bounds = price_bounds(rows)
    price_span = f"{fmt_money(bounds[0])}–{fmt_money(bounds[1])}" if bounds else "—"
    statuses = Counter((tracking[r["Opportunity ID or reference"].strip()].get("Build status") or DEFAULT_STATUS) for r in rows)
    status_text = ", ".join(f"`{k}`: {v}" for k, v in sorted(statuses.items()))

    lines = [
        f"# {subject} — {division}",
        "",
        f"[← Master index](../../README.md) · [← {division}](../README.md)",
        "",
        f"**Category:** [{division}](../README.md) · **Subject:** {subject}  ",
        f"**Items:** {len(rows)} · **Waves:** {wave_text} · **Price span:** {price_span}  ",
        f"**Build status:** {status_text}",
        "",
    ]
    if division_scope:
        lines += [f"> {division_scope}", ""]

    lines += [
        "## Opportunities in this subject",
        "",
        "| ID | Opportunity | Wave | Proposed price | Development | Launch | Build status | Built repo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        item_id = r["Opportunity ID or reference"].strip()
        t = tracking.get(item_id, {})
        repo_url = (t.get("Repository URL") or "").strip()
        built = f"[repository]({repo_url})" if repo_url else "—"
        lines.append(
            "| [{id}]({folder}/README.md) | {title} | {wave} | {price} | {dev} | {launch} | `{status}` | {built} |".format(
                id=item_id,
                folder=product_folder(r),
                title=esc(r["Entry / product / service"]),
                wave=esc(phase_short(r.get("Launch phase", ""))),
                price=esc(price_range(r)),
                dev=esc(dash(r.get("Development estimate"))),
                launch=esc(dash(r.get("Launch estimate"))),
                status=esc((t.get("Build status") or DEFAULT_STATUS).strip()),
                built=built,
            )
        )

    lines += [
        "",
        "## Files in this folder",
        "",
        "- `README.md` — this subject list and build tracker summary",
        "- `<product-folder>/README.md` — one folder per product; each product folder holds that item's detailed record (metadata, pricing, market thesis, risks, validation, citation) and can hold its own files once built",
        "- `entries.csv` — full tabular data for this subject, including build-tracking columns and product folder paths",
        "",
        "## Adding an item to this folder",
        "",
        f"Products live under the division **{division}** and subject **{subject}**, one folder each.",
        "If you build one, register the repository in [`registry/built-products.csv`](../../../registry/built-products.csv)",
        "so every generated page and CSV shows the link.",
        "",
    ]
    return "\n".join(lines)


def render_division_readme(division, scope, subjects, division_slug, tracking) -> str:
    rows = [r for rs in subjects.values() for r in rs]
    waves = Counter(wave_of(r) for r in rows)
    bounds = price_bounds(rows)
    price_span = f"{fmt_money(bounds[0])}–{fmt_money(bounds[1])}" if bounds else "—"
    statuses = Counter((tracking[r["Opportunity ID or reference"].strip()].get("Build status") or DEFAULT_STATUS) for r in rows)

    lines = [
        f"# {division}",
        "",
        "[← Master index](../README.md)",
        "",
    ]
    if scope:
        lines += [f"> {scope}", ""]

    lines += [
        "## Summary",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| Opportunities | {len(rows)} |",
        f"| Subjects | {len(subjects)} |",
        f"| Launch phases | {', '.join(f'{w} ({waves[w]})' for w in sorted(waves))} |",
        f"| Price span (listed prices) | {price_span} |",
        f"| Build status | {', '.join(f'`{k}` ({v})' for k, v in sorted(statuses.items()))} |",
        "",
        "## Subjects in this category",
        "",
        "| Subject | Items | Waves | Price span |",
        "|---|---|---|---|",
    ]
    for subject in sorted(subjects, key=lambda s: (-len(subjects[s]), s)):
        srows = subjects[subject]
        swaves = Counter(wave_of(r) for r in srows)
        sb = price_bounds(srows)
        sspan = f"{fmt_money(sb[0])}–{fmt_money(sb[1])}" if sb else "—"
        lines.append(
            f"| [{esc(subject)}]({slugify(subject)}/README.md) | {len(srows)} | "
            + ", ".join(f"{w} ({swaves[w]})" for w in sorted(swaves))
            + f" | {sspan} |"
        )

    lines += [
        "",
        "## All opportunities in this category",
        "",
        "| ID | Opportunity | Subject | Wave | Proposed price | Build status |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        item_id = r["Opportunity ID or reference"].strip()
        subject = r["Market segment"].strip()
        t = tracking.get(item_id, {})
        lines.append(
            "| [{id}]({subj}/{folder}/README.md) | {title} | {subject} | {wave} | {price} | `{status}` |".format(
                id=item_id,
                subj=slugify(subject),
                folder=product_folder(r),
                title=esc(r["Entry / product / service"]),
                subject=esc(subject),
                wave=esc(phase_short(r.get("Launch phase", ""))),
                price=esc(price_range(r)),
                status=esc((t.get("Build status") or DEFAULT_STATUS).strip()),
            )
        )

    lines.append("")
    return "\n".join(lines)


def render_catalog_index(divisions, tracked_opps) -> str:
    all_subjects = {subject for _, _, subjects, _ in divisions.values() for subject in subjects}
    lines = [
        "# Passive Incomes — Master Index",
        "",
        f"**{len(tracked_opps)} products · {len(divisions)} categories (divisions) · {len(all_subjects)} subjects (market segments)**",
        "",
        "Part of the [Passive Incomes](../README.md) public catalogue. This is the **master** folder:",
        "category folders → subject folders → one folder per product.",
        "Every product has a permanent opportunity ID. New opportunities receive new IDs.",
        "",
        "```text",
        "master/",
        "  README.md                              this index",
        "  <category>/",
        "    README.md                            category overview",
        "    <subject>/",
        "      README.md                          subject list and build tracker",
        "      entries.csv                        full data for this subject",
        "      <product-folder>/                  one folder per product",
        "        README.md                        full product record",
        "```",
        "",
        "## Categories and subjects",
        "",
        "| # | Category | Scope | Subjects (products) | Products |",
        "|---|---|---|---|---|",
    ]
    for index, (division, (scope, division_slug, subjects, rows)) in enumerate(divisions.items(), start=1):
        subject_links = ", ".join(
            f"[{esc(s)}]({division_slug}/{slugify(s)}/README.md) ({len(subjects[s])})"
            for s in sorted(subjects, key=lambda x: (-len(subjects[x]), x))
        )
        lines.append(
            f"| {index} | [{esc(division)}]({division_slug}/README.md) | {esc(scope or '—')} | {subject_links} | {len(rows)} |"
        )

    lines += [
        "",
        "## Subjects (market segments) across all categories",
        "",
        "| Subject | Products | Categories |",
        "|---|---|---|",
    ]
    subject_totals = Counter()
    subject_divisions = defaultdict(set)
    for division, (_, _, subjects, _) in divisions.items():
        for s, srows in subjects.items():
            subject_totals[s] += len(srows)
            subject_divisions[s].add(division)
    for s, count in subject_totals.most_common():
        lines.append(f"| {esc(s)} | {count} | {', '.join(esc(d) for d in sorted(subject_divisions[s]))} |")

    lines += [
        "",
        "## Launch waves",
        "",
        "| Wave | Meaning | Guide | Products |",
        "|---|---|---|---|",
    ]
    wave_defs = [
        ("W1", "Digital products", "Reusable digital assets; 1–14 days (editorial review excepted)"),
        ("W2", "Paid services", "Advertise in 1–7 days; deliver to agreed scope"),
        ("W3", "Standalone software", "Micro-SaaS, apps, plugins and developer tools; 1–12 weeks"),
        ("W4", "Scalable platforms", "Platform businesses; 1–12 months"),
        ("W5", "Major ecosystems", "Strategic technology and R&D; 6 months to multi-year"),
    ]
    wave_counts = Counter(wave_of(r) for r in tracked_opps)
    for w, label, meaning in wave_defs:
        lines.append(f"| {w} | {label} | {meaning} | {wave_counts.get(w, 0)} |")

    lines += [
        "",
        "## How to read the tree",
        "",
        "```",
        "master/<category>/<subject>/<product-folder>/README.md   full record and build tracker for one product",
        "master/<category>/<subject>/README.md                   list of products in that subject",
        "master/<category>/<subject>/entries.csv                 the same products as tabular data",
        "master/<category>/README.md                             category overview and all products",
        "master/README.md                                        this master index",
        "```",
        "",
        "A product folder is named `<op-id>-<product-slug>` (for example `op-001-timesheet-and-pay-tracker`).",
        "Each one contains a generated catalogue record. Store local builds under `products/<OP-ID>/`,",
        "or cite an existing repository and its actual artifact in the build register.",
        "",
        "## Build tracking",
        "",
        "The source register records what the portfolio *could* earn. It does not mark anything as built.",
        "Each product therefore carries build tracking fields:",
        "",
        "- `Build status` — `idea` → `spec` → `building` → `prototype` → `beta` → `built` → `released`, or `blocked` / `archived`",
        "- `Repository built` — URL of the repository that implements the product",
        "- `Artifact / app URL` — URL of the working product or download, if any",
        "",
        "Edit [`registry/built-products.csv`](../registry/built-products.csv) and run",
        "`python3 scripts/build_catalog.py` (or open a *Register a built item* issue).",
        "See the [live build dashboard](../registry/BUILD_STATUS.md) and [stored product library](../products/README.md).",
        "",
        "## Other registers",
        "",
        "- [`data/passive-incomes-catalog.csv`](../data/passive-incomes-catalog.csv) — all current products with tracking columns and product folder paths",
        "- [`data/source/Commercial_Portfolio_All_Entries.csv`](../data/source/Commercial_Portfolio_All_Entries.csv) — source register",
        "- [`docs/revenue-models.md`](../docs/revenue-models.md) — 21 revenue models",
        "- [`docs/repository-lineage.md`](../docs/repository-lineage.md) — 33 repositories and businesses",
        "- [`docs/market-evidence.md`](../docs/market-evidence.md) — 16 sourced sector indicators",
        "",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Main build
# --------------------------------------------------------------------------

def check_generated_paths(opps):
    """Never erase a product directory on a rename or taxonomy migration."""
    desired = {r["Opportunity ID or reference"].strip().lower():
               ROOT / product_folder_path(r) for r in opps}
    if MASTER.exists():
        for existing in MASTER.rglob("README.md"):
            match = re.match(r"^(op-\d{3,})-", existing.parent.name)
            if match and desired.get(match.group(1)) != existing:
                raise SystemExit(f"Catalogue path migration required: {existing.relative_to(ROOT)}. "
                                 "Move the record explicitly; no files were deleted.")


def write_build_dashboard(opps, tracking):
    statuses = Counter(t["Build status"] for t in tracking.values())
    status_order = ["idea", "spec", "building", "prototype", "beta", "built",
                    "released", "blocked", "archived"]
    lines = ["# Live build status", "", f"**{len(opps)} registered opportunities**",
             "", "A prototype is locally tested; it is not a qualified release or a sale.",
             "", "[Build queue](BUILD_QUEUE.md) · [Product library](../products/README.md) · [Architecture](../docs/architecture.md)",
             "", "| Build status | Count |", "|---|---:|"]
    lines.extend(f"| {s} | {statuses[s]} |" for s in status_order)
    lines.extend(["", "## Tracked work and artifacts", "",
                  "| Opportunity | Status | Implementation | Artifact | Evidence / next gate |",
                  "|---|---|---|---|---|"])
    for r in opps:
        key = r["Opportunity ID or reference"].strip()
        t = tracking[key]
        if t["Build status"] == "idea" and not t["Repository URL"] and not t["Artifact or app URL"]:
            continue
        impl = f"[Repository]({t['Repository URL']})" if t["Repository URL"] else "—"
        artifact = f"[Artifact]({t['Artifact or app URL']})" if t["Artifact or app URL"] else "—"
        lines.append(f"| [{key}](../{product_folder_path(r)}) {esc(r['Entry / product / service'])} | "
                     f"{t['Build status']} | {impl} | {artifact} | {esc(t['Notes'])} |")
    lines.extend(["", "The editable source is [built-products.csv](built-products.csv).", ""])
    (REGISTRY.parent / "BUILD_STATUS.md").write_text("\n".join(lines), encoding="utf-8")

def write_build_queue(opps, tracking):
    """Generated operational queue: original wave and source order, not sales forecasts."""
    stages = {"idea", "spec", "building", "blocked", "prototype", "beta", "built"}
    queue = sorted((r for r in opps if tracking[r["Opportunity ID or reference"]]["Build status"] in stages),
                   key=lambda r: (wave_of(r), int(r["Order"])))
    fields = ["Item ID", "Opportunity", "Wave", "Build status", "Work route",
              "Proposed price low (£)", "Proposed price high (£)", "Billing model",
              "Development estimate", "Launch estimate", "Next action", "Release gate",
              "Origin / canonical owner", "Catalogue record"]
    result = []
    for r in queue:
        oid = r["Opportunity ID or reference"]
        status = tracking[oid]["Build status"]
        route = ("Qualify existing prototype" if status in {"prototype", "beta", "built"} else
                 "Resolve blocker" if status == "blocked" else
                 "Audit existing asset" if r["Commercial status"] == "Audit required" else "Specify / build")
        result.append(dict(zip(fields, [oid, r["Entry / product / service"], wave_of(r), status, route,
                   r["Price low (£)"], r["Price high (£)"], r["Billing unit / model"],
                   r["Development estimate"], r["Launch estimate"],
                   tracking[oid]["Notes"] if status in {"prototype", "beta", "built", "blocked"} else r["Next action"],
                   r["Release gate / requirements"], r["Origin / canonical owner"], product_folder_path(r)])))
    with (REGISTRY.parent / "build-queue.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result)
    lines = ["# Build queue", "", f"**{len(result)} open opportunities** in [the full queue](build-queue.csv).",
             "", "Ordered by original launch wave and source order. Price and time ranges are source estimates, not validated demand.",
             "", "## Qualify prototypes and pilots first", "",
             "| ID | Product | Stage | Next gate |", "|---|---|---|---|"]
    for r in result:
        if r["Build status"] in {"prototype", "beta", "built"}:
            lines.append(f"| [{r['Item ID']}](../{r['Catalogue record']}) | {esc(r['Opportunity'])} | {r['Build status']} | {esc(r['Next action'])} |")
    lines += ["", "## First 25 unqualified opportunities", "", "| ID | Product | Wave | Route | Price range (£) | Launch estimate |",
              "|---|---|---|---|---|---|"]
    for r in [x for x in result if x["Build status"] not in {"prototype", "beta", "built"}][:25]:
        price = "—" if not r["Proposed price low (£)"] else f"{r['Proposed price low (£)']}–{r['Proposed price high (£)']}"
        lines.append(f"| [{r['Item ID']}](../{r['Catalogue record']}) | {esc(r['Opportunity'])} | {r['Wave']} | {r['Work route']} | {price} | {esc(r['Launch estimate'])} |")
    (REGISTRY.parent / "BUILD_QUEUE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    fieldnames, rows = load_source()
    opps = sorted(
        [r for r in rows if r.get("Record type") == "Opportunity / component"],
        key=lambda r: int(r["Order"]),
    )
    if not opps:
        raise SystemExit("No opportunity records found; refusing empty catalogue")

    # Sanity: IDs unique, categories/subjects present
    ids = [r["Opportunity ID or reference"].strip() for r in opps]
    if len(set(ids)) != len(ids):
        raise SystemExit("Duplicate opportunity IDs found in source")
    if any(not re.fullmatch(r"OP-\d{3,}", item_id) for item_id in ids):
        raise SystemExit("Opportunity IDs must use the permanent OP-NNN format")
    for r in opps:
        if not r["Division / field"].strip() or not r["Market segment"].strip():
            raise SystemExit(f"Missing division/subject on {r['Opportunity ID or reference']}")
        if not all(slugify(r[field].strip()) for field in
                   ("Division / field", "Market segment", "Entry / product / service")):
            raise SystemExit(f"Empty generated path component for {r['Opportunity ID or reference']}")
    check_generated_paths(opps)

    briefs = load_prototype_briefs(set(ids))
    tracking = build_registry(opps)
    for skipped in [r for r in rows if r.get("Record type") == "Opportunity / component" and r["Opportunity ID or reference"].strip() not in tracking]:
        raise SystemExit(f"Registry missing {skipped['Opportunity ID or reference']}")

    # Division scopes from Division context rows
    division_scopes = {}
    for r in rows:
        if r.get("Record type") == "Division":
            division_scopes[r["Entry / product / service"].strip()] = r.get("Market opportunity / scope", "").strip() or r.get("Division / field", "").strip()

    # Order divisions
    present = list(dict.fromkeys([r["Division / field"].strip() for r in opps]))
    order = [d for d in DIVISION_ORDER if d in present] + sorted(d for d in present if d not in DIVISION_ORDER)
    division_data = {}
    for division in order:
        responsibilities = [r for r in opps if r["Division / field"].strip() == division]
        subjects = defaultdict(list)
        for r in responsibilities:
            subjects[r["Market segment"].strip()].append(r)
        # Order subjects by item count descending, then alphabetically
        ordered_subjects = dict(sorted(subjects.items(), key=lambda kv: (-len(kv[1]), kv[0])))
        division_data[division] = (division_scopes.get(division, ""), slugify(division), ordered_subjects, responsibilities)

    # Update only generated files. Preserve hand-authored assets and legacy folders.
    MASTER.mkdir(parents=True, exist_ok=True)

    for division, (scope, division_slug, subjects, responsibilities) in division_data.items():
        ddir = MASTER / division_slug
        ddir.mkdir(parents=True, exist_ok=True)
        for subject, subject_rows in subjects.items():
            subject_slug = slugify(subject)
            sdir = ddir / subject_slug
            sdir.mkdir(parents=True, exist_ok=True)
            for r in subject_rows:
                item_id = r["Opportunity ID or reference"].strip()
                pdir = sdir / product_folder(r)
                pdir.mkdir(parents=True, exist_ok=True)
                (pdir / "README.md").write_text(render_item(r, tracking[item_id], briefs.get(item_id)), encoding="utf-8")
            (sdir / "README.md").write_text(
                render_subject_readme(division, subject, subject_rows, division_slug, subject_slug, tracking, scope),
                encoding="utf-8",
            )
            with (sdir / "entries.csv").open("w", encoding="utf-8", newline="") as handle:
                cols = fieldnames + EXPORT_COLUMNS
                writer = csv.DictWriter(handle, fieldnames=cols)
                writer.writeheader()
                for r in subject_rows:
                    item_id = r["Opportunity ID or reference"].strip()
                    writer.writerow(export_row(r, tracking[item_id]))
        (ddir / "README.md").write_text(
            render_division_readme(division, scope, subjects, division_slug, tracking), encoding="utf-8"
        )

    (MASTER / "README.md").write_text(render_catalog_index(division_data, opps), encoding="utf-8")

    # Combined catalogue CSV
    with (DATA / "passive-incomes-catalog.csv").open("w", encoding="utf-8", newline="") as handle:
        cols = fieldnames + EXPORT_COLUMNS
        writer = csv.DictWriter(handle, fieldnames=cols)
        writer.writeheader()
        for r in opps:
            item_id = r["Opportunity ID or reference"].strip()
            writer.writerow(export_row(r, tracking[item_id]))

    # Divisions CSV
    with (DATA / "divisions.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["division_order", "division", "slug", "scope", "opportunities", "subjects", "launch_waves"])
        for index, (division, (scope, division_slug, subjects, responsibilities)) in enumerate(division_data.items(), start=1):
            waves = Counter(wave_of(r) for r in responsibilities)
            writer.writerow(
                [
                    index,
                    division,
                    division_slug,
                    scope,
                    len(responsibilities),
                    "; ".join(subjects.keys()),
                    "; ".join(f"{w}: {waves[w]}" for w in sorted(waves)),
                ]
            )

    # Subjects CSV
    subject_totals = Counter()
    subject_divisions = defaultdict(Counter)
    for division, (_, _, subjects, _) in division_data.items():
        for subject, srows in subjects.items():
            subject_totals[subject] += len(srows)
            subject_divisions[subject][division] += len(srows)
    with (DATA / "subjects.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["subject", "slug", "opportunities", "division_breakdown"])
        for subject, count in subject_totals.most_common():
            breakdown = "; ".join(f"{d}: {n}" for d, n in subject_divisions[subject].most_common())
            writer.writerow([subject, slugify(subject), count, breakdown])

    print(f"Built master catalogue: {len(opps)} products, {len(division_data)} categories")
    for division, (_, _, subjects, responsibilities) in division_data.items():
        print(f"  {division}: {len(responsibilities)} items, {len(subjects)} subjects")
    print(f"Registry: {REGISTRY}")
    write_build_dashboard(opps, tracking)
    write_build_queue(opps, tracking)


if __name__ == "__main__":
    main()

