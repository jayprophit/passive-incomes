"""Deterministic packaging for one shift ledger and its 13 report components."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/"products/OP-190/app"
sys.path.insert(0, str(APP))
from reports import REPORTS, output
from ledger import decode

BATCH = "shift013"
MANIFEST = ROOT/f"products/evidence/batch-{BATCH}-manifest.json"
VERSION = "0.1.0"
CHECKS = {
    176: "At £20 per hour, the overnight shift changes from £238.50 to £265.00. The other worked shift gains £36.00.",
    177: "The first start at 19:00 gives 05:00 and 07:00 next-day finishes. The half-hour break applies to both.",
    178: "West yard has £238.50 worked and £187.00 planned. East depot has £144.00 worked.",
    179: "The night shift contributes 690 paid minutes. The day shift contributes 540 worked minutes.",
    180: "The overnight shift has £207.00 flat pay and a £31.50 premium. The flat-rate day shift has no premium.",
    181: "The week starting 28 December totals £382.50 worked. The next week has £187.00 planned.",
    182: "December shows £238.50 worked. January shows £144.00 worked and £187.00 planned.",
    183: "The quarter starting 1 October 2026 contains the overnight shift. The next quarter has £144.00 worked.",
    184: "The September to December period contains £238.50. The January to April period has £144.00 worked.",
    185: "The 2026 total includes all the New Year overnight shift. Worked gross in 2027 is £144.00.",
    188: "The two worked journeys total 23.9 miles. The planned journey stays out of the total.",
    189: "Only the £32.00 West yard fuel payment appears. The zero-spend shift produces no purchase.",
    190: "A 19:00 to 07:00 shift at £18 with 30 minutes unpaid and 150% after eight hours gives £238.50 gross.",
    197: "The planned 4 January shift follows the previous finish by 3,600 minutes. Its estimate is £187.00.",
}


def instructions(number):
    if number == 190:
        return ("Extract the ZIP and open Shiftbook.html. Choose Try example, then exit the example before recording your own shifts. See [the guide](app/GUIDE.md) for backups and the optional local database.", CHECKS[number])
    extra = " --rate 20" if number == 176 else ""
    return (f"Extract the ZIP. Run python3 report.py example.json{extra} and compare the output with expected.csv. "
            "For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.", CHECKS[number])


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pack(files):
    with io.BytesIO() as stream:
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED) as z:
            for name, raw in sorted(files.items()):
                item = zipfile.ZipInfo(name, (2026, 12, 29, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                z.writestr(item, raw)
        return stream.getvalue()


def artifacts():
    common = {name: (APP/name).read_bytes() for name in ("ledger.py", "reports.py", "example.json")}
    common["LICENSE.txt"] = (ROOT/"LICENSE").read_bytes()
    _, rows = decode(common["example.json"])
    for n in sorted(CHECKS):
        files = dict(common)
        oid = f"OP-{n}"
        if n == 190:
            files.update({k: (APP/k).read_bytes() for k in ("Shiftbook.html", "server.py")})
            files["README.md"] = (APP/"GUIDE.md").read_bytes()
            stem = "Shiftbook"
        else:
            stem = "Shiftbook_Report"
            extra = " --rate 20" if n == 176 else ""
            files["report.py"] = (f'"""{REPORTS[n]}."""\nfrom reports import main\n\n'
                                  f'if __name__ == "__main__":\n    main({n})\n').encode()
            with io.StringIO(newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(output(n, rows, 2000 if n == 176 else None))
                files["expected.csv"] = f.getvalue().encode()
            files["README.md"] = (f"# {oid} · Shiftbook report\n\n{REPORTS[n]}.\n\n"
                f"Run **python3 report.py example.json{extra}** in this folder with Python 3.10 or later. "
                f"Compare the result with expected.csv. {CHECKS[n]}\n\n"
                f"To save a report, use **python3 report.py my-backup.json{extra} > results.csv**. "
                "Choose a fresh filename. Supply a version 1 JSON backup from Shiftbook (OP-190). "
                "Keep both files private. Each package includes the shared calculation library and a report-specific command. "
                "The app's Reports menu offers the same calculation without Python.\n\n"
                "Amounts use GBP. Breaks reduce paid minutes before daily per-shift overtime. "
                "Overnight shifts use the start date and wall-clock duration. Plans and worked gross stay separate. "
                "Check contract terms and clock changes manually. Tax and payroll are outside scope.\n\n"
                "The sample is fictional. See LICENSE.txt for the MIT licence.\n").encode()
        rel = f"products/{oid}/{oid}_{stem}_v{VERSION}.zip"
        yield rel, pack(files), {name: digest(data) for name, data in sorted(files.items())}


def build(check=False):
    manifest = {"batch": BATCH, "version": VERSION, "date": "2026-12-29", "stage": "prototype",
                "scope": "One local app and 13 related report components. No customer or release acceptance.",
                "files": {}}
    for rel, data, members in artifacts():
        path = ROOT/rel
        if check:
            if path.read_bytes() != data:
                raise ValueError("Package drift: " + rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        manifest["files"][rel] = {"bytes": len(data), "sha256": digest(data), "members_sha256": members}
    raw = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    if check:
        if MANIFEST.read_bytes() != raw:
            raise ValueError("Shiftbook manifest drift")
    else:
        MANIFEST.write_bytes(raw)
    print("Verified" if check else "Packaged", len(manifest["files"]), "Shiftbook entries")


if __name__ == "__main__":
    build("--check" in sys.argv)
