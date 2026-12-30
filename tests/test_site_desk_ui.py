"""Use the published ZIP members in offline Chrome and exercise the optional loopback edition."""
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
from test_site_desk import FILES, BUNDLE, JOBS, REPORTS, PEOPLE, ASSETS, desk


class SiteDeskBrowser(unittest.TestCase):
    def test_browser_workflows(self):
        binary=shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
        if not Path(binary).is_file():
            if os.getenv("GITHUB_ACTIONS"):
                self.fail("ChromeDriver required on hosted runner")
            self.skipTest("Local ChromeDriver unavailable")
        for width,height in ((360,800),(820,1100),(1366,900)):
            with self.subTest(width=width), tempfile.TemporaryDirectory() as tmp:
                folder=Path(tmp)
                with driver(binary,width,height,folder) as command:
                    for code,path in FILES.items():
                        src=folder/code
                        with ZipFile(path) as z:
                            for name in z.namelist():
                                if name in ("index.html","server.py","forms.json","validation.py") or name.startswith("practice/"):
                                    z.extract(name,src)
                        command("/url",{"url":(src/"index.html").as_uri()})
                        self.exercise(command,code,folder,width)
                if width==1366:
                    with driver(binary,width,height,folder,allow_loopback=True) as command:
                        with running(folder/BUNDLE) as url:
                            command("/url",{"url":url+"/"})
                            self.exercise(command,BUNDLE,folder,width,True)

    def exercise(self,command,code,folder,width,local=False):
        def js(script,*args):
            return command("/execute/sync",{"script":script,"args":list(args)})
        def elem(sel):
            return command("/element",{"using":"css selector","value":sel})[ELEMENT]
        def click(sel):
            command("/element/"+elem(sel)+"/click")
        def upload(sel,path):
            command("/element/"+elem(sel)+"/value",{"text":str(path)})
        def text(key):
            return js("return document.getElementById(arguments[0]).textContent",key)
        def value(key,v):
            js("let i=document.getElementById(arguments[0]);i.value=arguments[1];i.dispatchEvent(new Event('change'));",key,v)
        def download(name):
            p=folder/name
            return until(lambda:p if p.exists() and p.stat().st_size else None,"Missing "+name)
        def layout():
            self.assertEqual(js("return window.innerWidth"),width)
            self.assertLessEqual(js("return document.documentElement.scrollWidth"),width)
        layout()
        click("#demo")
        self.assertIn("Example",text("stamp"))
        expected={JOBS:"60%",REPORTS:"R-1",PEOPLE:"P9",ASSETS:"A-7"}
        if code!=BUNDLE:
            self.assertIn(expected[code],text("records"))
            click(".edit")
            layout()
            click("#cancel")
            return
        if local:
            until(lambda:not js("return document.getElementById('archive').hidden"),"Service not ready")
            click("#store")
            until(lambda:"Snapshot #1 saved" in text("status"),"Snapshot not persisted")
            command("/refresh")
            until(lambda:"Demo-41" in text("versions"),"No local version")
            click("#restore")
            until(lambda:"60%" in text("records"),"Snapshot not restored")
            self.assertIn("H-1",text("links"))
            print("Site Desk Chrome local save, reload and restore passed")
            return
        for k,s in expected.items():
            click("#tab-"+k)
            self.assertIn(s,text("records"))
            layout()
        self.assertIn("History",text("records"))
        click("#tab-"+REPORTS)
        value("filter","due")
        self.assertIn("2 of 3",text("count"))
        click("#export")
        with download("OP-196-Demo-41.csv").open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.reader(f))
        self.assertEqual([r[3] for r in rows[1:]],["R-1","R-2"])
        click("#save")
        path=download("SiteDesk-Demo-41.json")
        self.assertEqual(json.loads(path.read_bytes()),desk.configuration(BUNDLE)["example"])
        command("/refresh")
        upload("#open",path)
        until(lambda:"60%" in text("records"),"Open backup")
        click(".edit")
        value("f-done","21")
        click("#apply")
        self.assertIn("exceed",text("error"))
        value("f-done","15")
        click("#apply")
        self.assertIn("75%",text("records"))
        click("#undo")
        self.assertIn("60%",text("records"))
        click("#clearHire")
        self.assertEqual(text("links"),"")
        upload("#hire",folder/BUNDLE/"practice/hire.json")
        until(lambda:"H-1" in text("links"),"Hire import")
        click("#tab-"+REPORTS)
        upload("#diary",folder/BUNDLE/"practice/diary.json")
        until(lambda:not js("return document.getElementById('editor').hidden"),"Diary draft")
        self.assertEqual(js("return document.getElementById('f-job').value"),"J-41")
        self.assertEqual(js("return document.getElementById('f-detail').value"),"Check the remaining eight bay labels.")
        for key,v in [("id","R-4"),("owner","L2"),("due","2027-02-16")]:
            value("f-"+key,v)
        click("#apply")
        self.assertIn("4 of 4",text("count"))
        click("#tab-"+JOBS)
        self.assertIn("Open reports3",text("records"))
        layout()
        print("Site Desk Chrome",width,"px, five editions, edits, undo, CSV, JSON, hire and diary imports passed")
