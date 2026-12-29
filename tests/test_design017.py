"""Verify exact new packages, animation channel integrity and repaired architecture schema."""
import csv,hashlib,json,pathlib,struct,unittest,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
MAN=json.loads((ROOT/"products/evidence/batch-design017-manifest.json").read_text())
IDS={"OP-248","OP-249","OP-285"}

class Design017(unittest.TestCase):
    def test_exact_assets(self):
        self.assertEqual(len(MAN["files"]),3)
        for name,rec in MAN["files"].items():
            p=ROOT/name;raw=p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),rec["sha256"])
            self.assertEqual(len(raw),rec["bytes"])
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                manifest=json.loads(z.read("asset-manifest.json"))
                self.assertIn(manifest["opportunity"],IDS)
                self.assertEqual(set(z.namelist()),set(manifest["members"])|{"asset-manifest.json"})
                self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n"))
                for path,meta in manifest["members"].items():
                    self.assertNotIn("..",pathlib.PurePosixPath(path).parts)
                    self.assertFalse(pathlib.PurePosixPath(path).is_absolute())
                    b=z.read(path);self.assertEqual(hashlib.sha256(b).hexdigest(),meta["sha256"]);self.assertEqual(len(b),meta["bytes"])
                if manifest["opportunity"]=="OP-285":
                    for name in ("moss-scout.glb","dune-courier.glb"):
                        b=z.read(name);self.assertEqual(struct.unpack_from("<4sII",b),(b"glTF",2,len(b)))
                        n=struct.unpack_from("<I",b,12)[0];d=json.loads(b[20:20+n]);clip,=d["animations"]
                        self.assertEqual(clip["name"],"Scan")
                        names={d["nodes"][c["target"]["node"]]["name"] for c in clip["channels"]}
                        self.assertEqual(names,{"HeadYaw","Shoulder_L","Shoulder_R"})
                        self.assertTrue(all(c["sampler"]<len(clip["samplers"]) for c in clip["channels"]))

    def test_work_package_rows(self):
        directory=ROOT/"engineering-knowledge/universal";ids={}
        for name,expected in (("work-packages.csv",18),("completed-work-packages.csv",21)):
            with (directory/name).open(newline="",encoding="utf-8") as f:
                rd=csv.reader(f);header=next(rd);self.assertEqual(len(header),expected)
                for row in rd:
                    self.assertEqual(len(row),expected)
                    x=dict(zip(header,row));oid=x["opportunity_id"]
                    self.assertNotIn(oid,ids);self.assertNotIn(x["work_package_id"],ids.values())
                    self.assertEqual(x["target_repository"],"jayprophit/passive-incomes")
                    self.assertEqual(x["target_files"],"products/"+oid)
                    self.assertTrue(x["completion_conditions"].startswith("All applicable prototype checks pass"))
                    ids[oid]=x["work_package_id"]
        with (directory/"completed-work-packages.csv").open(newline="",encoding="utf-8") as f:
            completed={x["opportunity_id"] for x in csv.DictReader(f)}
        self.assertTrue(IDS.issubset(completed))

if __name__=="__main__":unittest.main(verbosity=2)
