# How to use the county files

The three CSVs are UTF-8 with a header row. Read `county_geoid` and `zcta` as five-character strings. The county identifier combines a two-digit state code with a three-digit county code. It disambiguates names such as Allen County in Indiana and Allen County in Ohio.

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

## City and regional selling guides

[Local selling guides](data/selling_guides.csv) lists the choices offered by the [property records finder](https://middleamericahomes.com/property-records/) on December 28, 2026. The table pairs each county with every applicable guide. A row contains `county_geoid`, `state`, `county`, `guide_name` and `selling_url`. Use `selling_url` to open the selling guide. The `guide_url` field in the county directory opens a map and checklist.

| County location | Counties with a guide | County and guide pairs |
| --- | ---: | ---: |
| Indiana | 71 | 87 |
| Michigan | 36 | 52 |
| Ohio | 49 | 62 |
| Pennsylvania | 22 | 26 |
| Total | 178 | 227 |

The table has 94 distinct guide URLs. A region can cross state lines. The Michiana guide includes places in Berrien and Cass counties in Michigan. The Greater Cincinnati guide includes places in Dearborn and Franklin counties in Indiana. Use the state shown in the county row even when the link points to a neighboring state.

Match on `county_geoid` and keep all county rows, including those without a guide. In 3,275 ZIP areas, at least one possible county has a guide. Of those areas, 1,166 span multiple counties in the directory. To count ZIP areas, count each `zcta` just once after matching. Check the listed towns before using a guide for a specific property.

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
