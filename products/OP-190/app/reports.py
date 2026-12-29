"""Private, read-only reports for a Shiftbook JSON backup. No dependencies."""
import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import groupby
from pathlib import Path
import sys

from ledger import MAX_BYTES, clock, decode, pay, period, totals

PERIODS = {181: "week", 182: "month", 183: "quarter", 184: "four", 185: "year"}
REPORTS = {
    176: "Compare actual gross with an alternative hourly rate",
    177: "Compare 10-hour and 12-hour shifts with the same break and terms",
    178: "Allocate hours and gross by site",
    179: "Compare day and night shifts",
    180: "Separate overtime minutes and the extra pay above flat time",
    181: "Sum earnings by Monday-start week",
    182: "Sum earnings by calendar month",
    183: "Sum earnings by calendar quarter",
    184: "Sum earnings by four-month period starting in January, May or September",
    185: "Sum earnings by calendar year",
    188: "List mileage by journey with a running total",
    189: "Reconcile fuel spend by date and site",
    197: "List planned shifts with time between bookings",
}


def pounds(n):
    return f"{Decimal(n) / 100:.2f}"


def quote(value):
    """Neutralise formula-leading labels in text fields used by spreadsheet software."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")):
        return "'" + value
    return value


def grouped(rows, key, name):
    yield [name, "worked_count", "paid_min", "overtime_min", "gross_gbp", "planned_count",
           "planned_gbp", "worked_miles", "worked_fuel_gbp"]
    for value, values in groupby(sorted(rows, key=key), key=key):
        t = totals(list(values))
        yield [quote(value), t["worked"], t["minutes"], t["ot"], pounds(t["gross"]), t["planned"],
               pounds(t["forecast"]), f'{t["miles10"]/10:.1f}', pounds(t["fuel"])]


def output(code, rows, rate=None):
    worked = [r for r in rows if r["state"] == "worked"]
    if code in PERIODS:
        unit = PERIODS[code]
        yield from grouped(rows, lambda r: period(date.fromisoformat(r["date"]), unit), unit+"_starting")
    elif code == 178:
        yield from grouped(rows, lambda r: r["site"], "site")
    elif code == 179:
        yield from grouped(rows, lambda r: r["kind"], "shift_type")
    elif code == 176:
        if rate is None:
            raise ValueError("Supply the comparison rate with --rate.")
        yield ["date", "site", "original_rate_gbp", "new_rate_gbp", "gross_gbp", "scenario_gbp", "change_gbp"]
        for r in worked:
            other = pay(rate, r["minutes"], r["after"], r["factor"])
            yield [r["date"], quote(r["site"]), pounds(r["rate"]), pounds(rate), pounds(r["gross"]),
                   pounds(other), pounds(other-r["gross"])]
    elif code == 177:
        yield ["date", "site", "start", "length_h", "finish", "next_day", "paid_min", "scenario_gbp", "note"]
        for r in rows:
            for duration in (10, 12):
                end = clock(r["start"]) + duration * 60
                paid = duration * 60 - r["breakMin"]
                amount = pay(r["rate"], paid, r["after"], r["factor"]) if paid > 0 else None
                yield [r["date"], quote(r["site"]), r["start"], duration,
                       f"{end//60%24:02d}:{end%60:02d}", int(end >= 1440), max(0, paid),
                       pounds(amount) if amount is not None else "",
                       "scenario" if paid > 0 else "break covers entire scenario"]
    elif code == 180:
        yield ["date", "site", "regular_min", "overtime_min", "overtime_percent",
               "flat_gbp", "premium_gbp", "gross_gbp"]
        for r in worked:
            base = pay(r["rate"], r["minutes"], 1440, 100)
            yield [r["date"], quote(r["site"]), r["minutes"]-r["ot"], r["ot"], r["factor"],
                   pounds(base), pounds(r["gross"]-base), pounds(r["gross"])]
    elif code == 188:
        yield ["date", "site", "start", "miles", "cumulative_miles"]
        running = 0
        for r in worked:
            running += r["miles10"]
            yield [r["date"], quote(r["site"]), r["start"], f'{r["miles10"]/10:.1f}', f"{running/10:.1f}"]
    elif code == 189:
        yield ["date", "site", "start", "fuel_gbp", "cumulative_fuel_gbp"]
        running = 0
        for r in worked:
            if not r["fuel"]:
                continue
            running += r["fuel"]
            yield [r["date"], quote(r["site"]), r["start"], pounds(r["fuel"]), pounds(running)]
    elif code == 197:
        yield ["date", "site", "start", "finish", "next_day", "paid_min", "gap_since_previous_min", "planned_gbp"]
        previous = None
        for r in rows:
            if r["state"] == "planned":
                yield [r["date"], quote(r["site"]), r["start"], r["end"], int(r["end"] < r["start"]),
                       r["minutes"], "" if previous is None else r["begin"]-previous, pounds(r["gross"])]
            previous = r["finish"]
    else:
        raise ValueError("Unknown report.")


def main(code):
    parser = argparse.ArgumentParser(description=REPORTS[code])
    parser.add_argument("backup", type=Path, help="Shiftbook v1 JSON file")
    if code == 176:
        parser.add_argument("--rate", required=True, help="Comparison in pounds per hour, e.g. 18.50")
    args = parser.parse_args()
    try:
        rate = None
        if code == 176:
            amount = Decimal(args.rate)
            if not amount.is_finite() or not Decimal("0.01") <= amount <= Decimal("9999.99") or amount.as_tuple().exponent < -2:
                raise ValueError("Use a rate between 0.01 and 9999.99 with at most two decimals.")
            rate = int(amount * 100)
        with args.backup.open("rb") as f:
            _, rows = decode(f.read(MAX_BYTES + 1))
        csv.writer(sys.stdout, lineterminator="\n").writerows(output(code, rows, rate))
    except (OSError, ValueError, RecursionError, InvalidOperation) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) not in REPORTS:
        sys.exit("Use python3 reports.py NUMBER FILE [--rate GBP]\n" +
                 "\n".join(f"{n}  {label}" for n, label in REPORTS.items()))
    main(int(sys.argv.pop(1)))
