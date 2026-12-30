"""Use ChromeDriver with network resolution blocked for the file-based exercise."""
import csv
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from zipfile import ZipFile

from test_fieldlab import running
from test_shiftbook_ui import driver, ELEMENT, until
from test_staybook import FILES, sb

EXPECTED = {"OP-212":"GBP 146.13","OP-213":"Need review1","OP-214":"Still out1",
            "OP-215":"2028-03-04","OP-216":"GBP 40.00"}


class StaybookBrowser(unittest.TestCase):
    def test_delivered_pages(self):
        binary = shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
        if not Path(binary).is_file():
            if os.getenv("GITHUB_ACTIONS"):
                self.fail("ChromeDriver required on hosted runner")
            self.skipTest("Local ChromeDriver unavailable")
        for width,height in ((360,800),(820,1100),(1366,900)):
            with self.subTest(width=width), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                with driver(binary,width,height,folder) as command:
                    for code,path in FILES.items():
                        src = folder/code
                        with ZipFile(path) as z:
                            for name in ("index.html","server.py","forms.json"):
                                z.extract(name,src)
                        command("/url",{"url":(src/"index.html").as_uri()})
                        self.exercise(command,folder,code,width)
                if width == 1366:
                    with driver(binary,width,height,folder,allow_loopback=True) as command:
                        with running(folder/sb.SUITE) as url:
                            command("/url",{"url":url+"/"})
                            self.exercise(command,folder,sb.SUITE,width,archive=True)

    def exercise(self,command,folder,code,width,archive=False):
        def js(script,*args):
            return command("/execute/sync",{"script":script,"args":list(args)})
        def element(selector):
            return command("/element",{"using":"css selector","value":selector})[ELEMENT]
        def click(selector):
            command("/element/"+element(selector)+"/click")
        def text(name):
            return js("return document.getElementById(arguments[0]).textContent",name)
        def value(name,v):
            js("document.getElementById(arguments[0]).value=arguments[1]", "f-"+name,v)
        def layout():
            self.assertEqual(js("return window.innerWidth"),width)
            self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
        def download(name):
            p = folder/name
            return until(lambda:p if p.is_file() and p.stat().st_size else None,"Missing "+name)
        layout()
        click("#demo")
        self.assertFalse(js("return document.getElementById('badge').hidden"))
        if code != sb.SUITE:
            self.assertTrue(js("return document.getElementById('tabs').hidden"))
            self.assertIn(EXPECTED[code],text("metrics"))
            click(".edit")
            layout()
            click("#cancel")
            return
        if archive:
            until(lambda:not js("return document.getElementById('local').hidden"),"No local service")
            click("#store")
            until(lambda:"Snapshot #1 saved" in text("notice"),"Save failed")
            command("/refresh")
            until(lambda:"Quay-4" in text("versions"),"Archive missing")
            click("#restore")
            until(lambda:"GBP 146.13" in text("metrics"),"Restore failed")
            click("#tab-OP-216")
            self.assertIn("GBP 40.00",text("metrics"))
            print("Staybook Chrome archive save and restore passed")
            return
        for key,expected in EXPECTED.items():
            click("#tab-"+key)
            self.assertIn(expected,text("metrics"))
            layout()
        click("#export")
        with download("OP-216-Quay-4.csv").open(encoding="utf-8-sig",newline="") as f:
            statement = list(csv.reader(f))
        self.assertEqual(statement[-1][-2:],["-6.13","40.00"])
        self.assertEqual(statement[1][:3],["Practice","Quay-4","GBP"])
        click("#save")
        backup = download("Staybook-Quay-4.json")
        self.assertEqual(json.loads(backup.read_bytes()),sb.example(sb.SUITE))
        command("/refresh")
        command("/element/"+element("#open")+"/value",{"text":str(backup)})
        until(lambda:"GBP 146.13" in text("metrics"),"JSON reopen failed")
        click(".edit")
        value("until","2028-03-04")
        click("#apply")
        self.assertIn("Check S01",text("detail"))
        self.assertIn("174.19",text("metrics"))
        click("#undo")
        self.assertEqual(text("detail"),"")
        click("#tab-OP-214")
        click("#add")
        for k,v in dict(id="K5",day="2028-03-05",time="11:42",item="Fob",
                        holder="H1",action="Return",qty="2").items():
            value(k,v)
        click("#apply")
        self.assertIn("returns more",text("error"))
        value("qty","1")
        click("#apply")
        self.assertIn("Still out0",text("metrics"))
        command("/refresh")
        click("#add")
        for k,v in dict(id="R1",day="2028-01-31",until="2028-02-02",basis="Night",rate="40.01").items():
            value(k,v)
        click("#apply")
        click(".transfer")
        self.assertIn("GBP 80.02",text("metrics"))
        click("#tab-OP-212")
        click(".transfer")
        self.assertEqual(text("count"),"1 entry")
        self.assertIn("GBP 80.02",text("metrics"))
        self.assertTrue(js("return document.getElementById('badge').hidden"))
        layout()
        print("Staybook Chrome",width,"px, all six editions, sheet checks, edits, exports, reopen and charge transfer passed")
