"""Package exact, verified component workbooks without rebuilding them."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
COMPONENT_IDS = ("OP-001", "OP-008", "OP-101", "OP-103", "OP-104")
TARGET = ROOT/"products/OP-011/OP-011_Contractor_Administration_Bundle.zip"

def build():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    components = {}
    for oid in COMPONENT_IDS:
        paths = list((ROOT/"products"/oid).glob("*.xlsx"))
        if len(paths) != 1:
            raise SystemExit(f"Expected exactly one workbook for {oid}; specify a version explicitly")
        components[paths[0].name] = str(paths[0].relative_to(ROOT))
    with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as z:
        for member, rel in components.items():
            info = zipfile.ZipInfo(member, (2026, 12, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (ROOT/rel).read_bytes())
        info = zipfile.ZipInfo("START_HERE.txt", (2026, 12, 29, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, "Contractor administration starter bundle v0.1.0\n"
                   "Open the individual blank-input workbooks; these are separate administrative tools, not an integrated system.\n"
                   "Check source inputs and flagged rows. Rates and review dates are editable. No tax, safety, competency or regulatory certification.\n"
                   "Public prototype, MIT licence; customer validation, rights, full compatibility and commercial delivery gates remain outstanding.\n")
    with zipfile.ZipFile(TARGET) as z:
        assert z.testzip() is None
        assert all(z.read(member) == (ROOT/rel).read_bytes() for member, rel in components.items())
    return TARGET, components

if __name__ == "__main__":
    path, components = build()
    print(path.name, len(components), "verified components")
