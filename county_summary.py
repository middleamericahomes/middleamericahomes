"""Write a reproducible county-level table from the public Census ZIP relationships."""

import argparse
import csv
import sys
from collections import defaultdict

from lookup import read_directory


def summarize(counties, matches):
    areas = defaultdict(list)
    for area, group in matches.items():
        total = len(group) + int(group[0]["counties_outside_directory"])
        for match in group:
            areas[match["county_geoid"]].append((area, total))
    for key, office in sorted(counties.items()):
        pairs = areas[key]
        shared = sorted(area for area, count in pairs if count > 1)
        yield {
            "county_geoid": key,
            "state": office["state"],
            "county": office["county"],
            "zip_areas": len(pairs),
            "shared_areas": len(shared),
            "three_or_more_counties": sum(count >= 3 for _, count in pairs),
            "example_shared_zcta": shared[0] if shared else "",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the downloaded county table")
    args = parser.parse_args()
    result = list(summarize(*read_directory()))
    if args.check:
        from lookup import rows

        expected = [{key: str(value) for key, value in row.items()} for row in result]
        if list(rows("county_zip_summary.csv")) != expected:
            sys.exit("The county counts do not match the ZIP area file.")
        print(f"Verified all {len(result)} county rows against the ZIP area file.")
        return
    writer = csv.DictWriter(sys.stdout, fieldnames=list(result[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)


if __name__ == "__main__":
    main()
