#!/usr/bin/env python3
"""Offline synthetic checkout; no real payment, buyer, network, or provider."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = "commercial/offer-previews/offers.json"
KEY = re.compile(r"[A-Za-z0-9_-]{1,100}", re.ASCII)
OP = re.compile(r"OP-[0-9]{3}", re.ASCII)
SHA = re.compile(r"[0-9a-f]{64}", re.ASCII)
EVENT_FIELDS = {"mode", "event_id", "order_id", "offer_id", "event_type", "amount_pence", "currency"}
TRANSITIONS = {
    "TEST_AUTHORISED": ({"awaiting_test_payment"}, "test_authorised"),
    "TEST_DECLINED": ({"awaiting_test_payment"}, "test_declined"),
    "TEST_REFUNDED": ({"test_authorised", "test_delivered"}, "test_refunded"),
}


class RehearsalError(ValueError):
    pass


def key(value):
    if not isinstance(value, str) or not KEY.fullmatch(value):
        raise RehearsalError("Invalid synthetic identifier")
    return value


def price_pence(value):
    try:
        price = Decimal(value)
        if not price.is_finite() or not 0 < price <= 10000 or price != price.quantize(Decimal(".01")):
            raise InvalidOperation()
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise RehearsalError("Invalid test price") from exc
    return int(price * 100)


def canonical(event):
    try:
        return json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                          allow_nan=False).encode("ascii")
    except (ValueError, TypeError) as exc:
        raise RehearsalError("Invalid event encoding") from exc


class PilotCheckout:
    """Private SQLite state and exact bytes; HMAC is for test events only."""

    def __init__(self, root, db_path, test_key):
        self.root = Path(root).resolve()
        self.db_path = Path(db_path).resolve()
        if self.db_path.is_relative_to(self.root):
            raise RehearsalError("Use a private database outside the repository")
        if not isinstance(test_key, bytes) or len(test_key) < 32:
            raise RehearsalError("A local test key of at least 32 bytes is required")
        self._key = test_key
        self.offers = self.load_offers()
        with self.tx() as db:
            db.executescript("""
              CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE,
                offer_id TEXT NOT NULL, op_id TEXT NOT NULL,
                amount_pence INTEGER NOT NULL CHECK(amount_pence>0),
                currency TEXT NOT NULL CHECK(currency='GBP'),
                artifact_path TEXT NOT NULL, sha256 TEXT NOT NULL,
                byte_count INTEGER NOT NULL CHECK(byte_count>0),
                state TEXT NOT NULL CHECK(state IN (
                  'awaiting_test_payment','test_authorised','test_declined',
                  'test_delivered','test_refunded')),
                delivery_grants INTEGER NOT NULL DEFAULT 0 CHECK(delivery_grants IN (0,1))
              );
              CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(order_id),
                digest TEXT NOT NULL, event_type TEXT NOT NULL
              );
            """)

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db
            if db.in_transaction:
                db.commit()
        except BaseException:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()

    def artifact(self, op, relative, sha, size):
        if not isinstance(op, str) or not OP.fullmatch(op):
            raise RehearsalError("Invalid opportunity ID")
        if not isinstance(relative, str) or not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise RehearsalError("Invalid artifact metadata")
        if type(size) is not int or not 0 < size <= 50_000_000:
            raise RehearsalError("Invalid artifact size")
        parts = relative.split("/")
        if (parts[:2] != ["products", op] or not parts[-1].startswith(op + "_") or not (len(parts) == 3 or (len(parts) == 4 and parts[2] == "delivery" and parts[-1] == op + "_Delivery_Edition_v0.2.zip"))):
            raise RehearsalError("Artifact outside the permitted opportunity")
        if Path(parts[-1]).suffix not in (".xlsx", ".zip") or chr(92) in relative:
            raise RehearsalError("Unsupported artifact type")
        path = self.root / relative
        if path.resolve() != path or not path.is_file():
            raise RehearsalError("Artifact missing or symbolic path rejected")
        with path.open("rb") as f:
            raw = f.read(size + 1)
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
            raise RehearsalError("Artifact length or hash mismatch")
        return raw

    def load_offers(self):
        entries = json.loads((self.root / PREVIEW).read_text(encoding="utf-8"))
        result = {}
        for item in entries:
            op, offer = item["id"], item["offer_id"]
            if offer != "OFFER-" + op or offer in result:
                raise RehearsalError("Invalid or duplicate preview offer")
            if item["checkout"] != "not enabled" or item["delivery"] != "local rehearsal only":
                raise RehearsalError("Only the non-transactional preview is accepted")
            amount = price_pence(item["test_price_low_gbp"])
            if amount != price_pence(item["test_price_high_gbp"]):
                raise RehearsalError("Rehearsal requires an exact test quote")
            self.artifact(op, item["artifact_path"], item["sha256"], item["bytes"])
            delivery_path=item.get("delivery_path",item["artifact_path"])
            delivery_sha=item.get("delivery_sha256",item["sha256"])
            delivery_bytes=item.get("delivery_bytes",item["bytes"])
            self.artifact(op, delivery_path, delivery_sha, delivery_bytes)
            if delivery_path != item["artifact_path"]:
                import io, zipfile
                try:
                    with zipfile.ZipFile(io.BytesIO(self.artifact(op, delivery_path, delivery_sha, delivery_bytes))) as z:
                        if z.read("LICENSE.txt") != (self.root / "LICENSE").read_bytes():
                            raise RehearsalError("Delivery licence mismatch")
                        if "START_HERE.md" not in z.namelist() or "examples.json" not in z.namelist():
                            raise RehearsalError("Delivery instructions missing")
                except (zipfile.BadZipFile, KeyError, OSError) as exc:
                    raise RehearsalError("Invalid delivery edition") from exc
            result[offer] = {
                "offer_id": offer, "op_id": op, "amount_pence": amount, "currency": "GBP",
                "artifact_path": delivery_path, "sha256": delivery_sha, "byte_count": delivery_bytes,
            }
        if not result:
            raise RehearsalError("No eligible synthetic offers")
        return result

    @staticmethod
    def read_order(db, order_id):
        row = db.execute("SELECT * FROM orders WHERE order_id=?", (key(order_id),)).fetchone()
        if row is None:
            raise RehearsalError("Unknown synthetic order")
        return dict(row)

    def get_order(self, order_id):
        with self.tx() as db:
            return self.read_order(db, order_id)

    def create_order(self, request_id, offer_id):
        key(request_id)
        key(offer_id)
        with self.tx() as db:
            prior = db.execute("SELECT * FROM orders WHERE request_id=?", (request_id,)).fetchone()
            if prior is not None:
                if prior["offer_id"] != offer_id:
                    raise RehearsalError("Request key already bound to another offer")
                return dict(prior)
            offer = self.offers.get(offer_id)
            if offer is None:
                raise RehearsalError("Unknown synthetic offer")
            self.artifact(offer["op_id"], offer["artifact_path"], offer["sha256"], offer["byte_count"])
            oid = "SIM-" + secrets.token_hex(16)
            db.execute("""INSERT INTO orders
              (order_id,request_id,offer_id,op_id,amount_pence,currency,artifact_path,sha256,byte_count,state)
              VALUES (?,?,?,?,?,?,?,?,?,'awaiting_test_payment')""",
              (oid, request_id, offer["offer_id"], offer["op_id"], offer["amount_pence"],
               offer["currency"], offer["artifact_path"], offer["sha256"], offer["byte_count"]))
            return self.read_order(db, oid)

    def sign_test_event(self, event):
        """Local simulator only; not payment-provider webhook verification."""
        return hmac.new(self._key, canonical(event), hashlib.sha256).hexdigest()

    def make_test_event(self, order, event_id, event_type):
        event = {"mode": "TEST_ONLY", "event_id": event_id, "order_id": order["order_id"],
                 "offer_id": order["offer_id"], "event_type": event_type,
                 "amount_pence": order["amount_pence"], "currency": order["currency"]}
        return event, self.sign_test_event(event)

    def apply_test_event(self, event, signature):
        if not isinstance(event, dict) or set(event) != EVENT_FIELDS or event["mode"] != "TEST_ONLY":
            raise RehearsalError("Only strict synthetic events are accepted")
        for field in ("event_id", "order_id", "offer_id", "event_type"):
            key(event[field])
        if type(event["amount_pence"]) is not int or event["amount_pence"] <= 0 or event["currency"] != "GBP":
            raise RehearsalError("Invalid synthetic amount or currency")
        if event["event_type"] not in TRANSITIONS:
            raise RehearsalError("Unknown synthetic event type")
        if not isinstance(signature, str) or not SHA.fullmatch(signature) or not hmac.compare_digest(
                signature, self.sign_test_event(event)):
            raise RehearsalError("Incorrect synthetic event signature")
        digest = hashlib.sha256(canonical(event)).hexdigest()
        with self.tx() as db:
            order = self.read_order(db, event["order_id"])
            if (event["offer_id"], event["amount_pence"], event["currency"]) != (
                    order["offer_id"], order["amount_pence"], order["currency"]):
                raise RehearsalError("Synthetic event does not match the pinned quote")
            prior = db.execute("SELECT digest FROM events WHERE event_id=?", (event["event_id"],)).fetchone()
            if prior:
                if prior["digest"] != digest:
                    raise RehearsalError("Conflicting synthetic event replay")
                return order  # Do not repeat an earlier state transition.
            allowed, target = TRANSITIONS[event["event_type"]]
            if order["state"] not in allowed:
                raise RehearsalError("Invalid synthetic order transition")
            db.execute("INSERT INTO events VALUES (?,?,?,?)",
                       (event["event_id"], event["order_id"], digest, event["event_type"]))
            db.execute("UPDATE orders SET state=? WHERE order_id=?", (target, order["order_id"]))
            return self.read_order(db, order["order_id"])

    def deliver(self, order_id):
        """Return exact public artifact bytes; one durable synthetic grant."""
        with self.tx() as db:
            order = self.read_order(db, order_id)
            if order["state"] not in {"test_authorised", "test_delivered"}:
                raise RehearsalError("Synthetic order is not authorised for delivery")
            raw = self.artifact(order["op_id"], order["artifact_path"], order["sha256"], order["byte_count"])
            db.execute("UPDATE orders SET state='test_delivered',delivery_grants=1 WHERE order_id=?", (order_id,))
            return Path(order["artifact_path"]).name, raw, self.read_order(db, order_id)


def run_rehearsal(root=ROOT):
    with tempfile.TemporaryDirectory(prefix="passive-test-only-") as tmp:
        folder = Path(tmp)
        checkout = PilotCheckout(root, folder / "synthetic.sqlite", secrets.token_bytes(32))
        results = []
        for i, offer in enumerate(checkout.offers.values(), 1):
            order = checkout.create_order(f"request-{i}", offer["offer_id"])
            if checkout.create_order(f"request-{i}", offer["offer_id"]) != order:
                raise RehearsalError("Request retry changed quote")
            checkout.apply_test_event(*checkout.make_test_event(order, f"authorise-{i}", "TEST_AUTHORISED"))
            file, raw, grant = checkout.deliver(order["order_id"])
            target = folder / f"synthetic-{i}-{file}"
            target.write_bytes(raw)
            if hashlib.sha256(target.read_bytes()).hexdigest() != offer["sha256"]:
                raise RehearsalError("Delivery copy mismatch")
            if checkout.deliver(order["order_id"])[1] != raw or grant["delivery_grants"] != 1:
                raise RehearsalError("Delivery retry mismatch")
            checkout.apply_test_event(*checkout.make_test_event(order, f"refund-{i}", "TEST_REFUNDED"))
            try:
                checkout.deliver(order["order_id"])
            except RehearsalError:
                pass
            else:
                raise RehearsalError("Refund did not block synthetic access")
            results.append({"offer_id": offer["offer_id"], "quote_pence": offer["amount_pence"],
                            "currency": "GBP", "artifact_sha256": offer["sha256"],
                            "artifact_bytes": offer["byte_count"],
                            "checks": ["test_quote_retry", "test_event_authorised", "exact_local_file_delivery",
                                       "delivery_retry", "test_refund_access_denied"], "result": "PASS"})
        return {"scope": "SYNTHETIC ONLY - no payment, provider, buyer, real sales or deployment",
                "offer_count": len(results), "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehearse", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(run_rehearsal(), indent=2))
