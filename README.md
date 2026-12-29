# Middle America Homes

We build tools for homeowners who are deciding whether to sell. [Middle America Homes](https://middleamericahomes.com/) is based in Fort Wayne, Indiana. We buy houses in Indiana, Michigan, Ohio and Pennsylvania, and consider some properties in Alabama.

## Which county has the property record?

A mailing ZIP can lead you to the wrong office. Take **15003** in Pennsylvania. The Census area includes land in both Allegheny and Beaver counties. Check the county on your property tax bill, then compare the parcel number on the bill with the number in the county record. A garage or a lot across the alley can have a separate number.

[Find a county office by town, township or ZIP](https://middleamericahomes.com/property-records/) without entering an address. The lookup covers all 330 counties in our four primary states. It includes county offices, auditor directories, records portals and parcel maps. Coverage of a county in this directory is independent of whether we can make an offer on a specific home.

Select your state for a county map and a checklist of parcels to compare with an offer.

| State map | Counties | Census ZIP areas | Areas that cross counties within the state | Example | Both counties to check |
| --- | ---: | ---: | ---: | --- | --- |
| [Indiana](https://middleamericahomes.com/property-records/indiana/) | 92 | 807 | 359 | 46001 | Delaware and Madison |
| [Michigan](https://middleamericahomes.com/property-records/michigan/) | 83 | 993 | 342 | 48014 | Lapeer and St. Clair |
| [Ohio](https://middleamericahomes.com/property-records/ohio/) | 88 | 1,233 | 464 | 43003 | Delaware and Morrow |
| [Pennsylvania](https://middleamericahomes.com/property-records/pennsylvania/) | 67 | 1,833 | 361 | 15003 | Allegheny and Beaver |

## What should I check before accepting an offer?

Find the county on your bill first. Then choose a guide that covers your town.

| Area | A question the guide answers |
| --- | --- |
| [West Central Indiana](https://middleamericahomes.com/sell-your-house-fast-indiana/west-central-indiana/) | I found a septic pumping receipt. What else might a buyer ask for? |
| [West Michigan lakeshore](https://middleamericahomes.com/sell-your-house-fast-michigan/west-michigan-lakeshore/) | A buyer wants to keep renting my house to summer visitors. Which local office should we call? |
| [North Central Ohio](https://middleamericahomes.com/sell-your-house-fast-ohio/north-central-ohio/) | My driveway crosses a second lot. How do I check whether the offer includes it? |
| [Cambria County, Pennsylvania](https://middleamericahomes.com/sell-your-house-fast-pennsylvania/cambria-county/) | Is an old school tax bill already in the closing estimate? |

## Why does a search for 45107 show four counties?

The Census area for **45107** includes land in Brown, Clermont, Clinton and Warren counties in Ohio. A nearby search for **45177** points to Clinton County alone. Both numbers describe 2020 Census geography. The bill or deed tells you which office to check for your parcel.

Here are six examples from our [County ZIP summary](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/county_zip_summary.csv). The middle column counts the ZIP areas in that county that also reach another county. See the [source and calculation](https://github.com/middleamericahomes/middleamericahomes/blob/main/DATA.md#how-often-does-a-zip-area-cross-a-county-line) for all 330 counties.

| County | Shared ZIP areas | What else should I check? |
| --- | ---: | --- |
| Clinton, OH | 9 of 13 | [Does the price in Blanchester or Wilmington include the garage lot?](https://middleamericahomes.com/sell-your-house-fast-ohio/blanchester-wilmington/) |
| Montgomery, OH | 17 of 42 | [Which office has a Centerville rental inspection?](https://middleamericahomes.com/sell-your-house-fast-ohio/centerville/) |
| Trumbull, OH | 13 of 31 | [Who orders a final water reading in Girard or Niles?](https://middleamericahomes.com/sell-your-house-fast-ohio/trumbull-county/) |
| Hendricks, IN | 13 of 19 | [Where can I find the last building inspection in Avon?](https://middleamericahomes.com/sell-your-house-fast-indiana/hendricks-county/) |
| Kosciusko, IN | 13 of 21 | [What can a sewer project map tell me about a Webster Lake home?](https://middleamericahomes.com/sell-your-house-fast-indiana/kosciusko-county/) |
| Van Buren, MI | 16 of 23 | [Is the rental in South Haven city or in the township?](https://middleamericahomes.com/sell-your-house-fast-michigan/south-haven/) |

## Use the files offline

- [County offices and record links](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/counties.csv) has one row per county. Each row includes a question, a local search tip, a source link and a link to the same county on the map.
- [ZIP areas and counties](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/zcta_counties.csv) contains 6,830 matches for 4,866 Census areas. Keep all matches when a ZIP area crosses county lines. Area **54540** also extends into Wisconsin, beyond these files.
- [Local selling guides](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/selling_guides.csv) connects 180 counties to 100 city and regional guides. Some guides cover several counties. A guide may cover only part of a county.
- [Data notes and sources](https://github.com/middleamericahomes/middleamericahomes/blob/main/DATA.md) explain how to join the files and reproduce the counts.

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

## Comparing offers

Once you know which lots are included, compare offers on the same property. A higher price can leave less after repairs, fees and closing costs. Our [house offer calculator](https://middleamericahomes.com/compare-house-offers/) lets you change those amounts and compare estimates side by side.

*Directory snapshot, December 29, 2026. Geography from the 2020 U.S. Census. Some local portals require an account or charge for records. The files contain no homeowner or transaction records.*
