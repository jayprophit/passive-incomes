"""Exact package model and hosted browser workflow for the OP-092 free edition."""
import hashlib,io,json,os,re,shutil,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from html.parser import HTMLParser
from test_shiftbook_ui import driver,until,ELEMENT
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-092"
ZIP=P/"delivery/OP-092_Customization_Edition_v0.2.zip"
ORIGINAL=P/"OP-092_Original_Landing_Page_Kit.zip"

class StaticPage(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[];self.attrs=[]
 def handle_starttag(self,t,attrs):
  self.tags.append(t);self.attrs.extend(attrs)

class LandingCustomizer(unittest.TestCase):
 def test_package_exact_static_export_safety_and_draft_roundtrip(self):
  original=ORIGINAL.read_bytes();self.assertEqual(hashlib.sha256(original).hexdigest(),"e26842fefec634d22c5ccc8290e3830772286cb87bc9257639182bd088dfa033")
  raw=ZIP.read_bytes();doc=json.loads((ROOT/"products/evidence/batch-landing-customizer-manifest.json").read_text())
  self.assertEqual(doc["files"][str(ZIP.relative_to(ROOT))]["sha256"],hashlib.sha256(raw).hexdigest())
  with zipfile.ZipFile(ZIP) as z:
   self.assertEqual(set(z.namelist()),{"Customizer.html","START_HERE.txt","LICENSE.txt","original/"+ORIGINAL.name})
   self.assertEqual(z.read("original/"+ORIGINAL.name),original)
   for n in ["Customizer.html","START_HERE.txt","LICENSE.txt"]:self.assertEqual(z.read(n),(P/"customizer-source"/n).read_bytes())
   page=z.read("Customizer.html").decode()
  self.assertNotRegex(page,r'https?://|\bfetch\s*\(|XMLHttpRequest|localStorage')
  model=re.search(r'<script id="model">(.*?)</script>',page,re.S).group(1)
  with tempfile.TemporaryDirectory() as tmp:
   f=Path(tmp)/"model.cjs";f.write_text(model)
   s=r'''
const a=require("node:assert/strict"),M=require(process.argv[1]);
a.deepEqual(M.restore(M.backup(M.sample)),M.sample);
for(const bad of [{...M.sample,brand:" "},{...M.sample,headline:"x".repeat(121)},{...M.sample,intro:"abc\x00"},{...M.sample,palette:"url(evil)"},{...M.sample,extra:"bad"}])a.throws(()=>M.normalize(bad));
a.throws(()=>M.restore('{"schema":"wrong","draft":{}}'));
a.throws(()=>M.restore("x".repeat(65537)));
const malicious={...M.sample,brand:'Example <script>alert(1)</script>',intro:'<img src=x onerror="alert(1)">',footer:'</style><a href="javascript:alert(1)">x</a>',palette:"slate"};
a.deepEqual(M.restore(M.backup(malicious)),malicious);
const rendered=M.render(malicious);
a.ok(rendered.includes("&lt;script&gt;"));a.ok(rendered.includes("&lt;img"));a.ok(rendered.includes("&lt;/style&gt;"));
a.ok(!rendered.includes("<script>"));a.ok(!rendered.includes("<img"));a.ok(!rendered.includes('<a href="javascript:'));
function luminance(hex){const x=hex.slice(1).match(/../g).map(s=>parseInt(s,16)/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4);return x[0]*0.2126+x[1]*0.7152+x[2]*0.0722}
function contrast(x,y){const a=luminance(x),b=luminance(y);return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)}
for(const [palette,p] of Object.entries(M.palettes)){
 a.ok(M.render({...M.sample,palette}).includes(p.accent));
 for(const bg of [p.bg,p.hero,"#ffffff"])a.ok(contrast(p.ink,bg)>=4.5, palette+" text contrast");
 for(const bg of [p.bg,p.hero,"#ffffff"])a.ok(contrast(p.accent,bg)>=4.5,palette+" link contrast");
 a.ok(contrast("#ffffff",p.accent)>=4.5,palette+" button contrast");
}
process.stdout.write(rendered);
'''
   proc=subprocess.run(["node","-e",s,str(f)],capture_output=True,text=True,check=True)
   exported=proc.stdout
   self.assertIn((ROOT/"LICENSE").read_text(),exported)
   parser=StaticPage();parser.feed(exported)
   self.assertNotIn("script",parser.tags);self.assertNotIn("form",parser.tags);self.assertNotIn("img",parser.tags)
   self.assertEqual(parser.tags.count("h1"),1)
   self.assertTrue(all(v.startswith("#") for k,v in parser.attrs if k=="href"))
   self.assertFalse(any(k.startswith("on") or k=="src" for k,v in parser.attrs))
 def test_hosted_browser_preview_download_keyboard_and_restore(self):
  binary=shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
  if not Path(binary).is_file():
   if os.getenv("GITHUB_ACTIONS"):self.fail("ChromeDriver required on hosted runner")
   self.skipTest("Local ChromeDriver unavailable")
  with zipfile.ZipFile(ZIP) as z: page=z.read("Customizer.html")
  for width,height in [(360,800),(820,1100),(1366,900)]:
   with self.subTest(width=width),tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp);html=folder/"Customizer.html";html.write_bytes(page)
    with driver(binary,width,height,folder) as command:
     command("/url",{"url":html.as_uri()})
     def js(script,*args):return command("/execute/sync",{"script":script,"args":list(args)})
     def locate(selector):return command("/element",{"using":"css selector","value":selector})[ELEMENT]
     def click(selector):command("/element/"+locate(selector)+"/click")
     def frame():command("/frame",{"id":{ELEMENT:locate("#preview")}})
     def top():command("/frame",{"id":None})
     self.assertEqual(js("return window.innerWidth"),width)
     self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
     frame();until(lambda:js("return document.querySelector('h1')?.textContent")=="Keep the work that matters in view.","Preview not loaded");top()
     js("document.getElementById('headline').value=''");click("#exportHtml")
     self.assertIn("headline",js("return document.getElementById('status').textContent"))
     headline="Demo <script>alert(1)</script>";js("document.getElementById('headline').value=arguments[0];document.getElementById('brand').value='DEMO PROJECT';document.getElementById('palette').value='earth'",headline)
     click("#previewButton");frame()
     until(lambda:js("return document.querySelector('h1')?.textContent")==headline,"Edited preview not loaded")
     self.assertFalse(js("return !!document.querySelector('script')"));top()
     click("#backup");backup=until(lambda:next((p for p in folder.glob("fieldnote-draft*.json") if p.stat().st_size),None),"Draft missing")
     self.assertEqual(json.loads(backup.read_text())["draft"]["headline"],headline)
     click("#exportHtml");export=until(lambda:next((p for p in folder.glob("fieldnote-page*.html") if p.stat().st_size),None),"Static HTML missing")
     htmltext=export.read_text();self.assertIn("&lt;script&gt;",htmltext);self.assertIn((ROOT/"LICENSE").read_text(),htmltext)
     js("window.confirm=()=>true;document.getElementById('headline').value='Changed'")
     command("/element/"+locate("#importFile")+"/value",{"text":str(backup),"value":list(str(backup))})
     until(lambda:js("return document.getElementById('headline').value")==headline,"Draft not reopened")
     bad=folder/"bad.json";bad.write_text('{"schema":"wrong"}')
     command("/element/"+locate("#importFile")+"/value",{"text":str(bad),"value":list(str(bad))})
     until(lambda:"Current edits kept" in js("return document.getElementById('status').textContent"),"Bad draft not rejected")
     self.assertEqual(js("return document.getElementById('headline').value"),headline)
     command("/url",{"url":export.as_uri()})
     self.assertEqual(js("return document.querySelector('h1').textContent"),headline)
     self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
     self.assertEqual(js("return document.querySelectorAll('script,form,img').length"),0)
     # Real keyboard Tab + Enter on internal links (skip link first).
     command("/actions",{"actions":[{"type":"key","id":"keyboard","actions":[{"type":"keyDown","value":"\ue004"},{"type":"keyUp","value":"\ue004"}]}]})
     self.assertEqual(js("return document.activeElement.getAttribute('href')"),"#main")
     command("/actions",{"actions":[{"type":"key","id":"keyboard","actions":[{"type":"keyDown","value":"\ue007"},{"type":"keyUp","value":"\ue007"}]}]})
     self.assertEqual(js("return location.hash"),"#main")
     click("a.button");self.assertEqual(js("return location.hash"),"#details")
if __name__=="__main__":unittest.main()
