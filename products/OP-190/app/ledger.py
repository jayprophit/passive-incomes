"""Shiftbook v1. Integer amounts in pence, minutes, percentages and tenths of a mile."""
from datetime import date, timedelta
import json
import re
import unicodedata

MAX_BYTES = 2_000_000
MAX_SHIFTS = 3000
FIELDS = set("id date site start end state kind rate breakMin after factor miles10 fuel".split())
RANGES = {
    "rate": (1, 999999), "breakMin": (0, 1438), "after": (0, 1440),
    "factor": (100, 500), "miles10": (0, 99999), "fuel": (0, 999999),
}


def clock(value):
    if type(value) is not str or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError("Use 24-hour times in HH:MM format.")
    return int(value[:2]) * 60 + int(value[-2:])


def pay(rate, minutes, after, factor):
    """Apply per-shift threshold, then round combined gross once, half up."""
    ot = max(0, minutes - after)
    units = (minutes - ot) * 100 + ot * factor
    return (rate * units + 3000) // 6000


def calculate(s):
    if type(s) is not dict or s.keys() != FIELDS:
        raise ValueError("Unexpected or missing shift fields.")
    if type(s["id"]) is not str or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", s["id"]):
        raise ValueError("Invalid shift identifier.")
    if s["state"] not in ("planned", "worked") or s["kind"] not in ("day", "night"):
        raise ValueError("Unknown status or shift type.")
    site = s["site"]
    if (type(site) is not str or not site.strip() or len(site) > 60 or
            any(unicodedata.category(c) in {"Cc", "Cs", "Cf", "Zl", "Zp"} for c in site)):
        raise ValueError("Enter a short site label without control characters.")
    if type(s["date"]) is not str or not re.fullmatch(r"(?:19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}", s["date"]):
        raise ValueError("Use an ISO start date from 1900 to 2099.")
    day = date.fromisoformat(s["date"])
    for key, (low, high) in RANGES.items():
        if type(s[key]) is not int or not low <= s[key] <= high:
            raise ValueError(f"Invalid {key}.")
    if s["after"] % 15:
        raise ValueError("Overtime thresholds must use quarter hours.")
    start, end = clock(s["start"]), clock(s["end"])
    duration = (end - start) % 1440
    paid = duration - s["breakMin"]
    if paid <= 0:
        raise ValueError("Start and finish must differ and the break must be shorter than the shift.")
    absolute = day.toordinal() * 1440 + start
    ot = max(0, paid - s["after"])
    return dict(s, begin=absolute, finish=absolute+duration, minutes=paid, ot=ot,
                gross=pay(s["rate"], paid, s["after"], s["factor"]))


def validate(doc):
    if (type(doc) is not dict or doc.keys() != {"version", "shifts"} or
            type(doc["version"]) is not int or doc["version"] != 1 or
            type(doc["shifts"]) is not list or len(doc["shifts"]) > MAX_SHIFTS):
        raise ValueError("Expected a version 1 Shiftbook backup with up to 3,000 shifts.")
    rows = sorted((calculate(s) for s in doc["shifts"]), key=lambda r: r["begin"])
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate shift identifier.")
    for prev, curr in zip(rows, rows[1:]):
        if prev["finish"] > curr["begin"]:
            raise ValueError("Overlapping shifts. Edit the original entry or change the times.")
    return rows


def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Backup exceeds 2 MB.")
    doc = json.loads(raw.decode("utf-8-sig"))
    return doc, validate(doc)


def period(day, unit):
    if unit == "week":
        return (day - timedelta(days=day.weekday())).isoformat()
    span = {"month": 1, "quarter": 3, "four": 4, "year": 12}[unit]
    return day.replace(month=((day.month - 1) // span) * span + 1, day=1).isoformat()


def totals(rows):
    worked = [r for r in rows if r["state"] == "worked"]
    planned = [r for r in rows if r["state"] == "planned"]
    result = {k: sum(r[k] for r in worked) for k in ("minutes", "ot", "gross", "miles10", "fuel")}
    return dict(result, worked=len(worked), planned=len(planned),
                forecast=sum(r["gross"] for r in planned))
