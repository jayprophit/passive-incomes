#!/usr/bin/env python3
"""Offline live-signal scaffold: validates authorised JSON snapshots and writes CSV/JSONL outputs. No network access."""
from __future__ import annotations
import argparse, csv, hashlib, json, sys
from pathlib import Path

FIELDS = ["captured_at", "opportunity_id", "source_name", "source_url", "signal_type", "observed_value", "observed_at", "confidence", "notes"]
VALID_TYPES = {"pricing_change", "policy_change", "api_policy", "regulatory", "status", "customer_evidence", "other"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="data/live-signals")
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("signals"), list):
        sys.exit("input must be a JSON object with a signals list")
    captured = str(data.get("captured_at", "")).strip()
    rows = []
    for i, s in enumerate(data["signals"]):
        if not isinstance(s, dict): sys.exit(f"signal {i} is not an object")
        oid = str(s.get("opportunity_id", ""))
        if not oid.startswith("OP-"): sys.exit(f"signal {i}: invalid opportunity_id")
        st = str(s.get("signal_type", "other"))
        if st not in VALID_TYPES: sys.exit(f"signal {i}: invalid signal_type {st}")
        row = {k: str(s.get(k, "")) for k in FIELDS if k != "captured_at"}
        row["captured_at"] = captured or row.get("observed_at", "")
        rows.append(row)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with (out / "latest.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    with (out / "snapshots.jsonl").open("a", encoding="utf-8") as f:
        for r in rows:
            rec = {"snapshot_sha256": hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest(), **r}
            f.write(json.dumps(rec, sort_keys=True) + "\n")
    print(f"wrote {len(rows)} signals to {out / 'latest.csv'} and appended snapshots.jsonl (no network calls; human review required)")


if __name__ == "__main__":
    main()
