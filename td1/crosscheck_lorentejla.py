"""Independent cross-check of C08, C09, C10, C11, C17, C18 (no SQL).

Reads the three CSV files of the kit and recomputes each reference with Python
date arithmetic, following the conventions of consigne-etudiante-en, section 1:
revenue = SUM(quantity_product * price) in cents; periods [start, end);
completed age from year, month and day.

Usage, from the repository root:
    python3 td1/crosscheck_lorentejla.py [data_dir]      (default: data)
"""
import csv
import datetime as dt
import sys
from pathlib import Path

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "data")


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


price = {r["product_id"]: int(r["price"]) for r in read("product.csv")}
birth = {r["customer_id"]: dt.date.fromisoformat(r["birth_date"]) for r in read("customers.csv")}
orders = read("orders.csv")


def age(born, on):
    """Completed age: year difference, minus 1 if the birthday has not come yet."""
    return on.year - born.year - ((on.month, on.day) < (born.month, born.day))


def when(o):
    return dt.datetime.fromisoformat(o["date"])


def revenue(lines):
    return sum(int(o["quantity_product"]) * price[o["product_id"]] for o in lines)


def in_period(o, start, end):
    return dt.datetime.fromisoformat(start) <= when(o) < dt.datetime.fromisoformat(end)


def aged_25_on(ref):
    ref = dt.date.fromisoformat(ref)
    return lambda o: age(birth[o["customer_id"]], ref) == 25


def aged_25_at_order(o):
    return age(birth[o["customer_id"]], when(o).date()) == 25


cases = {
    "C08": [aged_25_on("2026-09-24")],
    "C09": [aged_25_on("2026-09-26")],
    "C11": [aged_25_on("2026-12-01")],
    "C10": [aged_25_at_order],
    "C17": [lambda o: in_period(o, "2026-01-01 00:00:00", "2026-07-01 00:00:00"),
            lambda o: o["product_id"] in ("a", "b", "c"),
            aged_25_on("2026-09-25")],
    "C18": [lambda o: in_period(o, "2026-05-01 00:00:00", "2026-06-01 00:00:00"),
            aged_25_at_order],
}

for case_id, filters in cases.items():
    kept = [o for o in orders if all(f(o) for f in filters)]
    customers = " ".join(sorted({o["customer_id"] for o in kept}))
    print(f"{case_id}\t{revenue(kept)}\t{customers}")
