# Live-signal pipeline (scaffold)

This is a **local, offline-by-default** pipeline for tracking signals that may affect opportunity scores (fee changes, policy updates, API changes, marketplace status, evidence checks). It does **not** scrape platforms or make network calls. Feed it JSON you are authorised to collect (official APIs/RSS/manual snapshots).

## Why
Static spreadsheets go stale. This scaffold separates:
1. **Source registry** (`sources.example.json`) — which source, URL, method, allowed use, check cadence.
2. **Signal snapshot input** — JSON list of observed facts with dates and source URLs.
3. **Outputs** — `data/live-signals/latest.csv` and append-only `data/live-signals/snapshots.jsonl`.
4. **Review** — humans decide score changes; the script never auto-promotes status or invents values.

## Run the local demo

```sh
python3 scripts/live_signal_pipeline.py --input commercial/live-data/fixtures/sample-signals.json --out data/live-signals
```

No dependencies; Python standard library only. The fixture contains **sample/demo facts only** and must not be treated as real market data.

## Input schema

```json
{
  "captured_at": "2026-12-29",
  "signals": [
    {
      "opportunity_id": "OP-819",
      "source_name": "Official pricing page (example)",
      "source_url": "https://example.invalid/pricing",
      "signal_type": "pricing_change",
      "observed_value": "Demo text",
      "observed_at": "2026-12-29",
      "confidence": "sample",
      "notes": "Replace with authorised observation"
    }
  ]
}
```

## Production steps (not enabled here)
- Add an allow-listed fetcher per source using official APIs/RSS and respect robots/terms/rate limits.
- Store raw snapshots and hashes; send only changed signals to review.
- Run on a schedule (cron/GitHub Actions) with failure alerts and cost caps.
- Never auto-change build status; require human approval and evidence links.
