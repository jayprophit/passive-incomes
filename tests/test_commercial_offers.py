"""Integrity of the proposal-only commercial layer (not a market/release test)."""
import csv
from decimal import Decimal
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    "offer_id", "product_line", "offer_name", "offer_type", "opportunity_ids",
    "price_low_gbp", "price_high_gbp", "billing_basis", "priority",
    "distribution_candidate", "proposed_paid_value", "required_next_evidence", "status",
)

class CommercialOfferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "registry" / "built-products.csv").open(encoding="utf-8-sig", newline="") as f:
            cls.opportunities = {r["Item ID"] for r in csv.DictReader(f)}
        with (ROOT / "commercial" / "offer-candidates.csv").open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            cls.fields = tuple(reader.fieldnames or [])
            cls.offers = list(reader)

    def test_schema_and_unique_ids(self):
        self.assertEqual(FIELDS, self.fields)
        self.assertTrue(self.offers)
        seen = set()
        for row in self.offers:
            self.assertEqual(set(row), set(FIELDS))
            self.assertTrue(all(row[field].strip() for field in FIELDS))
            candidate = row["offer_id"]
            self.assertRegex(candidate, r"^[A-Z][A-Z0-9-]+$")
            self.assertNotIn(candidate, seen)
            seen.add(candidate)

    def test_opportunity_references_and_primary_ids(self):
        for row in self.offers:
            refs = row["opportunity_ids"].split(";")
            self.assertEqual(len(refs), len(set(refs)), row["offer_id"])
            for ref in refs:
                self.assertRegex(ref, r"^OP-\d{3}$")
                self.assertIn(ref, self.opportunities)
            if row["offer_id"].startswith("OFFER-OP-"):
                self.assertEqual(row["offer_id"], "OFFER-" + refs[0])

    def test_proposals_not_releases_and_prices_are_bounded(self):
        billing_by_type = {
            "digital_product": "one_time", "existing_bundle": "one_time",
            "canonical_asset_audit": "one_time", "proposed_bundle": "one_time",
            "service": "per_project", "hosted_subscription": "per_month",
            "managed_subscription": "per_month",
        }
        for row in self.offers:
            self.assertEqual(row["status"], "proposal_only")
            self.assertIn(row["priority"], {"P1", "P2", "P3"})
            self.assertIn(row["offer_type"], billing_by_type)
            self.assertEqual(row["billing_basis"], billing_by_type[row["offer_type"]])
            low, high = Decimal(row["price_low_gbp"]), Decimal(row["price_high_gbp"])
            self.assertTrue(low.is_finite() and high.is_finite())
            self.assertGreater(low, 0)
            self.assertGreaterEqual(high, low)
            self.assertTrue(row["required_next_evidence"].strip())

if __name__ == "__main__":
    unittest.main()
