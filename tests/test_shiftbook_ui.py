"""Exercise the packaged, offline page with synthetic data in the portfolio's Chrome runner."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/"products/OP-190"
CHECKS = r"""
<script>
(async()=>{
  const check=(test,name)=>{if(!test)throw Error(name)};
  const result=(s)=>document.documentElement.setAttribute('data-shiftbook-result',s);
  try{
    check(!$('add').disabled,'page initialisation');
    $('demo').click();
    check($('count').textContent==='6'&&$('paid').textContent==='41h'&&$('ot').textContent==='9h','example');
    check($('gross').textContent==='£819.00','worked gross');
    const layout=()=>check(document.documentElement.scrollWidth<=innerWidth,'page overflow '+innerWidth);
    for(const unit of ['month','quarter','four','year','week']){
      $('span').value=unit;
      $('span').dispatchEvent(new Event('change'));
      layout();
    }
    $('exitDemo').click();
    check($('count').textContent==='0','demo isolation');
    $('add').click();
    check($('editor').open&&$('editor').scrollWidth<=$('editor').clientWidth,'edit layout');
    for(const [id,value] of Object.entries({site:'West <b>yard</b>',date:'2026-12-31',state:'worked',
      start:'19:00',kind:'night',rate:'18',breakMin:'30',after:'8',factor:'150',distance:'15.5',cost:'32'}))$(id).value=value;
    $('ten').click();check($('end').value==='05:00','10h');
    $('twelve').click();check($('end').value==='07:00'&&$('estimate').textContent.includes('£238.50'),'12h');
    $('save').click();
    for(let i=0;i<100&&$('editor').open;i++)await new Promise(resolve=>setTimeout(resolve,10));
    check(!$('editor').open&&$('gross').textContent==='£238.50'&&$('miles').textContent==='15.5 mi','commit '+$('formError').textContent);
    check(!$('rows').querySelector('b')&&$('rows').textContent.includes('<b>yard</b>'),'literal label');
    check(JSON.parse(localStorage.getItem('shiftbook-v1')).shifts.length===1,'persist');
    $('rows').querySelector('button').click();$('state').value='planned';$('save').click();
    for(let i=0;i<100&&$('editor').open;i++)await new Promise(resolve=>setTimeout(resolve,10));
    check($('gross').textContent==='£0.00'&&$('plannedLine').textContent.includes('£238.50'),'planned pay');
    $('reports').click();check($('reportCode').length===13,'report choices');$('closeReports').click();
    $('data').click();check($('info').textContent.includes('1 shift ·'),'backup');$('closeData').click();
    layout();
    result('PASS');
  }catch(e){result('FAIL '+e.message)}
})();
</script>
"""


class ShiftbookUI(unittest.TestCase):
    def test_portable_page(self):
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        if not chrome or subprocess.run([chrome, "--version"], capture_output=True).returncode:
            if os.environ.get("GITHUB_ACTIONS"):
                self.fail("Chrome unavailable on hosted runner")
            self.skipTest("No functioning Chrome binary for a native render")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with zipfile.ZipFile(next(APP.glob("OP-190_*.zip"))) as z:
                page = z.read("Shiftbook.html").decode()
            html = folder/"check.html"
            html.write_text(page.replace("</body>", CHECKS+"</body>"), encoding="utf-8")
            for width, height in [(360,800),(820,1100),(1366,900)]:
                with self.subTest(width=width):
                    cmd = [chrome, "--headless","--no-sandbox","--disable-dev-shm-usage","--disable-gpu",
                           "--no-first-run","--disable-background-networking","--host-resolver-rules=MAP * ~NOTFOUND",
                           "--user-data-dir="+str(folder/f"profile-{width}"),f"--window-size={width},{height}",
                           "--virtual-time-budget=6500","--dump-dom",html.as_uri()]
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
                    self.assertEqual(r.returncode, 0, r.stderr[-800:])
                    self.assertTrue('data-shiftbook-result="PASS"' in r.stdout, r.stdout[:420])
