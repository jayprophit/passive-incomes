# Decentralised product manifest and optional Nostr adapter

**Status:** schema and generator scaffolding only. No private keys are stored, no events are signed or broadcast, no blockchain transaction is written, and no customer needs a wallet or cryptocurrency to buy ordinary products.

## Product root block
A product manifest is a canonical JSON document describing:
- `product_id` (permanent OP ID) and version
- root content hash and license
- nested components (artifact layers/files/dependencies) with SHA-256 and byte size
- evidence links (tests, qualification, manifests)
- optional seller/identity references (not private personal data)
- optional blockchain anchoring record (chain, transaction ID, block height, timestamp) recorded only after an authorised transaction exists
- optional Nostr event template (unsigned; kind 30078 addressable app data is a draft choice, not a claim of NIP compliance/broadcast)

## Files
- `product-manifest.schema.json` — Draft 2020-12 JSON schema.
- `nostr-event-template.json` — unsigned draft event template with empty signature and no private key.
- Generated manifests for OP-881 and OP-882 can be created with `scripts/build_product_manifest.py`.

## Boundaries
- Do not put private customer information, credentials, API keys, seed phrases or sensitive financial records in manifests or on public ledgers.
- Do not duplicate or replace the separate 3D+ Blockchain infrastructure; this is an optional adapter/provenance format.
- Signed releases require secure key management and independent review before implementation.
- Conventional storefronts, payments, databases and local operation remain the primary path.
