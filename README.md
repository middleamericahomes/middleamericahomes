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

## Use the files offline

- [County offices and record links](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/counties.csv) has one row per county. Each row includes a question, a local search tip, a source link and a link to the same county on the map.
- [ZIP areas and counties](https://github.com/middleamericahomes/middleamericahomes/blob/main/data/zcta_counties.csv) contains 6,830 matches for 4,866 Census areas. Keep all matches when a ZIP area crosses county lines. Area **54540** also extends into Wisconsin, beyond these files.
- [Data notes and sources](https://github.com/middleamericahomes/middleamericahomes/blob/main/DATA.md) explain how to join the files and reproduce the counts.

[Download the directory](https://github.com/middleamericahomes/middleamericahomes/archive/refs/heads/main.zip) and unzip it. From the folder containing `lookup.py`, try these commands with Python 3.9 or newer. The lookup reads the two files on your computer. It makes no network requests.

```sh
python3 lookup.py 15003
python3 lookup.py 15003 --tips
python3 lookup.py --check
```

Add `--tips` to read each county’s search instructions offline. Only opening a link requires a connection.

You can also open the CSVs in a spreadsheet. Filter the second file by `zcta` and match each `county_geoid` in the first. Compare the results with the tax bill before contacting an office. A postal ZIP by itself cannot establish which county contains a house.

## Comparing offers

Once you know which lots are included, compare offers on the same property. A higher price can leave less after repairs, fees and closing costs. Our [house offer calculator](https://middleamericahomes.com/compare-house-offers/) lets you change those amounts and compare estimates side by side.

*Directory snapshot, December 28, 2026. Geography from the 2020 U.S. Census. Some local portals require an account or charge for records. The files contain no homeowner or transaction records.*
