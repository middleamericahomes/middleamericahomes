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


def read_guides(counties):
    by_county = defaultdict(list)
    pairs, titles = set(), {}
    for row in rows("selling_guides.csv"):
        key, url = row["county_geoid"], row["selling_url"]
        name = row["guide_name"]
        if (key not in counties or (key, url) in pairs
                or any(row[k] != counties[key][k] for k in ("state", "county"))
                or not re.fullmatch(r"https://middleamericahomes\.com/sell-your-house-fast-"
                                    r"(indiana|michigan|ohio|pennsylvania)/[a-z0-9-]+/", url)
                or not name or name != name.strip() or not name.isprintable()
                or not name[0].isalpha() or titles.get(url, name) != name):
            raise ValueError(f"Check the selling guide for county {key}")
        pairs.add((key, url))
        titles[url] = name
        by_county[key].append((name, url))
    if not pairs:
        raise ValueError("No selling guides found.")
    return dict(by_county)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", metavar="ZCTA", nargs="?",
                        help="a five-digit Census ZIP Code Tabulation Area")
    parser.add_argument("--check", action="store_true",
                        help="validate the files and show coverage")
    parser.add_argument("--tips", action="store_true",
                        help="also show local instructions, sources and county guide links")
    parser.add_argument("--guides", action="store_true",
                        help="also show available home selling guides for each possible county")
    args = parser.parse_args()
    if args.area is None and not args.check:
        parser.error("Enter a ZIP area such as 15003, or use --check.")
    if args.area is not None and not re.fullmatch(r"[0-9]{5}", args.area):
        parser.error("Enter exactly five digits. Do not enter a street address.")
    offices, matches = read_directory()
    if args.guides or args.check:
        guides = read_guides(offices)
    if args.check:
        print(f"{len(offices):,} counties, {len(matches):,} ZIP areas, "
              f"{sum(map(len, matches.values())):,} pairs")
        print(f"{sum(len(v) > 1 for v in matches.values()):,} areas span multiple "
              "counties in the directory.")
        print("Areas that also extend outside the directory:",
              ", ".join(z for z in sorted(matches)
                        if int(matches[z][0]["counties_outside_directory"])) or "none")
        urls = {url for group in guides.values() for _, url in group}
        covered = [group for group in matches.values()
                   if any(row["county_geoid"] in guides for row in group)]
        print(f"{len(urls):,} selling guides, {len(guides):,} counties, "
              f"{sum(map(len, guides.values())):,} county and guide pairs")
        print(f"{len(covered):,} ZIP areas have at least one possible county with a guide. "
              f"{sum(len(group) > 1 for group in covered):,} of these span multiple counties.")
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
    if args.guides:
        print("Each guide covers places in the county. Check the towns listed in the guide.")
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
        if args.guides:
            options = guides.get(entry["county_geoid"], [])
            for name, url in options:
                print(f"Selling guide · {name}  {url}")
            if not options:
                print("No separate local selling guide for this county in this edition.")
                if not args.tips:
                    print("County map and checklist", office["guide_url"])
        if args.tips or args.guides:
            print()


if __name__ == "__main__":
    main()
