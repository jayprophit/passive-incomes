#!/usr/bin/env python3
"""Offline HMAC-SHA256 licence key prototype (stdlib only; not DRM)."""
from __future__ import annotations
import argparse, base64, hashlib, hmac, json, os, sys
from datetime import date

def _secret():
    s = os.environ.get("LICENCE_SECRET", "")
    if len(s) < 16:
        sys.exit("Set LICENCE_SECRET to a long random secret (>=16 chars) in the environment only.")
    return s.encode()

def issue(product, buyer, order, expires):
    payload = {"v": 1, "product": product, "buyer": buyer, "order": order, "expires": expires}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    sig = hmac.new(_secret(), raw, hashlib.sha256).hexdigest()[:32]
    return "PI1." + base64.urlsafe_b64encode(raw).decode().rstrip("=") + "." + sig

def verify(key, product=None):
    try:
        prefix, body, sig = key.split(".")
        if prefix != "PI1": raise ValueError("bad prefix")
        raw = base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))
        expected = hmac.new(_secret(), raw, hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(sig, expected): raise ValueError("bad signature")
        data = json.loads(raw)
        if product and data.get("product") != product: raise ValueError("wrong product")
        if data.get("expires") and data["expires"] < date.today().isoformat(): raise ValueError("expired")
        return data
    except Exception as e:
        raise ValueError("invalid licence: " + str(e))

def main(argv=None):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("issue"); i.add_argument("--product", required=True); i.add_argument("--buyer", required=True); i.add_argument("--order", required=True); i.add_argument("--expires", default="")
    v = sub.add_parser("verify"); v.add_argument("key"); v.add_argument("--product")
    a = ap.parse_args(argv)
    if a.cmd == "issue":
        print(issue(a.product, a.buyer, a.order, a.expires)); return 0
    try:
        print(json.dumps(verify(a.key, a.product), indent=2)); return 0
    except ValueError as e:
        print(e, file=sys.stderr); return 1

if __name__ == "__main__":
    raise SystemExit(main())
