"""Actual OP-307 packaged model and browser workflow, no remote service."""
import csv,hashlib,io,json,os,re,shutil,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from test_shiftbook_ui import driver,until,ELEMENT
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-307"
ZIP=P/"OP-307_Equipment_Hire_Board.zip"
D={"ref":"HIRE-001","item":"Demo equipment","site":"JOB-001","quantity":2,"start":"2026-12-20","due":"2026-12-29","state":"planned","issued":"","returned":"","notes":"Synthetic record"}

class EquipmentHire(unittest.TestCase):
 def test_exact_zip_and_model(self):
  raw=ZIP.read_bytes();m=json.loads((ROOT/"products/evidence/batch-equipment-hire-manifest.json").read_text())
  self.assertEqual(m["files"][str(ZIP.relative_to(ROOT))]["sha256"],hashlib.sha256(raw).hexdigest())
  with zipfile.ZipFile(ZIP) as z:
   self.assertEqual(set(z.namelist()),{"EquipmentHire.html","README.txt","LICENSE.txt"})
   for name in z.namelist():self.assertEqual(z.read(name),(P/"source"/name).read_bytes())
   page=z.read("EquipmentHire.html").decode()
  self.assertNotRegex(page,r'https?://|\bfetch\s*\(|XMLHttpRequest|localStorage')
  model=re.search(r'<script id="model">(.*?)</script>',page,re.S).group(1)
  with tempfile.TemporaryDirectory() as tmp:
   f=Path(tmp)/"model.cjs";f.write_text(model)
   s=r'''
const a=require("node:assert/strict"),M=require(process.argv[1]),D=JSON.parse(process.argv[2]);
let rows=M.save([],D);a.deepEqual(rows,[D]);a.deepEqual(M.restore(M.backup(rows)),rows);
a.throws(()=>M.save(rows,{...D,ref:"hire-001"}));
let out={...D,state:"out",issued:"2026-12-20"};
rows=M.save(rows,out,D.ref);a.deepEqual(rows,[out]);
a.equal(M.flag(out,"2026-12-29"),"Due today");a.equal(M.flag(out,"2026-12-30"),"Overdue");
a.equal(M.flag(out,"2026-12-19"),"Issue after review date");
a.equal(M.view(rows,"2026-12-30","overdue").length,1);
a.equal(M.view(rows,"2026-12-29","overdue").length,0);
let returned={...out,state:"returned",returned:"2026-12-30"};
a.equal(M.flag(returned,"2026-12-30"),"Returned after due date");
a.equal(M.flag(returned,"2026-12-29"),"Return after review date");
a.deepEqual(M.remove(rows,D.ref),[]);
for(const bad of [{...D,quantity:0},{...D,quantity:1.2},{...D,quantity:true},{...D,quantity:10000},{...D,start:"2026-02-30"},{...D,due:"2026-12-19"},{...D,issued:"2026-12-20"},{...out,issued:""},{...out,returned:"2026-12-21"},{...returned,returned:"2026-12-19"},{...D,ref:"bad ref"},{...D,site:" "},{...D,notes:"x".repeat(1001)},{...D,notes:"a\x00b"},{...D,extra:1}])a.throws(()=>M.normalize(bad));
a.throws(()=>M.restore('{"schema":"wrong","records":[]}'));
a.throws(()=>M.restore(M.backup(rows).replace("HIRE-001","bad ref")));
a.throws(()=>M.save(rows,D,"missing"));
a.throws(()=>M.remove(rows,"missing"));
a.throws(()=>M.view(rows,"2026-02-31"));
a.throws(()=>M.validate(Array.from({length:201},(_,i)=>({...D,ref:"H-"+i}))));
a.throws(()=>M.validate(Array.from({length:200},(_,i)=>({...D,ref:"H-"+i,notes:"😀".repeat(500),item:"😀".repeat(60),site:"😀".repeat(40)}))));
a.equal(M.validate(Array.from({length:200},(_,i)=>({...D,ref:"H-"+i}))).length,200);
process.stdout.write(M.csv([{...returned,item:'=SUM(1,2)',notes:'Quote "on site"\nsecond'}],"2026-12-30"));
'''
   proc=subprocess.run(["node","-e",s,str(f),json.dumps(D)],capture_output=True,text=True,check=True)
   rows=list(csv.reader(io.StringIO(proc.stdout.lstrip("\ufeff"))))
   self.assertEqual(len(rows),2);self.assertEqual(len(rows[0]),12)
   self.assertEqual(rows[1][1],"'=SUM(1,2)")
   self.assertEqual(rows[1][9],'Quote "on site"\nsecond')
   self.assertEqual(rows[1][11],"Returned after due date")
 def test_browser_hire_lifecycle_exports_restore(self):
  binary=shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
  if not Path(binary).is_file():
   if os.getenv("GITHUB_ACTIONS"):self.fail("ChromeDriver required on hosted runner")
   self.skipTest("Local ChromeDriver unavailable")
  with zipfile.ZipFile(ZIP) as z:page=z.read("EquipmentHire.html")
  for width,height in [(360,800),(820,1100),(1366,900)]:
   with self.subTest(width=width),tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp);html=folder/"EquipmentHire.html";html.write_bytes(page)
    with driver(binary,width,height,folder) as command:
     command("/url",{"url":html.as_uri()})
     def js(script,*args): return command("/execute/sync",{"script":script,"args":list(args)})
     def locate(selector): return command("/element",{"using":"css selector","value":selector})[ELEMENT]
     def click(selector):command("/element/"+locate(selector)+"/click")
     def fill(r):js("for(const [k,v] of Object.entries(arguments[0]))document.getElementById(k).value=String(v)",r)
     self.assertEqual(js("return window.innerWidth"),width)
     self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
     click("#save");self.assertIn("hire reference",js("return document.querySelector('#status').textContent").lower())
     fill(D);click("#save")
     self.assertIn("HIRE-001",js("return document.getElementById('board').textContent"))
     fill(dict(D,ref="hire-001"))
     click("#save");self.assertIn("Duplicate",js("return document.getElementById('status').textContent"))
     click(".card button");js("document.getElementById('state').value='out';document.getElementById('issued').value='2026-12-20'")
     click("#save")
     js("document.getElementById('asOf').value='2026-12-30';document.getElementById('asOf').dispatchEvent(new Event('change'));document.getElementById('filter').value='overdue';document.getElementById('filter').dispatchEvent(new Event('change'))")
     self.assertIn("Overdue",js("return document.querySelector('.card').textContent"))
     click("#backup");p=until(lambda:next((p for p in folder.glob("equipment-hire-backup*.json") if p.stat().st_size),None),"Backup not downloaded")
     self.assertEqual(json.loads(p.read_text())["records"][0]["state"],"out")
     click("#csv");c=until(lambda:next((p for p in folder.glob("equipment-hire-records*.csv") if p.stat().st_size),None),"CSV not downloaded")
     self.assertEqual(list(csv.reader(io.StringIO(c.read_text(encoding="utf-8-sig"))))[1][11],"Overdue")
     js("window.confirm=()=>true;window.print=()=>{window.printRequested=true}")
     click("#print");self.assertTrue(js("return window.printRequested"))
     click(".card button:nth-child(2)")
     self.assertEqual(js("return document.querySelectorAll('.card').length"),0)
     command("/element/"+locate("#importFile")+"/value",{"text":str(p),"value":list(str(p))})
     until(lambda:js("return document.querySelectorAll('.card').length")==1,"Backup not restored")
     bad=folder/"bad.json";bad.write_text('{"schema":"wrong"}')
     command("/element/"+locate("#importFile")+"/value",{"text":str(bad),"value":list(str(bad))})
     until(lambda:"Current board kept" in js("return document.getElementById('status').textContent"),"Bad backup not rejected")
     self.assertEqual(js("return document.querySelectorAll('.card').length"),1)
if __name__=="__main__":unittest.main()
