#!/usr/bin/env python3
"""Compile any product artifact with a protocol profile: nostr, blockchain, both or other.

Examples:
  python3 scripts/compile_build.py --op OP-816 --mode both --out build-out
  python3 scripts/compile_build.py --all --mode all --out build-out
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry" / "built-products.csv"
PROFILES = ROOT / "build-system" / "protocol-profiles.json"
EVIDENCE = ROOT / "products" / "evidence" / "protocol-build-matrix.json"
MODES = ["nostr", "blockchain", "both", "other"]
DATE = "2026-12-29"
FIXED_ZIP_TIME = (2026, 12, 29, 0, 0, 0)
BANNED = [re.compile(r"nsec1[0-9a-z]{20,}"), re.compile(r"xprv[0-9A-Za-z]{50,}"), re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")]

NOSTR_CONFIG = {
    "mode": "nostr",
    "enabled_by_default": False,
    "relays_example": ["wss://relay.example.invalid"],
    "relay_notes": "Replace with relays you have checked and whose policies you accept. No connection is made by this template.",
    "event_kinds_example": [1, 30023],
    "signing": "Runtime user-controlled NIP-07 (window.nostr) or external signer. Never embed nsec/private keys in source, config or build output.",
    "features": {"read_only_default": True, "publish_requires_explicit_user_action": True, "payments_enabled": False},
}
NOSTR_JS = '''/* Nostr adapter (compiled template). No keys stored, no automatic publishing. */
(function (root) {
  root.ProtocolAdapters = root.ProtocolAdapters || {};
  root.ProtocolAdapters.nostr = {
    available: function () { return !!(root.nostr && typeof root.nostr.signEvent === 'function'); },
    getPublicKey: function () {
      if (!this.available()) return Promise.reject(new Error('No NIP-07 signer available; user must install/use one.'));
      return root.nostr.getPublicKey();
    },
    signEvent: function (kind, content, tags) {
      if (!this.available()) return Promise.reject(new Error('No NIP-07 signer available.'));
      if (typeof content !== 'string') return Promise.reject(new Error('content must be a string'));
      return this.getPublicKey().then(function (pubkey) {
        return root.nostr.signEvent({ kind: Number(kind) || 1, created_at: Math.floor(Date.now() / 1000), tags: tags || [], content: content, pubkey: pubkey });
      });
    },
    publish: function () { return Promise.reject(new Error('Publishing disabled in template build; add a reviewed relay transport after explicit user action.')); }
  };
})(typeof window !== 'undefined' ? window : globalThis);
'''
BLOCKCHAIN_CONFIG = {
    "mode": "blockchain",
    "enabled_by_default": False,
    "chains_example": [{"chain_id": "eip155:1", "name": "Example EVM chain", "rpc_url_env": "APP_RPC_URL"}],
    "rpc_url": "Read from environment/secret store at runtime; never embed API keys or RPC credentials.",
    "wallet": "Optional user-approved EIP-1193 provider (window.ethereum). Never embed private keys, seed phrases or mnemonics.",
    "features": {"read_only_default": True, "transactions_enabled": False, "signing_requires_user_gesture": True},
    "notes": "No token, DeFi, trading or financial advice. Integrators must add audited contract calls and explicit user consent before any transaction feature.",
}
BLOCKCHAIN_JS = '''/* Blockchain adapter (compiled template): read-only, no automatic transactions. */
(function (root) {
  root.ProtocolAdapters = root.ProtocolAdapters || {};
  root.ProtocolAdapters.blockchain = {
    available: function () { return !!(root.ethereum && typeof root.ethereum.request === 'function'); },
    getChainId: function () {
      if (!this.available()) return Promise.reject(new Error('No EIP-1193 wallet available.'));
      return root.ethereum.request({ method: 'eth_chainId' });
    },
    getAccounts: function () {
      if (!this.available()) return Promise.reject(new Error('No EIP-1193 wallet available.'));
      return root.ethereum.request({ method: 'eth_accounts' });
    },
    requestAccounts: function () {
      if (!this.available()) return Promise.reject(new Error('No EIP-1193 wallet available.'));
      return root.ethereum.request({ method: 'eth_requestAccounts' });
    },
    sendTransaction: function () { return Promise.reject(new Error('Transactions disabled in template build; requires audited integration and explicit user confirmation.')); }
  };
})(typeof window !== 'undefined' ? window : globalThis);
'''
OTHER_CONFIG = {
    "mode": "other",
    "enabled_by_default": False,
    "adapter_name": "custom-protocol",
    "transport": "custom",
    "endpoint_env": "APP_PROTOCOL_ENDPOINT",
    "auth": "Runtime secret store/environment only; never embed credentials.",
    "hooks": ["init", "read", "validate", "publish", "dispose"],
    "features": {"network_enabled_by_default": False, "write_requires_explicit_user_action": True},
    "notes": "Define your own protocol contract here (REST, WebSocket, local, etc.). Keep writes disabled until reviewed.",
}
OTHER_JS = '''/* Custom 'other' protocol adapter (compiled template): inert hooks only. */
(function (root) {
  root.ProtocolAdapters = root.ProtocolAdapters || {};
  root.ProtocolAdapters.other = {
    init: function () { return Promise.reject(new Error('Custom protocol adapter not configured.')); },
    read: function () { return Promise.reject(new Error('Read hook not configured.')); },
    validate: function () { return false; },
    publish: function () { return Promise.reject(new Error('Write/publish disabled in template build.')); },
    dispose: function () { return Promise.resolve(); }
  };
})(typeof window !== 'undefined' ? window : globalThis);
'''
BOTH_JS = '''/* Both profile: exposes nostr + blockchain adapters independently; neither auto-runs. */
(function (root) {
  root.ProtocolAdapters = root.ProtocolAdapters || {};
  if (!root.ProtocolAdapters.nostr || !root.ProtocolAdapters.blockchain) {
    root.ProtocolAdapters.bothReady = false;
  } else {
    root.ProtocolAdapters.bothReady = true;
  }
})(typeof window !== 'undefined' ? window : globalThis);
'''
PROTOCOL_README = """# Protocol build overlay

This folder is injected by `scripts/compile_build.py`. It contains opt-in, read-only-by-default adapter templates for the selected compile mode.

- No private keys, seed phrases, mnemonics or API secrets are included.
- No network calls, transactions, signing, publishing or payments happen automatically.
- `nostr`: uses a runtime NIP-07/external signer; no embedded keys.
- `blockchain`: read-only EVM config; wallets require user action; transactions disabled.
- `both`: includes both adapters; enable each independently at runtime.
- `other`: custom hook contract; configure endpoint/secrets at runtime.

These adapters are templates and have not been security-audited. Nothing here is financial or legal advice.
"""


def load_profiles():
    return json.loads(PROFILES.read_text(encoding="utf-8"))


def protocol_layers(mode: str):
    if mode not in MODES:
        raise ValueError("unknown mode: %s" % mode)
    files = {}
    if mode == "nostr":
        files["_protocol/nostr/config.example.json"] = json.dumps(NOSTR_CONFIG, indent=2) + "\n"
        files["_protocol/nostr/nostr-adapter.js"] = NOSTR_JS
    elif mode == "blockchain":
        files["_protocol/blockchain/config.example.json"] = json.dumps(BLOCKCHAIN_CONFIG, indent=2) + "\n"
        files["_protocol/blockchain/blockchain-adapter.js"] = BLOCKCHAIN_JS
    elif mode == "both":
        cfg = {"mode": "both", "enabled_by_default": False, "nostr": NOSTR_CONFIG, "blockchain": BLOCKCHAIN_CONFIG, "notes": "Enable nostr and/or blockchain independently at runtime after user consent."}
        files["_protocol/both/config.example.json"] = json.dumps(cfg, indent=2) + "\n"
        files["_protocol/both/both-adapter.js"] = BOTH_JS
        files["_protocol/nostr/config.example.json"] = json.dumps(NOSTR_CONFIG, indent=2) + "\n"
        files["_protocol/nostr/nostr-adapter.js"] = NOSTR_JS
        files["_protocol/blockchain/config.example.json"] = json.dumps(BLOCKCHAIN_CONFIG, indent=2) + "\n"
        files["_protocol/blockchain/blockchain-adapter.js"] = BLOCKCHAIN_JS
    else:
        files["_protocol/other/config.example.json"] = json.dumps(OTHER_CONFIG, indent=2) + "\n"
        files["_protocol/other/other-adapter.js"] = OTHER_JS
    files["_protocol/README.md"] = PROTOCOL_README
    return files


def zi(name: str, time=FIXED_ZIP_TIME):
    info = zipfile.ZipInfo(name, date_time=time)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    return info


def compile_artifact(op: str, source_path: Path, mode: str, out_dir: Path):
    src_bytes = source_path.read_bytes()
    src_sha = hashlib.sha256(src_bytes).hexdigest()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{op}_{mode}.zip"
    layers = protocol_layers(mode)
    build_meta = {
        "product": op,
        "compile_mode": mode,
        "compiler": "scripts/compile_build.py",
        "profile_version": "1.0.0",
        "source_artifact": source_path.name,
        "source_sha256": src_sha,
        "date": DATE,
        "adapters": load_profiles()["modes"][mode]["adapters"],
        "security": {
            "embedded_secrets": False,
            "private_keys_embedded": False,
            "auto_transactions": False,
            "auto_publish": False,
            "auto_payments": False,
            "read_only_default": True,
            "security_audit": "not performed",
        },
        "files": sorted(list(layers.keys()) + ["PROTOCOL_BUILD.json"]),
    }
    layers["PROTOCOL_BUILD.json"] = json.dumps(build_meta, indent=2) + "\n"
    existing_names = set()
    with zipfile.ZipFile(io.BytesIO(src_bytes)) as src_zip:
        is_zip = src_zip.testzip() is None
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        if is_zip:
            with zipfile.ZipFile(io.BytesIO(src_bytes)) as src_zip:
                for info in src_zip.infolist():
                    if info.is_dir():
                        continue
                    name = info.filename
                    if name in layers or name in existing_names:
                        name = "payload/" + name
                    if name in layers:
                        raise RuntimeError("layer collision: %s" % name)
                    data = src_zip.read(info)
                    z.writestr(zi(name), data)
                    existing_names.add(name)
        else:
            payload_name = "payload/" + source_path.name
            z.writestr(zi(payload_name), src_bytes)
            existing_names.add(payload_name)
        for name in sorted(layers):
            if name in existing_names:
                raise RuntimeError("layer collision: %s" % name)
            z.writestr(zi(name), layers[name].encode("utf-8"))
            existing_names.add(name)
    # verify compiled archive
    with zipfile.ZipFile(out_path) as check:
        bad = check.testzip()
        names = set(check.namelist())
        if bad is not None:
            raise RuntimeError("compiled zip failed integrity: %s" % bad)
        for required in ("PROTOCOL_BUILD.json", "_protocol/README.md"):
            if required not in names:
                raise RuntimeError("missing %s" % required)
        required = ["PROTOCOL_BUILD.json", "_protocol/README.md"]
        if mode in ("nostr", "both"):
            required += ["_protocol/nostr/config.example.json", "_protocol/nostr/nostr-adapter.js"]
        if mode in ("blockchain", "both"):
            required += ["_protocol/blockchain/config.example.json", "_protocol/blockchain/blockchain-adapter.js"]
        if mode == "other":
            required += ["_protocol/other/config.example.json", "_protocol/other/other-adapter.js"]
        if mode == "both":
            required += ["_protocol/both/config.example.json", "_protocol/both/both-adapter.js"]
        for req in required:
            if req not in names:
                raise RuntimeError("missing required protocol file: " + req)
        if mode in ("nostr", "blockchain", "both"):
            # verify the mode config markers are present
            expected = {"nostr": b"nostr", "blockchain": b"blockchain", "both": b"both"}[mode]
            if expected not in check.read("_protocol/README.md").lower():
                raise RuntimeError("protocol README mismatch")
        for name in names:
            text = check.read(name)
            if name.endswith((".js", ".json", ".md", ".txt", ".html", ".py")):
                s = text.decode("utf-8", "ignore")
                for pat in BANNED:
                    if pat.search(s):
                        raise RuntimeError("secret-like pattern found in %s" % name)
    return {
        "status": "PASS",
        "path": str(out_path),
        "sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
        "bytes": out_path.stat().st_size,
        "members": len(existing_names),
    }


def read_prototypes():
    with REGISTRY.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        if r.get("Build status") != "prototype":
            continue
        op = r["Item ID"]
        artifact = r["Artifact or app URL"].rsplit("/", 1)[-1]
        path = ROOT / "products" / op / artifact
        if not path.exists():
            raise FileNotFoundError("missing artifact for %s: %s" % (op, path))
        out.append((op, path))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--op", help="Product ID, e.g. OP-816")
    ap.add_argument("--all", action="store_true", help="Compile all prototypes")
    ap.add_argument("--mode", default="both", help="nostr, blockchain, both, other, or all")
    ap.add_argument("--out", default="build-out", help="Output directory")
    ap.add_argument("--matrix", default=None, help="Write compile matrix JSON (optional)")
    args = ap.parse_args()
    modes = MODES if args.mode == "all" else [args.mode]
    for m in modes:
        if m not in MODES:
            sys.exit("unknown mode: %s" % m)
    out_root = Path(args.out)
    if not out_root.is_absolute():
        out_root = ROOT / out_root
    if args.all:
        items = read_prototypes()
    elif args.op:
        items = [(args.op, next((p for o, p in read_prototypes() if o == args.op), None))]
        if items[0][1] is None:
            sys.exit("not a prototype / artifact missing: %s" % args.op)
    else:
        sys.exit("use --op OP-xxx or --all")
    matrix = {"date": DATE, "compiler": "scripts/compile_build.py", "modes": MODES if args.mode == "all" else modes, "products": {}, "summary": {"products": len(items), "compiled": 0, "failed": 0, "by_mode": {}}}
    import tempfile
    tmp_out = out_root if args.matrix is None else Path(tempfile.mkdtemp(prefix="protocol-build-"))
    for op, path in items:
        matrix["products"][op] = {}
        for m in modes:
            try:
                res = compile_artifact(op, path, m, tmp_out / m)
                matrix["products"][op][m] = {"status": "PASS", "sha256": res["sha256"], "bytes": res["bytes"], "members": res["members"]}
                matrix["summary"]["compiled"] += 1
                matrix["summary"]["by_mode"][m] = matrix["summary"]["by_mode"].get(m, 0) + 1
            except Exception as e:
                matrix["products"][op][m] = {"status": "FAIL", "error": str(e)}
                matrix["summary"]["failed"] += 1
    if args.matrix is not None:
        Path(args.matrix).write_text(json.dumps(matrix, indent=2) + "\n", encoding="utf-8")
    if not args.all:
        # single-product verbose result
        print(json.dumps(matrix, indent=2))
    else:
        print(json.dumps(matrix["summary"], indent=2))
        if args.matrix is None:
            # update repository evidence for --all full runs
            EVIDENCE.write_text(json.dumps(matrix, indent=2) + "\n", encoding="utf-8")
            print("wrote", EVIDENCE.relative_to(ROOT))
    if matrix["summary"]["failed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
