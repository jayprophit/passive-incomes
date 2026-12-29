"""Use actual Chrome downloads and the extracted Field Lab pages without an external network."""
import csv
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from xml.etree import ElementTree as ET
import zipfile

from test_fieldlab import FILES, running
from test_shiftbook_ui import driver, ELEMENT, until


class FieldBrowser(unittest.TestCase):
    def test_both_offline_tools(self):
        binary = shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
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
                        with zipfile.ZipFile(path) as z:
                            for name in ("index.html","server.py","product.txt"):
                                z.extract(name,src)
                        command("/url",{"url":(src/"index.html").as_uri()})
                        self.exercise(command,folder,code,width,False)
                if width==1366:
                    with driver(binary,width,height,folder,allow_loopback=True) as command:
                        for code in FILES:
                            with running(folder/code) as base:
                                command("/url",{"url":base+"/"})
                                self.exercise(command,folder,code,width,True)

    def exercise(self,command,folder,code,width,online):
        def js(script,*args):
            return command("/execute/sync",{"script":script,"args":list(args)})
        def read(expr):
            return js("return "+expr)
        def elem(key):
            return command("/element",{"using":"css selector","value":"#"+key})[ELEMENT]
        def click(key):
            command("/element/"+elem(key)+"/click")
        def setval(key,value):
            js("let el=document.getElementById(arguments[0]);el.value=arguments[1];"
               "el.dispatchEvent(new Event('input'));",key,value)
        def file(name):
            p=folder/name
            return until(lambda:p if p.exists() and p.stat().st_size else None,"Missing "+name)
        def layout():
            self.assertEqual(read("window.innerWidth"),width)
            self.assertLessEqual(read("document.documentElement.scrollWidth"),width)
        def text(key):
            return js("return document.getElementById(arguments[0]).textContent",key)
        layout()
        click("example")
        focus="name0" if code=="OP-096" else "drop0"
        expect="A & <B>" if code=="OP-096" else "24"
        if code=="OP-096":
            setval("name0",expect)
            setval("name3","Purple sprouting")
            self.assertEqual(read("document.querySelectorAll('#LETTERING text').length"),6)
        else:
            self.assertIn("60 mm at 180 mm",text("summary"))
            self.assertIn("mean 25.0 mm · range 3 mm",text("bars"))
        layout()
        if online:
            until(lambda:not read("document.getElementById('archive').hidden"),"Archive did not connect")
            click("store")
            until(lambda:"saved" in text("notice"),"Snapshot missing")
            command("/refresh")
            until(lambda:not read("document.getElementById('load').disabled||document.getElementById('archive').hidden"),
                  "Version history missing")
            click("load")
        else:
            click("export")
            if code=="OP-096":
                svg=ET.parse(file("Plotmarks.svg")).getroot()
                self.assertEqual(svg.get("width"),"210mm")
                self.assertEqual(len(svg.findall(".//{*}polygon")),6)
                self.assertEqual(svg.findall(".//{*}text")[0].text,expect)
                self.assertEqual(len(svg.findall(".//{*}script")),0)
                self.assertEqual(svg.findall(".//{*}text")[3].get("textLength"),"36")
            else:
                with file("Bridge-180.csv").open(newline="") as f:
                    rows=list(csv.reader(f))
                self.assertEqual(rows[1],["practice","180","0","24","27","24","25.0","3"])
                self.assertEqual(rows[3][-2:],["6.0","2"])
            click("backup")
            backup=file(code+".json")
            self.assertEqual(json.loads(backup.read_text())["product"],code)
            click("empty")
            self.assertEqual(read(f"document.getElementById('{focus}').value"),"")
            command("/element/"+elem("restore")+"/value",{"text":str(backup)})
        until(lambda:read(f"document.getElementById('{focus}').value")==expect,"Project did not restore")
        if code=="OP-105":
            js("let s=document.getElementById('span');s.value='120';s.dispatchEvent(new Event('change'))")
            self.assertEqual(read("document.getElementById('span').value"),"180")
            setval("drop0","-1")
            self.assertTrue(read("document.getElementById('export').disabled"))
            setval("drop0","")
            self.assertIn("8 of 9",text("summary"))
            for i in range(9):
                setval("drop"+str(i),"0")
            self.assertIn("Equal lowest mean",text("summary"))
            self.assertIn("Sample data",text("sample"))
            click("empty")
            self.assertEqual(text("sample"),"")
        layout()
        print("Field Lab",code,width,"px passed","local archive" if online else "offline export and restore")
