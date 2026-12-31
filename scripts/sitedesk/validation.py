"""Check Site Desk documents before storing any snapshot. No state on a rejected write."""
from datetime import date
import json
import re
import unicodedata


def require(ok):
    if not ok:
        raise ValueError("Invalid project")


def label(value, limit=80):
    require(isinstance(value,str) and 0 < len(value) <= limit and value == value.strip())
    require(not any(unicodedata.category(ch) in {"Cc","Cf","Cs","Zl","Zp"} for ch in value))


def token(value, limit=20):
    label(value,limit)
    require(re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]*",value))


def day(value):
    label(value,10)
    require(re.fullmatch("(19|20|21)[0-9]{2}-[0-9]{2}-[0-9]{2}",value))
    date.fromisoformat(value)


def field(value,kind):
    if isinstance(kind,list):
        require(value in kind)
    elif not (kind.endswith("?") and value==""):
        kind=kind.removesuffix("?")
        if kind=="id":
            token(value)
        elif kind=="date":
            day(value)
        elif kind in ("units","count"):
            label(value,6)
            require(re.fullmatch("0|[1-9][0-9]{0,5}",value) and (kind=="count" or value!="0"))
        else:
            require(kind in ("line","memo"))
            label(value,500 if kind=="memo" else 80)


def validate(doc,spec):
    require(type(doc) is dict and set(doc)=={"format","ref","review","sample","sheets","hires"})
    require(doc["format"]=="site-desk/1" and type(doc["sample"]) is bool)
    token(doc["ref"])
    day(doc["review"])
    require(type(doc["sheets"]) is dict and doc["sheets"].keys()==spec["forms"].keys())
    for code,rows in doc["sheets"].items():
        require(type(rows) is list and len(rows)<=150)
        fields=spec["forms"][code]["fields"]
        seen,visits=set(),set()
        for row in rows:
            require(type(row) is dict and set(row)=={f[0] for f in fields})
            for key,_,kind in fields:
                field(row[key],kind)
            key=row["id"].upper()
            require(key not in seen)
            seen.add(key)
            require(row["due"]>=row["day"] and (not row.get("closed") or row["closed"]>=row["day"]))
            if code=="OP-201":
                require(int(row["done"])<=int(row["total"]) and (not row["closed"] or row["done"]==row["total"]))
            elif code=="OP-196":
                require(bool(row["closed"])==bool(row["result"]))
            else:
                a,b=("person","course") if code=="OP-202" else ("asset","task")
                visit=(row[a].upper(),row[b].upper(),row["day"])
                require(visit not in visits)
                visits.add(visit)
    hires=doc["hires"]
    require(type(hires) is list and len(hires)<=200 and ("OP-201" in doc["sheets"] or not hires))
    refs=set()
    for h in hires:
        require(type(h) is dict and set(h)=={"ref","site","item","quantity","due","issued","returned"})
        token(h["ref"],40)
        label(h["site"])
        label(h["item"],120)
        require(type(h["quantity"]) is int and 1<=h["quantity"]<=9999)
        day(h["due"])
        day(h["issued"])
        if h["returned"]!="":
            day(h["returned"])
            require(h["returned"]>=h["issued"])
        require(h["ref"].upper() not in refs)
        refs.add(h["ref"].upper())
    require(len(json.dumps(doc,ensure_ascii=False,indent=2).encode())<=2097152)
