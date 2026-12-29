"""Adversarial synthetic-only checkout verification on the exact pilot artifacts."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import secrets
import shutil
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pilot_checkout import PilotCheckout, RehearsalError, run_rehearsal


class PilotCheckoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.key = secrets.token_bytes(32)
        self.db = self.dir / "test.sqlite"
        self.checkout = PilotCheckout(ROOT, self.db, self.key)
        self.offer = "OFFER-OP-001"

    def order(self, request="request"):
        return self.checkout.create_order(request, self.offer)

    def event(self, order, key="event", kind="TEST_AUTHORISED"):
        return self.checkout.make_test_event(order, key, kind)

    def state(self, order):
        return self.checkout.get_order(order["order_id"])["state"]

    def test_every_pilot_exact_file_delivery_and_refund(self):
        result = run_rehearsal(ROOT)
        self.assertEqual(result["offer_count"], len(self.checkout.offers))
        self.assertGreaterEqual(result["offer_count"], 8)
        self.assertTrue(all(r["result"] == "PASS" and len(r["checks"]) == 5 for r in result["results"]))

    def test_order_retries_durable_and_conflicting_request_rejected(self):
        order = self.order()
        reopened = PilotCheckout(ROOT, self.db, self.key)
        self.assertEqual(reopened.create_order("request", self.offer), order)
        with self.assertRaisesRegex(RehearsalError, "another offer"):
            reopened.create_order("request", "OFFER-OP-010")
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 1)

    def test_parallel_request_retries_single_order(self):
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(lambda _: self.order("parallel"), range(10)))
        self.assertEqual(len({o["order_id"] for o in results}), 1)

    def test_forbidden_delivery_until_valid_authorisation(self):
        order = self.order()
        with self.assertRaisesRegex(RehearsalError, "not authorised"):
            self.checkout.deliver(order["order_id"])
        with self.assertRaisesRegex(RehearsalError, "Unknown"):
            self.checkout.deliver("SIM-missing")
        self.assertEqual(self.state(order), "awaiting_test_payment")

    def test_bad_signature_and_malformed_or_misbound_events_do_not_mutate(self):
        order = self.order()
        valid, sig = self.event(order)
        with self.assertRaisesRegex(RehearsalError, "signature"):
            self.checkout.apply_test_event(valid, "0" * 64)
        mutations = [
            {"mode": "LIVE"}, {"amount_pence": order["amount_pence"] + 1},
            {"amount_pence": True}, {"currency": "USD"}, {"offer_id": "OFFER-OP-010"},
            {"event_type": "PAID"}, {"customer": "not accepted"}, {"event_id": "../bad"},
        ]
        for changes in mutations:
            bad = dict(valid, **changes)
            with self.subTest(changes=changes), self.assertRaises(RehearsalError):
                self.checkout.apply_test_event(bad, self.checkout.sign_test_event(bad))
        self.assertEqual(self.state(order), "awaiting_test_payment")
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 0)
        self.assertEqual(self.checkout.apply_test_event(valid, sig)["state"], "test_authorised")

    def test_event_identity_conflict_and_replay_after_refund(self):
        order = self.order()
        other = self.order("other")
        event, sig = self.event(order, "same-event")
        approved = self.checkout.apply_test_event(event, sig)
        self.assertEqual(self.checkout.apply_test_event(event, sig), approved)
        conflicting, sig2 = self.event(other, "same-event")
        with self.assertRaisesRegex(RehearsalError, "Conflicting"):
            self.checkout.apply_test_event(conflicting, sig2)
        self.assertEqual(self.state(other), "awaiting_test_payment")
        self.checkout.deliver(order["order_id"])
        refund, ref_sig = self.event(order, "refund", "TEST_REFUNDED")
        self.checkout.apply_test_event(refund, ref_sig)
        self.assertEqual(self.checkout.apply_test_event(event, sig)["state"], "test_refunded")
        self.assertEqual(self.checkout.apply_test_event(refund, ref_sig)["state"], "test_refunded")
        self.assertEqual(self.checkout.get_order(order["order_id"])["delivery_grants"], 1)
        with self.assertRaises(RehearsalError):
            self.checkout.deliver(order["order_id"])
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 2)

    def test_declined_and_out_of_order_transitions(self):
        order = self.order()
        ev, sig = self.event(order, "refund-first", "TEST_REFUNDED")
        with self.assertRaisesRegex(RehearsalError, "transition"):
            self.checkout.apply_test_event(ev, sig)
        declined, ds = self.event(order, "decline", "TEST_DECLINED")
        self.checkout.apply_test_event(declined, ds)
        self.assertEqual(self.state(order), "test_declined")
        with self.assertRaises(RehearsalError):
            self.checkout.deliver(order["order_id"])
        approved, aus = self.event(order, "late")
        with self.assertRaisesRegex(RehearsalError, "transition"):
            self.checkout.apply_test_event(approved, aus)

    def test_refund_before_first_delivery_blocks_access(self):
        order = self.order()
        self.checkout.apply_test_event(*self.event(order))
        self.checkout.apply_test_event(*self.event(order, "refund", "TEST_REFUNDED"))
        with self.assertRaises(RehearsalError):
            self.checkout.deliver(order["order_id"])
        self.assertEqual(self.checkout.get_order(order["order_id"])["delivery_grants"], 0)

    def test_exact_bytes_repeat_without_duplicate_grant(self):
        order = self.order()
        self.checkout.apply_test_event(*self.event(order))
        name, raw, state = self.checkout.deliver(order["order_id"])
        self.assertEqual(name, Path(order["artifact_path"]).name)
        self.assertEqual(raw, (ROOT / order["artifact_path"]).read_bytes())
        self.assertEqual(hashlib.sha256(raw).hexdigest(), order["sha256"])
        self.assertEqual(self.checkout.deliver(order["order_id"]), (name, raw, state))
        self.assertEqual(state["delivery_grants"], 1)

    def private_fixture(self):
        dest = self.dir / "fixture"
        p = dest / "commercial/offer-previews"
        p.mkdir(parents=True)
        source = ROOT / "commercial/offer-previews/offers.json"
        shutil.copyfile(source, p / "offers.json")
        shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
        for offer in json.loads(source.read_text()):
            for name in {offer["artifact_path"], offer.get("delivery_path",offer["artifact_path"])}:
                path = Path(name)
                (dest / path.parent).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, dest / path)
        return dest

    def test_tampered_artifact_rejected_and_authorised_state_preserved(self):
        root = self.private_fixture()
        checkout = PilotCheckout(root, self.dir / "fixture.sqlite", self.key)
        order = checkout.create_order("copy", self.offer)
        checkout.apply_test_event(*checkout.make_test_event(order, "authorise", "TEST_AUTHORISED"))
        target = root / order["artifact_path"]
        data = bytearray(target.read_bytes())
        data[-1] ^= 1
        target.write_bytes(data)
        with self.assertRaisesRegex(RehearsalError, "hash"):
            checkout.deliver(order["order_id"])
        self.assertEqual(checkout.get_order(order["order_id"])["state"], "test_authorised")
        self.assertEqual(checkout.get_order(order["order_id"])["delivery_grants"], 0)

    def test_quote_pinned_when_catalogue_price_changes_in_private_fixture(self):
        root = self.private_fixture()
        db = self.dir / "fixture.sqlite"
        checkout = PilotCheckout(root, db, self.key)
        quote = checkout.create_order("original", self.offer)
        file = root / "commercial/offer-previews/offers.json"
        entries = json.loads(file.read_text())
        for entry in entries:
            if entry["offer_id"] == self.offer:
                entry["test_price_low_gbp"] = entry["test_price_high_gbp"] = "99.00"
        file.write_text(json.dumps(entries))
        changed = PilotCheckout(root, db, self.key)
        self.assertEqual(changed.create_order("original", self.offer), quote)
        self.assertEqual(changed.create_order("new", self.offer)["amount_pence"], 9900)
        changed.apply_test_event(*changed.make_test_event(quote, "old-quote", "TEST_AUTHORISED"))
        self.assertEqual(changed.deliver(quote["order_id"])[2]["amount_pence"], quote["amount_pence"])

    def test_unsafe_preview_and_database_path_rejected(self):
        root = self.private_fixture()
        file = root / "commercial/offer-previews/offers.json"
        entries = json.loads(file.read_text())
        entries[0]["artifact_path"] = "../outside.zip"
        file.write_text(json.dumps(entries))
        with self.assertRaisesRegex(RehearsalError, "outside"):
            PilotCheckout(root, self.dir / "fixture.sqlite", self.key)
        with self.assertRaisesRegex(RehearsalError, "outside the repository"):
            PilotCheckout(ROOT, ROOT / "not-written.sqlite", self.key)
        with self.assertRaisesRegex(RehearsalError, "Unknown"):
            self.checkout.create_order("unknown", "OFFER-OP-999")
        self.assertFalse((ROOT / "not-written.sqlite").exists())


if __name__ == "__main__":
    unittest.main()
