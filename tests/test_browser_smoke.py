"""Optional native Chrome smoke tests; a missing binary is explicitly skipped."""
import shutil, subprocess, tempfile, unittest, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CHROME=shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium-browser")
@unittest.skipUnless(CHROME,"No native Chrome executable found")
class NativeBrowserSmoke(unittest.TestCase):
    def browser(self,oid,filename,assertion):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp); p=next((ROOT/"products"/oid).glob(oid+"_*.zip"))
            with zipfile.ZipFile(p) as z:z.extractall(d)
            html=d/filename;source=html.read_text()
            hook='<script>try{'+assertion+';document.documentElement.setAttribute("data-smoke","PASS")}catch(e){document.documentElement.setAttribute("data-smoke","FAIL: "+e.message)}</script>'
            self.assertIn("</body>",source)
            html.write_text(source.replace("</body>",hook+"</body>",1))
            r=subprocess.run([CHROME,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--disable-background-networking","--disable-sync","--no-first-run","--no-default-browser-check","--host-resolver-rules=MAP * ~NOTFOUND","--user-data-dir="+str(d/"profile"),"--window-size=800,900","--dump-dom",html.as_uri()],capture_output=True,text=True,timeout=45)
            self.assertEqual(r.returncode,0,r.stderr[-2000:])
            self.assertIn('data-smoke="PASS"',r.stdout,r.stdout[-3000:])
    def test_savings_native_browser(self):
        self.browser("OP-748","index.html","if(document.querySelector('#balance').textContent==='—')throw Error('No initial result');document.querySelector('#rate').value='0';document.querySelector('#calc').dispatchEvent(new Event('submit',{cancelable:true}));if(document.querySelector('#balance').textContent!=='2,200')throw Error('Unexpected balance');document.querySelector('#months').value='-1';document.querySelector('#calc').dispatchEvent(new Event('submit',{cancelable:true}));if(document.querySelector('#balance').textContent!=='—')throw Error('Invalid input accepted')")
    def test_search_native_browser(self):
        self.browser("OP-794","index.html","document.querySelector('#query').value='version';document.querySelector('#query').dispatchEvent(new Event('input'));if(document.querySelector('#count').textContent!=='1 matching articles'||!document.querySelector('#results').textContent.includes('Troubleshoot'))throw Error('Search failed')")
    def test_ui_native_browser(self):
        self.browser("OP-094","demo.html","document.querySelector('#title').value='<b>Task</b>';document.querySelector('#example').dispatchEvent(new Event('submit',{cancelable:true}));let p=document.querySelector('#message');if(p.textContent!=='Preview: <b>Task</b>'||p.querySelector('b'))throw Error('Unsafe preview')")
    def test_previous_bond_native_browser(self):
        self.browser("OP-743","index.html","for(const [k,v] of Object.entries({face:1000,coupon:4,frequency:2,years:2,price:1000}))document.getElementById(k).value=String(v);document.querySelector('#scenario').dispatchEvent(new Event('submit',{cancelable:true}));if(document.querySelector('#out-total').textContent!=='1,080.00')throw Error('Incorrect coupon result')")
    def test_rental_occupancy_native_browser(self):
        self.browser("OP-755","index.html","if(document.querySelector('#net').textContent==='—')throw Error('No initial result');for(const [k,v] of Object.entries({rent:1000,occupancy:50,monthlyFixed:100,monthlyOccupied:50,annualOther:100}))document.querySelector('#'+k).value=String(v);document.querySelector('#calc').dispatchEvent(new Event('submit',{cancelable:true}));if(document.querySelector('#net').textContent!=='4,400')throw Error('Wrong net');document.querySelector('#occupancy').value='101';document.querySelector('#calc').dispatchEvent(new Event('submit',{cancelable:true}));if(document.querySelector('#net').textContent!=='—')throw Error('Invalid occupancy accepted')")
    def test_offer_preview_filter_native_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);p=d/"index.html";source=(ROOT/"commercial/offer-previews/index.html").read_text()
            hook="""<script>try{document.querySelector('[data-filter=Creator]').click();if(document.querySelector('#count').textContent!=='1 previews'||document.querySelectorAll('article:not([hidden])').length!==1||!document.querySelector('article:not([hidden]) a').hasAttribute('download'))throw Error('Filter failed');document.querySelector('[data-filter=all]').click();if(document.querySelectorAll('article:not([hidden])').length!==8)throw Error('Reset failed');document.documentElement.setAttribute('data-smoke','PASS')}catch(e){document.documentElement.setAttribute('data-smoke','FAIL: '+e.message)}</script>"""
            p.write_text(source.replace("</body>",hook+"</body>",1))
            r=subprocess.run([CHROME,"--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage","--disable-background-networking","--disable-sync","--no-first-run","--no-default-browser-check","--host-resolver-rules=MAP * ~NOTFOUND","--user-data-dir="+str(d/"profile"),"--window-size=800,900","--dump-dom",p.as_uri()],capture_output=True,text=True,timeout=45)
            self.assertEqual(r.returncode,0,r.stderr[-2000:])
            self.assertIn('data-smoke="PASS"',r.stdout,r.stdout[-3000:])
