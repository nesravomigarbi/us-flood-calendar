# US Flood Calendar, 2016–2025

When several flood reports start on the same day, counting reports can give a very different answer from counting dates. This dataset keeps both measures and the NOAA episode ID behind them.

[Explore the calendar and download charts](https://waterdamagerestorationplanotexas.com/data/flood-calendar/) · [Free JSON API and examples](https://waterdamagerestorationplanotexas.com/data/flood-api/) · [NOAA Storm Events](https://www.ncei.noaa.gov/stormevents/)

## Coverage

This release contains 69,541 Flood and Flash Flood records from 3,133 NOAA reporting areas across all 50 states, DC and four US territories. Every area in the dataset has at least one report in the decade. The monthly panel explicitly includes months with zero reports. It does not include areas with no recorded events over the entire period.

## Example from North Texas

Collin County has 20 distinct start dates and Denton County has 28. Eight dates occur in both. The two counties together have 40 distinct local dates, 37 episode IDs and 75 reports. Of the 40 dates, 23 occurred from April through June. These are counts for the whole two-county area. They cannot establish risk at a property or within the city of Plano.

## Five tables

| File | Rows | Unit |
| --- | ---: | --- |
| [area_months.csv](area_months.csv) | 375,960 | Reporting area × calendar month |
| [events.csv](events.csv) | 69,541 | One NOAA event ID |
| [areas.csv](areas.csv) | 3,133 | One NOAA reporting area observed during the period |
| [states.csv](states.csv) | 55 | State, DC or territory |
| [sources.csv](sources.csv) | 10 | Annual archive, download URL, SHA-256 digest and report count |

Use `area_id` as a text join key. The NOAA geographic labels and codes refer to the original reporting areas. They are not a current county boundary crosswalk, particularly in Alaska. Zero means no matching report, which can reflect changes in coverage. See the [data dictionary and limitations](dataset.md).

## Run a query

This DuckDB query compares counts for the two counties. It deduplicates dates across the area rather than adding county totals.

```sql
SELECT count(*) AS reports,
       count(DISTINCT episode_id) AS episodes,
       count(DISTINCT start_date) AS start_dates
FROM read_csv_auto('events.csv')
WHERE area_id IN ('TX-085', 'TX-121');
```

With Python 3.10 or later, the same result is available as JSON without signing up. Set a descriptive `User-Agent` for your application. Cloudflare may return HTTP 403 (error 1010) for the default Python client.

```python
import json
from urllib.request import Request, urlopen

url = "https://waterdamagerestorationplanotexas.com/api/v1/plano.json"
request = Request(url, headers={"User-Agent": "DryScout-Example/1.0"})
with urlopen(request, timeout=15) as response:
    calendar = json.load(response)
print(calendar["totals"])
assert calendar["totals"]["start_dates"] == 40
```

[OpenAPI 3.0 specification](openapi.json) · [Area index](https://waterdamagerestorationplanotexas.com/api/v1/areas.json)

## Reproduction

Download the ten compressed source files listed in `sources.csv` into `noaa/` and verify their hashes. NOAA may replace historic releases. The script uses the Python standard library. Run these commands from the repository root on macOS or Linux.

```sh
python3 atlas.py rebuilt noaa
(cd rebuilt && shasum -a 256 -c ../SHA256SUMS.txt)
```

## Source and reuse

Source data from NOAA/NCEI, Storm Events Database, 2016–2025 annual detail files, November 19, 2026 release. Selected county-coded Flood and Flash Flood records by reported local start date. Reporting practices and boundaries can change. No endorsement by NOAA is implied.

Suggested credit — DryScout (2026), [US Flood Calendar, 2016–2025](https://waterdamagerestorationplanotexas.com/data/flood-calendar/), v1.0.0, derived from NOAA/NCEI Storm Events Database.

The original data compilation is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Public-domain facts remain free to use.
