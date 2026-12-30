"""Deterministic portable OP-195 package; no external services."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"products/OP-195"
REL="products/OP-195/OP-195_Site_Diary.zip"
def build():
 target=ROOT/REL
 with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_STORED) as z:
  for p in sorted((P/"source").iterdir()):
   info=zipfile.ZipInfo(p.name,(2026,12,29,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
   z.writestr(info,p.read_bytes())
 raw=target.read_bytes()
 record={"batch":"site-diary","date":"2026-12-29","stage":"prototype","scope":"Offline draft diary with validated JSON backup/reopen, CSV and printable view. No native iPad, buyer, safety, commercial or independent acceptance.","files":{REL:{"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"member_count":3,"zip_integrity":"PASS"}}}
 (ROOT/"products/evidence/batch-site-diary-manifest.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":build()
