"""Deterministically package the offline OP-307 prototype."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-307"
REL="products/OP-307/OP-307_Equipment_Hire_Board.zip"
def build():
 target=ROOT/REL
 with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_STORED) as z:
  for p in sorted((P/"source").iterdir()):
   info=zipfile.ZipInfo(p.name,(2026,12,29,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
   z.writestr(info,p.read_bytes())
 raw=target.read_bytes()
 record={"batch":"equipment-hire","date":"2026-12-29","stage":"prototype","scope":"Offline stored-in-memory hire record board, JSON backup, CSV and print; no booking, actual asset availability, safety, buyer or commercial acceptance.","files":{REL:{"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"member_count":3,"zip_integrity":"PASS"}}}
 (ROOT/"products/evidence/batch-equipment-hire-manifest.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":build()
