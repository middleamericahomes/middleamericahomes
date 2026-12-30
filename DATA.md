# How to use the county files

The four CSVs are UTF-8 with a header row. Read `county_geoid` and `zcta` as five-character strings. The county identifier combines a two-digit state code with a three-digit county code. It disambiguates names such as Allen County in Indiana and Allen County in Ohio.

## County offices

[County directory](data/counties.csv) contains 330 distinct county identifiers. Each row gives the two-letter state, county name, kind of resource and HTTPS address of the office or search. The `record_url` column uses 239 distinct destinations. For example, all 92 Indiana counties use the same state lookup. Join rows on the county identifier to keep those counties separate.

Four more columns help you use the office links. The first five columns keep their original order.

| Column | What you can do with it |
| --- | --- |
| `question` | Find a problem that comes up in a search for this county. |
| `tip` | Read the instructions without going online. |
| `source_url` | Check the local reference for the tip. This can be the same as `record_url`. |
| `guide_url` | Open the county section on the appropriate state map. |

For example, the [Allen County, Indiana guide](https://middleamericahomes.com/property-records/indiana/#allen) explains how to shorten a Fort Wayne street search and how to enter the parcel number. The [Allen County, Ohio guide](https://middleamericahomes.com/property-records/ohio/#allen) uses a different county office. Match the state and county before you choose a link.

These starting points can help if a local link changes.

- In **Indiana**, use the [state tax bill lookup](https://gateway.ifionline.org/TaxBillLookUp/Default.aspx) or contact the [county assessors](https://www.in.gov/dlgf/local-officials/assessors/). Use the year the bill was payable.
- In **Michigan**, start with the [Michigan Association of Counties](https://micounties.org/michigan-counties/). Some searches are maintained by a city or township. Look for the name on the tax bill.
- In **Ohio**, start with the [County Auditors’ Association of Ohio](https://caao.org/auditors-directory/). Follow the county entry to the auditor’s site.
- In **Pennsylvania**, use the [County Commissioners Association of Pennsylvania](https://www.pacounties.org/county-resources/counties-by-class/). County records may be under assessment, real estate or mapping.

The directory reflects the public office links in [our property records finder](https://middleamericahomes.com/property-records/) on December 28, 2026. It includes third-party providers. County staff can help confirm the correct record.

## Census geography

[ZIP area relationships](data/zcta_counties.csv) uses the Census Bureau’s [2020 relationship files](https://www.census.gov/geographies/reference-files/time-series/geo/relationship-files.2020.html), specifically the [national ZCTA-to-county table](https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt). A [ZIP Code Tabulation Area](https://www.census.gov/programs-surveys/geography/guidance/geo-areas/zctas.html) approximates where a postal ZIP is used. Some delivery and PO Box codes lack a corresponding area. Postal routes can change.

| Column | Meaning |
| --- | --- |
| `zcta` | Census ZIP area, from `GEOID_ZCTA5_20` |
| `county_geoid` | County identifier, from `GEOID_COUNTY_20` |
| `state`, `county` | State abbreviation and county name for quick filtering |
| `land_m2` | Land area of the overlap in square meters, from `AREALAND_PART` |
| `counties_in_directory` | Number of counties in the four states that share land with this ZIP area |
| `counties_outside_directory` | Additional counties outside these states sharing land with the same ZIP area |

To reproduce the selection, read the national file as pipe-separated text. Keep rows with a ZIP area, a county identifier and positive land area. Count distinct counties for each ZIP area across the whole country. Then keep county identifiers beginning with 18 (IN), 26 (MI), 39 (OH) or 42 (PA). Subtract each ZIP area's retained count from its national count to get the outside count. Each row in the result is one distinct ZIP-area and county pair.

Count distinct ZIP areas rather than summing the repeated counts. There are 1,526 areas shared by several counties in these four states. One additional area, 54540, includes land in Gogebic County, Michigan and Vilas County, Wisconsin. Only the Michigan office is listed here.

A large land overlap says nothing about where a particular house sits. Keep even small overlaps. The files contain no parcel boundaries, street addresses, owner names, property values or transaction history.

## How often does a ZIP area cross a county line?

[County ZIP summary](data/county_zip_summary.csv) groups the 2020 Census relationships above by county. Each row identifies a county by its five-digit `county_geoid`, `state` and `county`.

| Column | How to read it |
| --- | --- |
| `zip_areas` | Number of distinct ZIP Code Tabulation Areas with land in this county |
| `shared_areas` | How many of those areas also have land in at least one other U.S. county |
| `three_or_more_counties` | How many of the shared areas reach at least three counties in total |
| `example_shared_zcta` | Lowest numbered shared area, if one exists |

For example, 13 Census ZIP areas have land in Clinton County, Ohio. Nine extend into another county. Six of those nine reach at least three counties. The 45107 area touches Brown, Clermont, Clinton and Warren counties. In contrast, the 45177 area falls entirely in Clinton County in this table. Use the county on the parcel record to confirm a specific home.

Each shared area counts once for every county it touches. Summing the rows would double-count those areas. The county table includes cross-state overlaps, even outside our four states. The [state table below](#state-maps-and-counts) counts only overlaps between counties in that state. These figures describe geography and tell us nothing about how many residents live in the overlap.

To verify the published numbers locally, extract the repository and run `python3 county_summary.py --check`. Run `python3 county_summary.py` to print a fresh copy of the table. Both commands use the included local files.

## City and regional selling guides

[Local selling guides](data/selling_guides.csv) lists the choices offered by the [property records finder](https://middleamericahomes.com/property-records/) on December 29, 2026. The table pairs each county with every applicable guide. A row contains `county_geoid`, `state`, `county`, `guide_name` and `selling_url`. Use `selling_url` to open the selling guide. The `guide_url` field in the county directory opens a map and checklist.

| County location | Counties with a guide | County and guide pairs |
| --- | ---: | ---: |
| Indiana | 71 | 89 |
| Michigan | 36 | 54 |
| Ohio | 51 | 67 |
| Pennsylvania | 22 | 26 |
| Total | 180 | 236 |

The table has 100 distinct guide URLs. A region can cross state lines. The Michiana guide includes places in Berrien and Cass counties in Michigan. The Greater Cincinnati guide includes places in Dearborn and Franklin counties in Indiana. Use the state shown in the county row even when the link points to a neighboring state.

Match on `county_geoid` and keep all county rows, including those without a guide. In 3,289 ZIP areas, at least one possible county has a guide. Of those areas, 1,168 span multiple counties in the directory. To count ZIP areas, count each `zcta` just once after matching. Check the listed towns before using a guide for a specific property.

## Check the join

```python
import csv
from pathlib import Path

data = Path("data")
with (data / "counties.csv").open(encoding="utf-8", newline="") as f:
    counties = {row["county_geoid"]: row for row in csv.DictReader(f)}
with (data / "zcta_counties.csv").open(encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["zcta"] == "43003":
            office = counties[row["county_geoid"]]
            print(office["county"], office["record_url"])
```

Expect one Ohio auditor entry for Delaware County and one for Morrow County. The local `lookup.py --check` command also checks for unknown counties, duplicate pairs, malformed links and inconsistent counts. It does not contact the offices or test website availability.

## State maps and counts

| State map | Counties | Census ZIP areas | Areas that cross counties within the state | Example | Both counties to check |
| --- | ---: | ---: | ---: | --- | --- |
| [Indiana](https://middleamericahomes.com/property-records/indiana/) | 92 | 807 | 359 | 46001 | Delaware and Madison |
| [Michigan](https://middleamericahomes.com/property-records/michigan/) | 83 | 993 | 342 | 48014 | Lapeer and St. Clair |
| [Ohio](https://middleamericahomes.com/property-records/ohio/) | 88 | 1,233 | 464 | 43003 | Delaware and Morrow |
| [Pennsylvania](https://middleamericahomes.com/property-records/pennsylvania/) | 67 | 1,833 | 361 | 15003 | Allegheny and Beaver |

### Example in Ohio

The Census area for **45107** includes land in Brown, Clermont, Clinton and Warren counties in Ohio. A nearby search for **45177** points to Clinton County alone. Both numbers describe 2020 Census geography. The bill or deed tells you which office to check for your parcel.

## Use the lookup offline

[Download the directory](https://github.com/middleamericahomes/middleamericahomes/archive/refs/heads/main.zip) and unzip it. From the folder containing `lookup.py`, try these commands with Python 3.9 or newer. The lookup reads the files on your computer. It makes no network requests.

```sh
python3 lookup.py 15003
python3 lookup.py 15003 --tips
python3 lookup.py 15003 --guides
python3 lookup.py --check
python3 county_summary.py --check
```

Add `--tips` to read each county’s search instructions and `--guides` to see local selling guides. You can use both together. For **15003**, the Allegheny County result includes the Pittsburgh guide. Beaver County has a county map and checklist but no separate selling guide in this edition. Only opening a link requires a connection.

You can also open the CSVs in a spreadsheet. Filter `zcta_counties.csv` by `zcta` and find each `county_geoid` in the other files. Compare the results with the tax bill before contacting an office. A postal ZIP by itself cannot establish which county contains a house.

## Other data for sellers

[When do I have to hand over the keys?](closing-and-moving/README.md) compares what 118 linked pages said about choosing a closing day and staying afterward. The December 30, 2026 review includes a table for 23 city lists, the source links and an offline way to check the counts.
