"""Rebuild the as-is table and check its overlap with closing dates. Python 3.9+, offline."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DATE = "2026-12-30"
SOURCE = HERE / f"buyer-pages-{DATE}.csv"
COUNTS = HERE / f"city-counts-{DATE}.csv"
CLOSING = HERE.parent / "closing-and-moving" / SOURCE.name
VISITS = HERE / f"visit-check-{DATE}.csv"
EXPLICIT = {"Walkthrough", "Other visit words"}
METHOD = "https://middleamericahomes.com/can-an-as-is-offer-change/#how-we-counted"
COMPANY = {"Company page", "Mobile homes"}
KINDS = COMPANY | {"Clever profile", "Comparison service", "Matching service"}
BOTH = ("Company process", "General guidance")
GROUPS = {
    ("No", "Not checked", "Not checked"): "outside",
    ("Yes", "No", "No matching wording"): "other_words",
    ("Yes", "Yes", "No"): "excluded",
    ("Yes", "Yes", "General guidance"): "guide",
    ("Yes", "Yes", "Company process"): "process",
}
KEYS = ["Review date", "Name", "Source type", "City lists"]
LABELS = ["As is wording", "Walkthrough wording", "Walkthrough in a cash sale"]
FIELDS = KEYS + LABELS + ["Note", "Source URL", "Method"]
HEADER = ["City", "State", "Linked pages", "As is wording", "Both word matches",
          "Other use of walkthrough", "Walkthrough in cash sale", "Company process",
          "General guidance", "Company pages with as is wording", "Additional visit descriptions",
          "Broader visit count", "Broader company count"]
STAY = {"Possible by agreement", "Past example only", "Separate retail program"}


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def load_sources(path):
    unique, cities = {}, defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        require(rows.fieldnames == FIELDS, "Source columns changed")
        for n, r in enumerate(rows, 2):
            err = f"Source row {n}"
            require(None not in r and all(v is not None and (k == "Note" or v.strip())
                                          for k, v in r.items()), f"{err}: missing or extra field")
            url = r["Source URL"]
            parsed = urlsplit(url)
            require(parsed.scheme == "https" and parsed.hostname and url == url.strip(),
                    f"{err}: invalid address")
            require(url not in unique, f"{err}: duplicate address")
            require(r["Review date"] == DATE and r["Method"] == METHOD, f"{err}: different review")
            require(r["Source type"] in KINDS, f"{err}: unknown type")
            which = GROUPS.get(tuple(r[k] for k in LABELS))
            require(which, f"{err}: unknown or inconsistent answers")
            require(bool(r["Note"].strip()) == (r["Walkthrough wording"] == "Yes"),
                    f"{err}: check the context note")
            if which in ("guide", "process"):
                require((r["Source type"] in COMPANY) == (which == "process"),
                        f"{err}: check the source type")
            places = r["City lists"].split(" · ")
            require(len(places) == len(set(places)), f"{err}: repeated city")
            for place in places:
                city, sep, state = place.rpartition(", ")
                require(sep and city and city == city.strip() and state in {"AL", "IN", "MI", "OH"},
                        f"{err}: invalid city or state")
                cities[state, city].append(r)
            unique[url] = r
    return unique, cities


def check_visits(rows, path):
    """The second pass uses only the 100 pages that contained the as-is phrase."""
    by_url = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        visits = csv.DictReader(handle)
        require(visits.fieldnames == KEYS + ["Visit evidence", "What we found", "Source URL"],
                "Visit columns changed")
        for n, v in enumerate(visits, 2):
            error = f"Visit row {n}"
            u = v["Source URL"]
            require(None not in v and all(t and t.strip() for t in v.values()),
                    f"{error}: missing or extra field")
            require(u in rows and u not in by_url and rows[u]["As is wording"] == "Yes",
                    f"{error}: unexpected or repeated source")
            require(all(v[k] == rows[u][k] for k in KEYS), f"{error}: source differs")
            code = v["Visit evidence"]
            require(code in EXPLICIT | {"Unclear or outside rule"}, f"{error}: unknown code")
            require((code == "Walkthrough") == (rows[u]["Walkthrough in a cash sale"] in BOTH),
                    f"{error}: original group differs")
            by_url[u] = code
    require(set(by_url) == {u for u, r in rows.items() if r["As is wording"] == "Yes"},
            "Second pass is incomplete")
    require(len({urlsplit(u).hostname for u, v in by_url.items() if v in EXPLICIT}) == 42,
            "Broader site count changed")
    return by_url


def tally(rows, visits):
    c = Counter(GROUPS[tuple(r[k] for k in LABELS)] for r in rows)
    cash = c["process"] + c["guide"]
    words = cash + c["excluded"]
    company = sum(r["Source type"] in COMPANY and r["As is wording"] == "Yes" for r in rows)
    extra = sum(visits.get(r["Source URL"]) == "Other visit words" for r in rows)
    wider = [r for r in rows if visits.get(r["Source URL"]) in EXPLICIT]
    require(len(wider) == cash + extra, "Unexpected overlap in second pass")
    return [sum(c.values()), words + c["other_words"], words, c["excluded"],
            cash, c["process"], c["guide"], company, extra, len(wider),
            sum(r["Source type"] in COMPANY for r in wider)]


def check_overlap(rows, path, visits):
    """Count each address once among pages using as is and offering a choice of closing date."""
    seen, counts, companies = set(), Counter(), Counter()
    wider, stays = Counter(), Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for entry in csv.DictReader(handle):
            url = entry["Source URL"]
            require(url in rows and url not in seen, "The two lists no longer match")
            seen.add(url)
            r = rows[url]
            require(all(r[k] == entry[k] for k in KEYS), f"Different source records for {url}")
            require(entry["Choice of closing date"] in ("Mentioned", "No clear mention")
                    and entry["Stay after closing"] in STAY | {"No clear mention"},
                    "Unexpected closing labels")
            if r["As is wording"] == "Yes" and entry["Choice of closing date"] == "Mentioned":
                pair = r["Walkthrough in a cash sale"] in BOTH, entry["Stay after closing"] in STAY
                counts[pair] += 1
                included = visits[url] in EXPLICIT
                wider[included, pair[1]] += 1
                if included and pair[1]:
                    stays[entry["Stay after closing"]] += 1
                if r["Source type"] in COMPANY:
                    companies[pair] += 1
    require(seen == set(rows), "Missing closing records")
    order = [(True, True), (True, False), (False, True), (False, False)]
    require([wider[v] for v in order] == [4, 46, 3, 39], "Broader overlap changed")
    require(stays == {"Possible by agreement": 2, "Past example only": 2},
            "Types of stay in second pass changed")
    require([counts[v] for v in order] == [1, 32, 6, 53], "Combined results changed")
    require([companies[v] for v in order] == [1, 31, 3, 47], "Combined company counts changed")


def recount():
    unique, cities = load_sources(SOURCE)
    rows = list(unique.values())
    visits = check_visits(unique, VISITS)
    require(tally(rows, visits) == [118, 100, 41, 6, 35, 34, 1, 90, 18, 53, 50],
            "Overall counts changed")
    require(sum(r["Source type"] in COMPANY for r in rows) == 108, "Company count changed")
    hosts = {urlsplit(u).hostname for u, r in unique.items() if r[LABELS[-1]] in BOTH}
    require(len(hosts) == 25, "Site count changed")
    require(len(cities) == 23 and sum(map(len, cities.values())) == 179, "City coverage changed")
    table = [[city, state, *tally(cities[state, city], visits)] for state, city in sorted(cities)]
    check_overlap(unique, CLOSING, visits)
    return [HEADER, *table]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="Write the city table to standard output")
    args = parser.parse_args()
    table = recount()
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows(table)
        return
    with COUNTS.open(encoding="utf-8-sig", newline="") as handle:
        require(list(csv.reader(handle)) == [list(map(str, row)) for row in table],
                "Published city counts differ")
    print("Verified 179 links across 23 lists and 118 distinct pages.")
    print("100 used as is. 41 had both word matches. 35 described a walkthrough in a cash sale.")
    print("The 35 pages included 34 company descriptions and one comparison site's guidance.")
    print("Counting other ways to describe a visit adds 18 pages, for 53 in total.")
    print("92 used as is and mentioned choosing a closing day. 33 met our walkthrough rule,")
    print("7 mentioned a stay, and 1 met both rules. Under the broader rule, 4 met both.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, csv.Error) as exc:
        sys.exit(f"Check failed: {exc}")
