# OP-471 — Waveform display utility

**Build stage: prototype · original artifact**

Responsive local-first WAV analysis app with real HTTP API, PCM16 analysis, SQLite reports and CSV export.

[Original artifact](OP-471_Waveform_Workbench.zip)

## First use

Run python3 server.py (Windows: py -3 server.py) and open http://127.0.0.1:8080. Upload an eligible WAV and inspect or export the report. Run python3 test_server.py to verify.

Eight synthetic real HTTP tests exercise measurement, persistence, duplicate prevention, CSV, deletion and input/loopback/origin validation; no raw audio kept in database. Single local user; browser, remote deployment and other OS/device qualification outstanding.

## Evidence and boundaries

Eight synthetic real HTTP tests exercise measurement, persistence, duplicate prevention, CSV, deletion and input/loopback/origin validation; no raw audio kept in database. Single local user; browser, remote deployment and other OS/device qualification outstanding. Product-specific rights, customer and commercial-delivery qualification outstanding.

Original SHA-256: `2d0e904546b48a8aa17aeac846498188eb76b583c9be067d9ab5440bc5474190`

[Artifact manifest](../evidence/batch-design014-manifest.json) · [Recorded tests](../evidence/batch-design014-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
