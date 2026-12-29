"""Test actual packaged page model and (hosted) browser interaction."""
import csv,hashlib,io,json,os,re,shutil,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from test_shiftbook_ui import driver,until,ELEMENT
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-195"
ZIP=P/"OP-195_Site_Diary.zip"
DEMO={"date":"2026-12-29","site":"DEMO-01","shift":"Day","weather":"Dry","work":"Checked delivery references.","resources":"2 sample items","delays":"None observed","references":"DEMO-DWG-01","handover":"Review tomorrow"}

class SiteDiary(unittest.TestCase):
 def test_exact_zip_and_model(self):
  raw=ZIP.read_bytes()
  m=json.loads((ROOT/"products/evidence/batch-site-diary-manifest.json").read_text())
  self.assertEqual(m["files"][str(ZIP.relative_to(ROOT))]["sha256"],hashlib.sha256(raw).hexdigest())
  with zipfile.ZipFile(ZIP) as z:
   self.assertEqual(set(z.namelist()),{"SiteDiary.html","README.txt","LICENSE.txt"})
   for name in z.namelist(): self.assertEqual(z.read(name),(P/"source"/name).read_bytes())
   page=z.read("SiteDiary.html").decode()
  self.assertNotRegex(page,r'https?://|\bfetch\s*\(|XMLHttpRequest|localStorage')
  model=re.search(r'<script id="model">(.*?)</script>',page,re.S).group(1)
  with tempfile.TemporaryDirectory() as tmp:
   f=Path(tmp)/"model.cjs";f.write_text(model)
   script=r'''
const assert=require("node:assert/strict"),S=require(process.argv[1]),D=JSON.parse(process.argv[2]);
assert.deepEqual(S.restore(S.backup(D)),D);
assert.throws(()=>S.normalize({...D,date:"2026-02-30"}));
assert.throws(()=>S.normalize({...D,date:"2026-13-01"}));
assert.throws(()=>S.normalize({...D,site:" "}));
assert.throws(()=>S.normalize({...D,work:" "}));
assert.throws(()=>S.normalize({...D,work:"x".repeat(4001)}));
assert.throws(()=>S.normalize({...D,work:"a\u0000b"}));
assert.throws(()=>S.normalize({...D,shift:"invalid"}));
assert.throws(()=>S.normalize({...D,x:"unknown"}));
assert.throws(()=>S.restore('{"schema":"wrong","record":{}}'));
assert.throws(()=>S.restore('{"schema":"site-diary/v1","record":null}'));
assert.throws(()=>S.restore("x".repeat(100001)));
assert.equal(S.normalize({...D,date:"2028-02-29"}).date,"2028-02-29");
process.stdout.write(S.csv({...D,site:' =SUM(1,2)',work:'Line 1, "quote"\nLine 2'}));
'''
   proc=subprocess.run(["node","-e",script,str(f),json.dumps(DEMO)],capture_output=True,text=True,check=True)
   rows=list(csv.reader(io.StringIO(proc.stdout.lstrip("\ufeff"))))
   self.assertEqual(len(rows),2);self.assertEqual(len(rows[0]),9)
   self.assertEqual(rows[1][1],"'=SUM(1,2)")
   self.assertEqual(rows[1][4],'Line 1, "quote"\nLine 2')
 def test_browser_packaged_backup_restore_download_print(self):
  binary=shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
  if not Path(binary).is_file():
   if os.getenv("GITHUB_ACTIONS"): self.fail("ChromeDriver required on hosted runner")
   self.skipTest("Local ChromeDriver unavailable")
  with zipfile.ZipFile(ZIP) as z: page=z.read("SiteDiary.html")
  for width,height in [(360,800),(820,1100),(1366,900)]:
   with self.subTest(width=width),tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp);html=folder/"SiteDiary.html";html.write_bytes(page)
    with driver(binary,width,height,folder) as command:
     command("/url",{"url":html.as_uri()})
     def js(script,*args):return command("/execute/sync",{"script":script,"args":list(args)})
     def locate(selector):return command("/element",{"using":"css selector","value":selector})[ELEMENT]
     def click(selector):command("/element/"+locate(selector)+"/click")
     self.assertEqual(js("return window.innerWidth"),width)
     self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
     click("#exportJson");self.assertIn("date",js("return document.querySelector('#status').textContent").lower())
     js("for(const [k,v] of Object.entries(arguments[0]))document.getElementById(k).value=v",DEMO)
     click("#exportJson")
     p=until(lambda:next((p for p in folder.glob("site-diary-*.json") if p.stat().st_size),None),"Backup missing")
     self.assertEqual(json.loads(p.read_text())["record"],DEMO)
     click("#exportCsv")
     c=until(lambda:next((p for p in folder.glob("site-diary-*.csv") if p.stat().st_size),None),"CSV missing")
     self.assertEqual(list(csv.reader(io.StringIO(c.read_text(encoding="utf-8-sig"))))[1][1],"DEMO-01")
     js("document.getElementById('work').value='';window.confirm=()=>true;")
     command("/element/"+locate("#importFile")+"/value",{"text":str(p),"value":list(str(p))})
     until(lambda:js("return document.getElementById('work').value") == DEMO["work"],"Backup not restored")
     js("window.print=()=>{window.printRequested=true}")
     click("#print")
     self.assertTrue(js("return window.printRequested"))
     self.assertIn(DEMO["work"],js("return document.getElementById('printFields').textContent"))
     bad=folder/"bad.json";bad.write_text('{"schema":"wrong"}')
     command("/element/"+locate("#importFile")+"/value",{"text":str(bad),"value":list(str(bad))})
     until(lambda:"Current draft kept" in js("return document.querySelector('#status').textContent"),"Bad backup not rejected")
     self.assertEqual(js("return document.getElementById('work').value"),DEMO["work"])
if __name__=="__main__":unittest.main()
