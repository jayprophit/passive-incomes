# Protocol build modes: nostr, blockchain, both, other

Every prototype with a registered artifact can be **compiled** with one of four protocol overlays:

| Mode | What is injected | Default state |
|---|---|---|
| `nostr` | `_protocol/nostr/config.example.json` + `nostr-adapter.js` | Disabled/read-only; NIP-07 or external signer only at runtime; no keys embedded; no automatic publish or payments |
| `blockchain` | `_protocol/blockchain/config.example.json` + `blockchain-adapter.js` | Disabled/read-only EVM config; RPC URL from env; optional user-approved EIP-1193 wallet; transactions disabled |
| `both` | Combined config plus both adapters | Each adapter enabled independently by user/integrator at runtime |
| `other` | `_protocol/other/config.example.json` + inert hook adapter | Custom REST/WebSocket/local contract; credentials from runtime secret store; writes disabled |

## Compile commands

```sh
# One product in one mode
python3 scripts/compile_build.py --op OP-816 --mode both --out build-out

# One product in every mode
python3 scripts/compile_build.py --op OP-819 --mode all --out build-out

# All prototypes in every mode (updates products/evidence/protocol-build-matrix.json)
python3 scripts/compile_build.py --all --mode all --out build-out
```

Compiled output is written to `build-out/<mode>/<OP>_<mode>.zip` and is **not committed** (generated). The compiler:

- works with both ZIP artifacts and non-ZIP artifacts (e.g. XLSX is wrapped under `payload/`);
- injects `_protocol/` files and a `PROTOCOL_BUILD.json` manifest containing source SHA-256 and mode;
- validates ZIP integrity and JSON after compilation;
- scans text files for embedded private-key patterns and fails if found;
- records per-product SHA-256, size and member count in `products/evidence/protocol-build-matrix.json`. See also [`protocol-security-review.md`](protocol-security-review.md) for outstanding runtime/audit gates.

**Status:** structural compile checks pass for all 138 prototypes × 4 modes (552 compiled builds). Adapters are templates and have **not** been security-audited. No live network calls, transactions, signing, publishing or payments occur automatically.

## Security and scope boundaries

- No `nsec`, private key, mnemonic/seed phrase or API secret is included in source, config or compiled output.
- Wallets/signers must be supplied by the user at runtime.
- Integrators must add audited protocol logic, explicit user confirmation, rate limits and legal/privacy review before enabling any write/payment action.
- Blockchain/crypto features are not financial advice; see [`docs/blockchain-crypto-fiat-monetisation.md`](blockchain-crypto-fiat-monetisation.md).
- Profile definitions live in [`build-system/protocol-profiles.json`](../build-system/protocol-profiles.json).

## Verify the matrix

```sh
python3 - <<'PY'
import json
m=json.load(open('products/evidence/protocol-build-matrix.json'))
print(m['summary'])
assert m['summary']['failed']==0
assert set(m['products']['OP-816'])=={'nostr','blockchain','both','other'}
print('protocol build matrix PASS')
PY
```
