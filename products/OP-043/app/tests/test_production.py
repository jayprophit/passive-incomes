import base64
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import production as prod
import restore


class ProductionHardeningTests(unittest.TestCase):
    def setUp(self):
        self.orig = {k: getattr(prod, k) for k in ("REQUIRE_AUTH", "AUTH_USER", "AUTH_PASSWORD", "AUTH_TOKEN", "RATE_LIMIT_PER_MIN")}
        prod.reset_rate_limits()

    def tearDown(self):
        for k, v in self.orig.items():
            setattr(prod, k, v)
        prod.reset_rate_limits()

    def test_auth_and_rate_limit(self):
        prod.REQUIRE_AUTH = True
        prod.AUTH_USER = "user"
        prod.AUTH_PASSWORD = "secret"
        prod.AUTH_TOKEN = "token-123"
        ok, _ = prod.check_auth({"Authorization": "Basic " + base64.b64encode(b"user:secret").decode()})
        self.assertTrue(ok)
        ok, headers = prod.check_auth({"Authorization": "Basic " + base64.b64encode(b"user:wrong").decode()})
        self.assertFalse(ok)
        self.assertIn("WWW-Authenticate", headers)
        ok, _ = prod.check_auth({"Authorization": "Bearer token-123"})
        self.assertTrue(ok)
        ok, _ = prod.check_auth({})
        self.assertFalse(ok)
        prod.RATE_LIMIT_PER_MIN = 2
        self.assertTrue(prod.rate_limit_ok("1.2.3.4", now=60))
        self.assertTrue(prod.rate_limit_ok("1.2.3.4", now=61))
        self.assertFalse(prod.rate_limit_ok("1.2.3.4", now=62))
        self.assertTrue(prod.rate_limit_ok("5.6.7.8", now=62))

    def test_startup_validation(self):
        prod.REQUIRE_AUTH = True
        prod.AUTH_USER = ""
        prod.AUTH_PASSWORD = ""
        prod.AUTH_TOKEN = ""
        self.assertTrue(prod.validate_startup("127.0.0.1", False))
        prod.AUTH_TOKEN = "token"
        self.assertFalse(prod.validate_startup("127.0.0.1", False))

    def test_restore_roundtrip_and_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "restore.db"
            con = sqlite3.connect(path)
            con.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT DEFAULT '')")
            con.commit(); con.close()
            counts = restore.restore_export({"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]}, path, {"items": ["name"]})
            self.assertEqual(counts, {"items": 2})
            con = sqlite3.connect(path)
            rows = con.execute("SELECT id, name FROM items ORDER BY id").fetchall(); con.close()
            self.assertEqual(rows, [(1, "a"), (2, "b")])
            with self.assertRaises(ValueError):
                restore.restore_export({"unknown": []}, path, {"items": ["name"]})
            with self.assertRaises(ValueError):
                restore.restore_export({"items": [{"id": 1, "bad": "x"}]}, path, {"items": ["name"]})
            with self.assertRaises(ValueError):
                restore.restore_export({"items": "not-a-list"}, path, {"items": ["name"]})


if __name__ == "__main__":
    unittest.main()
