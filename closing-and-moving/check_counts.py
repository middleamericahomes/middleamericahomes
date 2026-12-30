"""Recount the Dec 30 closing and moving review. Python 3.9+, no network access."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DATE = "2026-12-30"
SOURCE = HERE / f"buyer-pages-{DATE}.csv"
TABLE = HERE / f"city-counts-{DATE}.csv"
METHOD = "https://middleamericahomes.com/can-i-stay-in-my-house-after-closing/#method"
COMPANY = {"Company page", "Mobile homes"}
KINDS = COMPANY | {"Clever profile", "Comparison service", "Matching service"}
NONE = "No clear mention"
STAYS = ["Possible by agreement", "Past example only", "Separate retail program"]
HEADER = ["City", "State", "Linked pages", "Choice of closing day", "Stay mentioned",
          "Both", "Closing day only", "Stay only", "Neither", *STAYS]
FIELDS = ["Review date", "Name", "Source type", "City lists", "Choice of closing date",
          "Stay after closing", "Note", "Source URL", "Method"]


def require(valid, error):
    if not valid:
        raise ValueError(error)


def read_sources(path):
    by_url, by_city = {}, defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        require(reader.fieldnames == FIELDS, "Source columns changed")
        for line, row in enumerate(reader, 2):
            err = f"Line {line}"
            require(None not in row and all(v is not None and (k == "Note" or v.strip())
                                            for k, v in row.items()),
                    f"{err}: missing or extra field")
            url = row["Source URL"]
            parts = urlsplit(url)
            require(parts.scheme == "https" and parts.hostname and url == url.strip(),
                    f"{err}: invalid source address")
            require(url not in by_url, f"{err}: duplicate address")
            require(row["Review date"] == DATE and row["Method"] == METHOD,
                    f"{err}: unexpected review")
            require(row["Source type"] in KINDS, f"{err}: unknown type")
            require(row["Choice of closing date"] in ("Mentioned", NONE),
                    f"{err}: unknown closing day code")
            require(row["Stay after closing"] in [NONE, *STAYS], f"{err}: unknown stay code")
            cities = row["City lists"].split(" · ")
            require(len(cities) == len(set(cities)), f"{err}: repeated city")
            for item in cities:
                city, sep, state = item.rpartition(", ")
                require(sep and city and city == city.strip() and state in {"AL", "IN", "MI", "OH"},
                        f"{err}: invalid city or state")
                by_city[(state, city)].append(row)
            by_url[url] = row
    return list(by_url.values()), by_city


def tally(rows):
    day = [r["Choice of closing date"] == "Mentioned" for r in rows]
    stay = [r["Stay after closing"] != NONE for r in rows]
    both = sum(a and b for a, b in zip(day, stay))
    kinds = [sum(r["Stay after closing"] == kind for r in rows) for kind in STAYS]
    require(sum(stay) == sum(kinds), "Missing stay category")
    return [len(rows), sum(day), sum(stay), both, sum(day) - both, sum(stay) - both,
            len(rows) - sum(day) - sum(stay) + both, *kinds]


def recount():
    rows, by_city = read_sources(SOURCE)
    require(tally(rows) == [118, 98, 9, 8, 90, 1, 19, 6, 2, 1], "Overall counts changed")
    companies = [r for r in rows if r["Source type"] in COMPANY]
    require(tally(companies)[:3] == [108, 88, 6], "Company counts changed")
    require(len(by_city) == 23 and sum(map(len, by_city.values())) == 179,
            "City coverage changed")
    table = [[city, state, *tally(by_city[state, city])] for state, city in sorted(by_city)]
    require(sum(row[4] == 0 for row in table) == 12, "Count of lists without a stay changed")
    return [HEADER, *table]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="Write the rebuilt table to standard output")
    args = parser.parse_args()
    table = recount()
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows(table)
        return
    with TABLE.open(encoding="utf-8-sig", newline="") as handle:
        require(list(csv.reader(handle)) == [list(map(str, r)) for r in table],
                "City table differs from source data")
    print("Verified 179 links across 23 lists. The 118 distinct pages include 108 on company sites.")
    print("98 mentioned a choice of closing day. 9 mentioned a stay. 8 mentioned both.")
    print("12 of the 23 lists had no linked page that clearly mentioned a stay.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(f"Check failed: {exc}")
