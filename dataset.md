US Flood Calendar, 2016–2025
DryScout · Version 1.0.0 · December 28, 2026

Interactive chart and citation
https://waterdamagerestorationplanotexas.com/data/flood-calendar/

Free JSON API and examples
https://waterdamagerestorationplanotexas.com/data/flood-api/

This release counts 69,541 NOAA Flood and Flash Flood event records across 3,133 reporting areas in the 50 states, Washington DC, American Samoa, Guam, Puerto Rico and the US Virgin Islands. The grouping is by recorded local start date. A report that crosses midnight counts once on its start date. Several reports may describe one storm. Use these data for descriptive comparisons, not warnings, predictions, damage estimates or property-level assessments.

Files

events.csv — 69,541 unique NOAA event_id values. episode_id can group multiple reports. start_date is the local calendar date as recorded in the source. event_type retains Flood or Flash Flood. area_id joins to areas.csv. Sort by start date, then event ID.

area_months.csv — 375,960 rows. One row per area_id and month (YYYY-MM) for all 120 months. The table covers only identifiers with at least one report in 2016–2025. Zero means no matching record in this snapshot. It does not show whether an area definition was active or a flood occurred. Do not equate missing areas to zero.

areas.csv — 3,133 observed NOAA reporting areas. area_id combines a two-letter state/territory abbreviation and a three-digit CZ_FIPS code, for example TX-085. Read noaa_state_code and noaa_cz_code as zero-padded strings. noaa_area_name is the original CZ_NAME. Do not interpret these identifiers as a current census boundary file. NOAA sometimes uses non-county areas, particularly in Alaska, and historical and territorial codes can differ from current Census codes.

states.csv — 55 rows. state and state_name identify a jurisdiction. area_count is the number of reporting areas present. Counts were recomputed from event rows.

sources.csv — Ten NOAA detail archive URLs with the release stamp 20261119, year, exact SHA-256 digest and number of included reports. NOAA may replace historic files. Check each checksum before comparing releases.

Measures

reports counts distinct event IDs. floods and flash_floods partition that count by NOAA type. episodes counts distinct episode IDs. start_dates counts distinct local calendar dates with at least one included event starting in the selected geography and period. To combine areas, deduplicate dates and episode IDs again from events.csv. Never add county date totals to obtain a state total. For Collin and Denton counties together, 20 and 28 distinct dates reduce to 40 unique dates because eight dates overlap.

Source and reproduction

NOAA National Centers for Environmental Information (NCEI), Storm Events Database, StormEvents_details files for 2016–2025, retrieved December 27, 2026.
https://www.ncei.noaa.gov/stormevents/
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf

Retain rows where CZ_TYPE = C and EVENT_TYPE is exactly Flood or Flash Flood. Construct start_date from BEGIN_YEARMONTH and BEGIN_DAY without a UTC conversion. Check uniqueness of EVENT_ID and derive area_id using the mapping in atlas.py. Group by area and month. Count the measures separately at each geography. To reproduce the five tables from the ZIP, put the ten compressed source files together and run the following command using Python 3.10 or later.

python3 atlas.py rebuilt path/to/noaa

The ZIP also includes SHA256SUMS.txt for the five derived tables. No dependencies outside the standard library are required. The extra locations.csv in the rebuilt folder is an intermediate lookup.

Reporting practices, event definitions and geographic coverage can change. One episode can affect multiple locations. These are neither independent storm counts nor an inventory of flooded properties. Coastal Flood, Lakeshore Flood and other named event types are excluded. NOAA makes no endorsement of DryScout.

Reuse

Please cite NOAA/NCEI as the underlying source. DryScout applied the filters, reconciled identifiers and calculated the summaries. Original contributions to the data compilation are available under Creative Commons Attribution 4.0 International. This does not restrict underlying public-domain facts or license third-party material, site design or trademarks.
https://creativecommons.org/licenses/by/4.0/

Suggested citation
DryScout (2026). US Flood Calendar, 2016–2025, v1.0.0. Derived from NOAA/NCEI Storm Events Database. https://waterdamagerestorationplanotexas.com/data/flood-calendar/
