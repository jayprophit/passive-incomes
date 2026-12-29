# Add new opportunities here

The original 921-row [source snapshot](../source/Commercial_Portfolio_All_Entries.csv) is immutable. New opportunities go into dated CSVs in this directory, using the exact original 35-column header. Each added row must be an `Opportunity / component`, with a new permanent OP-NNN ID, a unique Order and a unique Source entry ID, plus division, market segment and provenance.

Start with the next unused ID (OP-743 at the initial baseline), not a renamed or recycled ID. Record an existing capability as a linked implementation rather than a duplicate product where applicable. Do not put private customer information, credentials or proprietary licensed material into this public repository.

Run `python3 scripts/build_catalog.py` and `python3 scripts/verify_portfolio.py` from the repository root. The catalogue, registry and queue are regenerated together. Amendments to existing opportunity descriptions require an explicit, provenance-preserving migration; this append-only interface does not silently override the source.
