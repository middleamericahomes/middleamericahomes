"""Check the December 30 offer and closing review offline. Python 3.9 or newer."""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DAY = "2026-12-30"
SOURCE = HERE / f"buyer-pages-{DAY}.csv"
TABLE = HERE / f"city-counts-{DAY}.csv"
METHOD = "https://middleamericahomes.com/how-fast-can-i-sell-my-house-for-cash/#offer-start"
# Check the frozen source after removing an optional UTF-8 BOM and normalizing newlines.
DIGEST = "d1491939df55dac12f3b6df095f21bade0ad6a55df1a4f4b246e00cf65592182"
INCLUDED = "Buyer page included"
OFFER, CLOSE, BOTH = "24-hour offer mentioned", "Seven-day closing mentioned", "Both mentioned"
CITIES = "City lists linking to this page"
FIELDS = ["Review date", "Source type", INCLUDED, OFFER, CLOSE, BOTH, "Note", "Source URL", "Method", CITIES]
HEADER = ["City", "State", "Linked pages", "Buyer pages", "Excluded", "24-hour offer",
          "Seven-day closing", "Both", "Offer only", "Closing only", "Neither"]
BY_STATE = {
    "AL": "birmingham huntsville mobile montgomery tuscaloosa",
    "IN": "carmel evansville fishers indianapolis south-bend",
    "MI": "ann-arbor dearborn detroit grand-rapids lansing sterling-heights warren",
    "OH": "akron cincinnati cleveland columbus dayton toledo",
}
CITY = {slug: (state, slug.replace("-", " ").title())
        for state, cities in BY_STATE.items() for slug in cities.split()}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_pages(path):
    indexed = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if path == SOURCE:
            require(reader.fieldnames == FIELDS, "Source columns changed")
        for line, row in enumerate(reader, 2):
            where = f"{path.name} line {line}"
            require(None not in row and all(v is not None and (k == "Note" or v.strip())
                                            for k, v in row.items()), f"{where} has malformed fields")
            url = row["Source URL"]
            split = urlsplit(url)
            require(split.scheme == "https" and split.hostname and url.strip() == url
                    and url not in indexed, f"{where} has an invalid or duplicate URL")
            require(row["Review date"] == DAY, f"{where} has a different date")
            indexed[url] = row
    return indexed


def tally(rows):
    counts = Counter((r[OFFER], r[CLOSE]) for r in rows if r[INCLUDED] == "Yes")
    n = sum(counts.values())
    both = counts["Yes", "Yes"]
    offer = counts["Yes", "No"]
    close = counts["No", "Yes"]
    return [len(rows), n, len(rows) - n, both + offer, both + close,
            both, offer, close, counts["No", "No"]]


def recount(pages):
    groups = defaultdict(list)
    for url, r in pages.items():
        inside = r["Source type"] in {"Company", "Mobile homes"}
        require(r[INCLUDED] == ("Yes" if inside else "No") and r["Method"] == METHOD,
                f"Scope or method changed for {url}")
        if inside:
            require({r[OFFER], r[CLOSE]} <= {"Yes", "No"}, f"Bad label for {url}")
            pair = r[OFFER] == r[CLOSE] == "Yes"
            require(r[BOTH] == ("Yes" if pair else "No"), f"Inconsistent pair for {url}")
        else:
            require({r[OFFER], r[CLOSE], r[BOTH]} == {"Excluded"}, f"Bad exclusion for {url}")
        slugs = r[CITIES].split(", ")
        require(len(set(slugs)) == len(slugs) and set(slugs) <= CITY.keys(), f"Bad city for {url}")
        for slug in slugs:
            groups[CITY[slug]].append(r)
    require(tally(pages.values()) == [118, 108, 10, 47, 45, 32, 15, 13, 48], "Totals changed")
    hosts = {urlsplit(url).hostname.removeprefix("www.") for url, r in pages.items() if r[BOTH] == "Yes"}
    require(len(hosts) == 27, "Site count changed")
    require(len(groups) == 23 and sum(map(len, groups.values())) == 179, "City coverage changed")
    require(hashlib.sha256(SOURCE.read_text(encoding="utf-8-sig").encode()).hexdigest() == DIGEST,
            "The dated source file changed")
    return [HEADER, *[[name, state, *tally(groups[state, name])] for state, name in sorted(groups)]]


def compare(pages, root):
    """Join the other two reviews by public URL, regardless of row order."""
    earlier = root / "as-is-offers"
    as_is = read_pages(earlier / SOURCE.name)
    visits = read_pages(earlier / f"visit-check-{DAY}.csv")
    moving = read_pages(root / "closing-and-moving" / SOURCE.name)
    require(pages.keys() == as_is.keys() == moving.keys(), "The three reviews cover different URLs")
    require(visits.keys() == {u for u, r in as_is.items() if r["As is wording"] == "Yes"}
            and len(visits) == 100, "Visit review covers different pages")
    for url, r in pages.items():
        places = {f"{CITY[x][1]}, {CITY[x][0]}" for x in r[CITIES].split(", ")}
        kind = "Company page" if r["Source type"] == "Company" else r["Source type"]
        for other in (as_is, moving, visits):
            if url in other:
                old = other[url]
                cities = old["City lists"].split(" · ")
                require(old["Source type"] == kind and set(cities) == places and len(cities) == len(places),
                        f"Source details differ for {url}")
    both = {u for u, r in pages.items() if r[BOTH] == "Yes"}
    visit_counts = Counter(visits[u]["Visit evidence"] for u in both if u in visits)
    require(visit_counts == {"Walkthrough": 10, "Other visit words": 5, "Unclear or outside rule": 16},
            "Visit evidence for the 32 pages changed")
    require(all(moving[u]["Choice of closing date"] == "Mentioned" for u in both),
            "Closing date choices changed")
    stays = {u: moving[u]["Stay after closing"] for u in both
             if moving[u]["Stay after closing"] != "No clear mention"}
    require(stays == {"https://oasisbuys.com/": "Possible by agreement",
                      "https://loyalhomebuyers.com/": "Separate retail program"}, "Stay evidence changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="Write the rebuilt city table to standard output")
    parser.add_argument("--related", type=Path, metavar="FOLDER",
                        help="Also check as-is-offers and closing-and-moving inside this folder")
    args = parser.parse_args()
    pages = read_pages(SOURCE)
    table = recount(pages)
    if args.related:
        compare(pages, args.related)
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows(table)
        return
    with TABLE.open(encoding="utf-8-sig", newline="") as stream:
        require(list(csv.reader(stream)) == [list(map(str, r)) for r in table], "City table differs")
    print("Verified 179 links on 23 lists, 118 unique pages and 108 included buyer pages.")
    print("47 mentioned a 24-hour offer, 45 a seven-day closing and 32 both on 27 sites.")
    print("15 mentioned the offer only, 13 the closing only and 48 neither.")
    if args.related:
        print("Matched both earlier reviews. Of the 32, all mentioned date choice and two a stay.")
        print("31 used as-is wording. Of those, 15 described a possible visit.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        sys.exit(f"Check failed. {exc}")
