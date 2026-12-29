"""Validate exact published original artifacts and exercise the packaged application."""
import csv
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=pathlib.Path(__file__).resolve().parents[1]
MAN=json.loads((ROOT/"products/evidence/batch-design014-manifest.json").read_text())
IDS={"OP-245","OP-398","OP-286","OP-459","OP-471"}

class Batch014(unittest.TestCase):
    def test_artifact_bytes_and_members(self):
        self.assertEqual(len(MAN["files"]),5)
        for rel,rec in MAN["files"].items():
            p=ROOT/rel
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),rec["sha256"])
            self.assertEqual(p.stat().st_size,rec["bytes"])
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                m=json.loads(z.read("asset-manifest.json"))
                self.assertIn(m["opportunity"],IDS)
                self.assertEqual(set(z.namelist()),set(m["members"])|{"asset-manifest.json"})
                self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n"))
                for name,meta in m["members"].items():
                    self.assertFalse(pathlib.PurePosixPath(name).is_absolute())
                    self.assertNotIn("..",pathlib.PurePosixPath(name).parts)
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),meta["sha256"])
                    self.assertEqual(len(z.read(name)),meta["bytes"])

    def test_registry_scope(self):
        with (ROOT/"registry/built-products.csv").open(newline="",encoding="utf-8") as f:
            records={r["Item ID"]:r for r in csv.DictReader(f)}
        for oid in IDS:
            self.assertEqual(records[oid]["Build status"],"prototype")
        check=json.loads((ROOT/"products/evidence/batch-design014-native-tests.json").read_text())
        self.assertEqual(check["artifacts"],MAN["files"])
        self.assertEqual(set(check["checks"]),IDS)
        self.assertEqual(check["checks"]["OP-471"]["http_tests"],8)

    def test_packaged_waveform_http(self):
        rel=next(x for x in MAN["files"] if "/OP-471/" in x)
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(ROOT/rel) as z:
                for name in z.namelist():
                    self.assertNotIn("..",pathlib.PurePosixPath(name).parts)
                    self.assertFalse(pathlib.PurePosixPath(name).is_absolute())
                z.extractall(tmp)
            r=subprocess.run([sys.executable,"test_server.py"],cwd=tmp,capture_output=True,text=True,timeout=90)
            self.assertEqual(r.returncode,0,r.stdout+r.stderr)
            self.assertIn("Ran 8 tests",r.stderr)

if __name__=="__main__":unittest.main(verbosity=2)
