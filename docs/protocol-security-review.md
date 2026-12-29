# Protocol build modes — security and review checklist

**Scope:** compile-time overlays created by `scripts/compile_build.py` for **nostr**, **blockchain**, **both** and **other** modes. These are templates, not live integrations or audited cryptography.

## Compile invariants checked automatically
- Required adapter/config files exist for the selected mode.
- Compiled ZIP integrity passes; `PROTOCOL_BUILD.json` and `_protocol/README.md` exist.
- Text files are scanned for private-key/secret-like patterns; compilation fails if found.
- Matrix verifies every prototype in every mode: **138 prototypes × 4 modes = 552 PASS**.

## Runtime security review (manual, outstanding before any writes)
- [ ] Choose audited signer/wallet libraries; verify versions and supply chain.
- [ ] Verify NIP-07/relay permissions and user prompts; never request/export `nsec` or seed phrases.
- [ ] Verify chain ID, contract addresses, decimals, calldata and slippage before any transaction.
- [ ] Add explicit user confirmation, spend limits, simulation/allowance revocation and transaction receipts.
- [ ] Threat-model prompt injection, phishing, malicious RPC/relay, replay, reorg and key loss.
- [ ] Add browser/E2E tests with mock signers and testnets only.
- [ ] Independent security audit and legal/regulatory review before enabling writes/payments.
- [ ] Keep default `enabled_by_default: false`; reads only until reviewed.

**No item should be called audited, production-ready or safe merely because it compiles.**
