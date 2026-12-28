"""Look up 2020 Census ZIP areas offline. Python 3.9+, standard library only."""

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).resolve().parent / "data"
STATES = {"18": "IN", "26": "MI", "39": "OH", "42": "PA"}


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source)


def read_directory():
    counties, matches = {}, defaultdict(list)
    for row in rows("counties.csv"):
        key = row["county_geoid"]
        url = urlsplit(row["record_url"])
        if (not re.fullmatch(r"[0-9]{5}", key) or key in counties
                or STATES.get(key[:2]) != row["state"]
                or url.scheme != "https" or not url.hostname or url.username):
            raise ValueError(f"Check county row {key}")
        source = urlsplit(row["source_url"])
        guide = urlsplit(row["guide_url"])
        if (source.scheme != "https" or not source.hostname or source.username
                or guide.scheme != "https" or guide.netloc != "middleamericahomes.com"
                or not re.fullmatch(r"/property-records/(indiana|michigan|ohio|pennsylvania)/", guide.path)
                or not re.fullmatch(r"[a-z-]+", guide.fragment)
                or not row["question"].strip() or not row["tip"].strip()):
            raise ValueError(f"Check the search tip and links for county {key}")
        counties[key] = row
    for row in rows("zcta_counties.csv"):
        zcta, key = row["zcta"], row["county_geoid"]
        if (not re.fullmatch(r"[0-9]{5}", zcta) or key not in counties
                or int(row["land_m2"]) <= 0
                or any(row[col] != counties[key][col] for col in ("state", "county"))):
            raise ValueError(f"Check ZIP area {zcta} and county {key}")
        matches[zcta].append(row)
    for zcta, group in matches.items():
        if (len({r["county_geoid"] for r in group}) != len(group)
                or any(int(r["counties_in_directory"]) != len(group) for r in group)
                or len({r["counties_outside_directory"] for r in group}) != 1
                or int(group[0]["counties_outside_directory"]) < 0):
            raise ValueError(f"Check number of counties for {zcta}")
    return counties, dict(matches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", metavar="ZCTA", nargs="?",
                        help="a five-digit Census ZIP Code Tabulation Area")
    parser.add_argument("--check", action="store_true",
                        help="validate the files and show coverage")
    parser.add_argument("--tips", action="store_true",
                        help="also show local instructions, sources and county guide links")
    args = parser.parse_args()
    if args.area is None and not args.check:
        parser.error("Enter a ZIP area such as 15003, or use --check.")
    if args.area is not None and not re.fullmatch(r"[0-9]{5}", args.area):
        parser.error("Enter exactly five digits. Do not enter a street address.")
    offices, matches = read_directory()
    if args.check:
        print(f"{len(offices):,} counties, {len(matches):,} ZIP areas, "
              f"{sum(map(len, matches.values())):,} pairs")
        print(f"{sum(len(v) > 1 for v in matches.values()):,} areas span multiple "
              "counties in the directory.")
        print("Areas that also extend outside the directory:",
              ", ".join(z for z in sorted(matches)
                        if int(matches[z][0]["counties_outside_directory"])) or "none")
    if args.area is None:
        return
    group = matches.get(args.area)
    if not group:
        print("No match in these four states. Check the county on the tax bill. "
              "Some postal ZIPs have no Census area.")
        return
    print(f"ZIP area {args.area} · check the county on the tax bill before choosing.")
    if int(group[0]["counties_outside_directory"]):
        print("This ZIP area also extends beyond the four states in this directory.")
    for entry in group:
        office = offices[entry["county_geoid"]]
        print(f"{office['county']}, {office['state']} · {office['resource']}")
        print(office["record_url"])
        if args.tips:
            print(office["question"])
            print(office["tip"])
            if office["source_url"] != office["record_url"]:
                print("Source", office["source_url"])
            print("County map and checklist", office["guide_url"])
            print()


if __name__ == "__main__":
    main()
