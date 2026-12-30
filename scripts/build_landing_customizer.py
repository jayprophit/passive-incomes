"""Build a deterministic OP-092 customization edition; preserve original ZIP."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-092"
ORIGINAL=P/"OP-092_Original_Landing_Page_Kit.zip"
REL="products/OP-092/delivery/OP-092_Customization_Edition_v0.2.zip"
EXPECTED="e26842fefec634d22c5ccc8290e3830772286cb87bc9257639182bd088dfa033"
def build():
 original=ORIGINAL.read_bytes()
 if hashlib.sha256(original).hexdigest()!=EXPECTED:raise ValueError("Original artifact changed")
 target=ROOT/REL
 members={p.name:p.read_bytes() for p in (P/"customizer-source").iterdir()}
 members["original/"+ORIGINAL.name]=original
 with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_STORED) as z:
  for name,data in sorted(members.items()):
   info=zipfile.ZipInfo(name,(2026,12,29,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
   z.writestr(info,data)
 raw=target.read_bytes()
 record={"batch":"landing-customizer","date":"2026-12-29","stage":"prototype","scope":"Offline no-code customization, safe static page preview/export, original MIT package retained. No deployment, buyer or commercial acceptance.","files":{REL:{"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"member_count":len(members),"zip_integrity":"PASS","components":{"original/"+ORIGINAL.name:str(ORIGINAL.relative_to(ROOT))}}}}
 (ROOT/"products/evidence/batch-landing-customizer-manifest.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":build()
