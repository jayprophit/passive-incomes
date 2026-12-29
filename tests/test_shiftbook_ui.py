"""Run the unmodified package in Chrome with real storage and download events."""
from contextlib import contextmanager
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

APP = Path(__file__).resolve().parents[1]/"products/OP-190"
ELEMENT = "element-6066-11e4-a52e-4f735466cecf"


def until(probe, message, seconds=12):
    """Virtual browser time can advance before the storage lock is granted."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = probe()
        if value:
            return value
        time.sleep(.05)
    raise AssertionError(message)


@contextmanager
def driver(executable, width, height, folder, *, allow_loopback=False):
    """Block network resolution. Only the local-service tests opt in to IPv4 loopback."""
    log = folder/"driver.log"
    with log.open("w") as stream:
        process = subprocess.Popen([executable, "--port=0"], stdout=stream, stderr=stream)
    try:
        def started():
            out = log.read_text()
            if process.poll() is not None:
                raise RuntimeError(out[-500:])
            return re.search(r"started successfully on port (\d+)", out)
        port = until(started, "ChromeDriver failed to start").group(1)
        endpoint = "http://127.0.0.1:"+port

        def command(path, payload=None, method="POST"):
            raw = json.dumps(payload or {}).encode() if method == "POST" else None
            request = Request(endpoint+path, data=raw, method=method, headers={"Content-Type":"application/json"})
            try:
                with urlopen(request, timeout=25) as response:
                    return json.load(response)["value"]
            except HTTPError as error:
                raise AssertionError(error.read().decode()[:850]) from error

        rules="--host-resolver-rules=MAP * ~NOTFOUND"
        if allow_loopback:
            rules += ", EXCLUDE 127.0.0.1"
        options = {
            "args":["--headless","--disable-dev-shm-usage","--disable-background-networking",
                    "--no-first-run","--window-size=1440,1100",rules],
            "mobileEmulation":{"deviceMetrics":{"width":width, "height":height, "pixelRatio":1,
                                                 "mobile":width < 1000, "touch":width < 1000}},
            "prefs":{"download.default_directory":str(folder), "download.prompt_for_download":False,
                     "profile.default_content_setting_values.automatic_downloads":1},
        }
        settings = {"browserName":"chrome","goog:chromeOptions":options}
        session = command("/session", {"capabilities":{"alwaysMatch":settings}})
        endpoint += "/session/"+session["sessionId"]
        try:
            yield command
        finally:
            command("", method="DELETE")
    finally:
        process.terminate()
        process.wait(timeout=10)


class ShiftbookUI(unittest.TestCase):
    def test_portable_page(self):
        binary = shutil.which("chromedriver") or str(Path(os.getenv("CHROMEWEBDRIVER","."))/"chromedriver")
        if not Path(binary).is_file():
            if os.getenv("GITHUB_ACTIONS"):
                self.fail("ChromeDriver required on hosted runner")
            self.skipTest("Local ChromeDriver unavailable")
        with zipfile.ZipFile(next(APP.glob("OP-190_*.zip"))) as z:
            page = z.read("Shiftbook.html")
        for width, height in [(360,800),(820,1100),(1366,900)]:
            with self.subTest(width=width), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                html = folder/"Shiftbook.html"
                html.write_bytes(page)
                with driver(binary,width,height,folder) as command:
                    command("/url", {"url":html.as_uri()})
                    self.probe(command, width, folder)

    def probe(self, command, width, folder):
        def js(script, *args):
            return command("/execute/sync", {"script":script,"args":list(args)})
        def read(expression):
            return js("return "+expression)
        def locate(selector):
            return command("/element",{"using":"css selector","value":selector})[ELEMENT]
        def click(selector):
            command("/element/"+locate(selector)+"/click")
        def layout():
            self.assertEqual(read("window.innerWidth"), width)
            self.assertLessEqual(read("document.documentElement.scrollWidth"), width)
        def save():
            click("#save")
            def saved():
                status = read("[document.querySelector('#editor').open,document.querySelector('#formError').textContent]")
                self.assertFalse(status[1],status[1])
                return not status[0]
            until(saved,"Shift was not saved in real time")
        def text(selector):
            return js("return document.querySelector(arguments[0]).textContent",selector)
        def downloaded(pattern):
            return until(lambda:next((p for p in folder.glob(pattern) if p.stat().st_size),None),
                         "Missing download "+pattern)

        self.assertFalse(read("document.querySelector('#add').disabled"))
        click("#demo")
        self.assertEqual((text("#count"),text("#paid"),text("#ot"),text("#gross")),("6","41h","9h","£819.00"))
        for unit in ("month","quarter","four","year","week"):
            js("const el=document.querySelector('#span');el.value=arguments[0];el.dispatchEvent(new Event('change'));", unit)
            layout()
        click("#exitDemo")
        self.assertEqual(text("#count"),"0")
        click("#add")
        self.assertTrue(read("document.querySelector('#editor').open"))
        self.assertTrue(read("document.querySelector('#editor').scrollWidth<=document.querySelector('#editor').clientWidth"))
        values = dict(site="West <b>yard</b>",date="2026-12-31",state="worked",start="19:00",kind="night",
                      rate="18",breakMin="30",after="8",factor="150",distance="15.5",cost="32")
        js("""for (const [key,value] of Object.entries(arguments[0])) {
                const field=document.getElementById(key);
                field.value=value;field.dispatchEvent(new Event('input',{bubbles:true}));
              }""",values)
        click("#ten")
        self.assertEqual(read("document.querySelector('#end').value"),"05:00")
        click("#twelve")
        self.assertEqual(read("document.querySelector('#end').value"),"07:00")
        self.assertIn("£238.50",text("#estimate"))
        save()
        command("/refresh")
        self.assertEqual((text("#gross"),text("#miles")),("£238.50","15.5 mi"))
        self.assertFalse(read("!!document.querySelector('#rows b')"))
        self.assertIn("<b>yard</b>",text("#rows"))
        click("#reports")
        self.assertEqual(read("document.querySelector('#reportCode').length"),13)
        click("#runReport")
        with downloaded("OP-181-*.csv").open(encoding="utf-8-sig",newline="") as data:
            report = list(csv.DictReader(data))
        self.assertEqual(len(report),1)
        self.assertEqual((report[0]["week_starting"],report[0]["gross_gbp"]),("2026-12-28","238.50"))
        click("#data")
        self.assertIn("1 shift ·",text("#info"))
        click("#backup")
        backup = downloaded("Shiftbook-*.json")
        self.assertEqual(json.loads(backup.read_text())["shifts"][0]["state"],"worked")
        click("#closeData")
        click("#rows button")
        js("document.getElementById('state').value='planned'")
        save()
        command("/refresh")
        self.assertEqual(text("#gross"),"£0.00")
        self.assertIn("£238.50",text("#plannedLine"))
        click("#data")
        command("/element/"+locate("#file")+"/value",{"text":str(backup)})
        click("#restore")
        # The file is validated asynchronously. Wait for the actual confirmation.
        def confirmation():
            try:
                return command("/alert/text",method="GET")
            except AssertionError as exc:
                if "no such alert" not in str(exc):
                    raise
        prompt = until(confirmation,"Missing restore confirmation")
        self.assertIn("Replace all 1 current shifts",prompt)
        command("/alert/accept")
        until(lambda: not read("document.querySelector('#dataDialog').open"),"Restore did not complete")
        command("/refresh")
        self.assertEqual((text("#gross"),text("#paid")),("£238.50","11h 30m"))
        layout()
        print(f"Shiftbook Chrome {width}px passed save, reload, planned edit, CSV, JSON and restore")
