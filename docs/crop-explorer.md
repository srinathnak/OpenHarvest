# Global Crop Explorer (experimental)

[Open Crop Explorer](https://srinathnak.github.io/OpenHarvest/crop-explorer.html).

The current release displays annual FAOSTAT producer-price elements 5530, 5531 and 5532 separately: local currency, standard local currency and US dollars per metric tonne. Source values, flags, units and optional notes are retained as strings. No currency conversion, inflation adjustment, estimation, gap filling or live price feed. The chart uses numeric approximations for position only; the table and JSON preserve exact input values. Gaps interrupt line segments. One area/item series at a time. This is not a farm-gate-to-retail comparison or planting/selling recommendation.

## Worldwide coverage

The [expanded extraction report](../reports/global-coverage-2026-12-13.md) documents all source areas and the published selection. The current collection has 8937 observations in 165 area codes. The Atlas includes all 182 source area codes. The selection prioritizes 2015–2024 and includes 1991–2014 records only for area/item/element series with no recent observations. India's actual producer-price records in this archive end in 2008; later index records must not be interpreted as prices. Historical-only series, where available, are explicitly distinguished from recent prices. No values are converted. LCU/SLC values cannot be compared across countries.

## Original pilot subset (archived)

The extractor selects available annual records in 2015–2024 for commodity codes 15, 27 and 56 and ten named areas across six inhabited continents (Argentina, Australia, Brazil, Canada, France, India, Japan, Kenya, South Africa and United States of America). This is a selection rule, not a claim that every combination is present. Original area/item labels are used. The extractor requires the exact SHA-256 and row count of the audited archive; it refuses changed archives, duplicates and invalid selected values. The first extraction completed successfully: 193 observations across eight area codes, three commodity codes and 21 available series. See the [verified subset report](../reports/crop-explorer-2026-12-13.md). India and Argentina were absent from that original subset; the expanded collection now includes historical cereal-price records for both. The raw archive is not republished.

Run `python -m scripts.build_crop_explorer --archive /path/to/matching.zip` or use the bounded GitHub Actions workflow. Review selection, source rights and metadata before publishing the generated JSON. The complete raw archive is not redistributed.

FAO dataset metadata identifies CC BY 4.0; FAO database terms add attribution, no misrepresentation, no endorsement, restrictions on commercial promotion and third-party exceptions. See https://www.fao.org/contact-us/terms/db-terms-of-use/ and https://data.fao.org/catalog/dataset/47c17894-8ca1-4bd0-ba4d-6078e919e9b1 . A source citation is shown with the published data. Project code is MIT; source data remain subject to source terms.

## Local import

Download a filtered normalized CSV from FAOSTAT or extract a small compatible CSV locally. Select annual producer prices (5530, 5531 or 5532). Required headers: Area Code, Area, Item Code, Item, Element Code, Year, Months, Unit, Value, Flag; optional Note. Import accepts UTF-8, comma/semicolon/tab, up to 5 MiB and 25,000 rows using Data Lab's parser. Other elements and nonannual rows are excluded and counted; malformed selected values and duplicate annual keys are rejected. User-provided CSV provenance is not verified. The file is processed in memory; no upload service, storage, external script or network connection from the page scripts.

## Tests

Run `python -m unittest discover -s tests -p test_crop_subset.py -v` and `node --test tests/crop_explorer.test.cjs`. Browser tests use explicitly synthetic local fixtures to verify controls, gaps, download and desktop/mobile layout. Public data extraction is independently verified by its workflow. The interface reuses the approved OpenHarvest design system.
