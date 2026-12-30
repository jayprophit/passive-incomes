"""Run exact packaged new applications and verify every deliverable member."""
import hashlib,json,pathlib,shutil,subprocess,sys,tempfile,unittest,zipfile
from xml.etree import ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
MAN=json.loads((ROOT/"products/evidence/batch-design018-manifest.json").read_text())
IDS={"OP-126","OP-259","OP-446"}

class Design018(unittest.TestCase):
    def test_exact_packages(self):
        self.assertEqual(len(MAN["files"]),3)
        found=set()
        for name,rec in MAN["files"].items():
            raw=(ROOT/name).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),rec["sha256"]);self.assertEqual(len(raw),rec["bytes"])
            with zipfile.ZipFile(ROOT/name) as z:
                self.assertIsNone(z.testzip())
                m=json.loads(z.read("asset-manifest.json"));found.add(m["opportunity"])
                self.assertEqual(set(z.namelist()),set(m["members"])|{"asset-manifest.json"})
                self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n"))
                for path,meta in m["members"].items():
                    self.assertNotIn("..",pathlib.PurePosixPath(path).parts);self.assertFalse(pathlib.PurePosixPath(path).is_absolute())
                    b=z.read(path);self.assertEqual(hashlib.sha256(b).hexdigest(),meta["sha256"]);self.assertEqual(len(b),meta["bytes"])
                if m["opportunity"]=="OP-259":
                    for n in ("solar-arc","tidal-lines","terrace-grid"):
                        ET.fromstring(z.read(n+".svg"));self.assertTrue(z.read(n+"-A4.pdf").startswith(b"%PDF-"));self.assertTrue(z.read(n+"-A3.pdf").startswith(b"%PDF-"))
                        self.assertEqual(z.read(n+"-A4-300dpi.png")[:8],b"\x89PNG\r\n\x1a\n")
        self.assertEqual(found,IDS)
    def exercise(self,oid,script,count,requirements):
        for executable in requirements:self.assertIsNotNone(shutil.which(executable),executable+" must be installed for actual qualification")
        name=next(x for x in MAN["files"] if x.startswith("products/"+oid+"/"))
        with tempfile.TemporaryDirectory() as td:
            with zipfile.ZipFile(ROOT/name) as z:z.extractall(td)
            if oid=="OP-126":
                page=(pathlib.Path(td)/"standalone.html").read_text(encoding="utf-8")
                for text in ["<style>","<script>","function calculate","</body>"]:self.assertIn(text,page)
                self.assertNotIn('src="app.js"',page);self.assertNotIn('href="styles.css"',page)
            out=subprocess.run([sys.executable,str(pathlib.Path(td)/script),"-v"],timeout=180,capture_output=True,text=True)
            self.assertEqual(out.returncode,0,out.stdout+out.stderr)
            self.assertIn(f"Ran {count} test",out.stderr)
            self.assertNotIn("skipped",out.stderr)
    def test_packaged_energy(self):self.exercise("OP-126","test_energy.py",4,["node"])
    def test_packaged_video(self):self.exercise("OP-446","test_video.py",1,["ffmpeg","ffprobe"])

if __name__=="__main__":unittest.main(verbosity=2)
