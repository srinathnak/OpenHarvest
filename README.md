# OpenHarvest (working name)

Experimental offline data-integrity and agricultural market-price auditing toolkit. Core commands run offline without third-party Python runtime dependencies; optional research pilot scripts download public datasets. Python 3.10+.

## First real-data research pilot (13 December 2026)

The FAOSTAT pilot processed 1,319,583 actual producer-price and related observations, with the downloaded count matching the source catalogue. It flagged 56 nonpositive producer-price observations for expert review, not confirmed errors. See the [exploratory report](reports/faostat-2026-12-13.md), [machine-readable result](reports/faostat-2026-12-13.json) and [successful workflow](https://github.com/srinathnak/OpenHarvest/actions/runs/49122699289). All 40 unit tests in that pilot passed. The [completed follow-up](reports/faostat-review-2026-12-13.md) reproduced the exact snapshot and found 56 zero prices (no negative prices), all in the 1991–1995 SLC series across two area codes. Independent interpretation is still outstanding. The [pinned-snapshot follow-up guide](docs/faostat-review.md) explains how to separate zero and negative values, examine source flags and identify potentially related currency series without calling them duplicate errors.

## Research dashboard

Explore our historical findings on the [public OpenHarvest observatory](https://srinathnak.github.io/OpenHarvest/) ([website source](docs/index.html)) and [local preview / GitHub Pages setup instructions](docs/dashboard.md). The latest [matched currency-series investigation](reports/faostat-counterparts-2026-12-13.md) reproduced the pinned snapshot and found positive LCU and USD counterparts for all 56 SLC zero-price keys. All 56 tests passed in that pilot. This is an automated research result, not a proven conversion defect; independent expert review remains outstanding.

## Data Lab

[Open Data Lab](https://srinathnak.github.io/OpenHarvest/data-lab.html) for private browser-based agricultural CSV audits and exact before/after comparisons. No upload service or account required. The browser pilot supports the canonical CSV schema and bounded files; see [Data Lab documentation](docs/data-lab.md) for privacy, checks and limitations. New pages follow the [approved website design system](docs/design-system.md).

## Global Crop Explorer

[Explore historical producer prices](https://srinathnak.github.io/OpenHarvest/crop-explorer.html) by area, commodity and year. Annual FAOSTAT LCU, SLC and USD observations in separate series, with source flags and missing years preserved. The expanded pinned-source extraction verified 8,937 cereal price observations across 165 areas, with separate currency series. [See global coverage and attribution](reports/global-coverage-2026-12-13.md). The original eight-area pilot remains archived. Additional filtered CSVs can be imported locally. See the [source, reproduction and limitations guide](docs/crop-explorer.md).

## Harvest Atlas

[Explore worldwide source coverage](https://srinathnak.github.io/OpenHarvest/harvest-atlas.html). The Atlas visualizes area-level record counts, annual/monthly reporting and selected cereal price availability. The verified source extraction covers all 182 area codes and reconciles 1,319,583 records; see the [Atlas guide](docs/harvest-atlas.md).

## Market Watch

[Explore national agricultural data](https://srinathnak.github.io/OpenHarvest/market-watch.html): India's official MSP schedules, private AGMARKNET wholesale CSV import and a separate UK Defra index view. The verified Defra snapshot contains 198 monthly index observations across six series (January 2024–September 2026). Indian MSP schedules are sourced from Cabinet announcements; mandi CSV import is local-only. No live API is configured. A [manual AGMARKNET authorized pilot](docs/agmarknet-setup.md) is ready for credentials and source verification; no automatic publication. [Read the national source report](reports/market-watch-2026-12-13.md). See [national data sources and limitations](docs/market-watch.md).

## Multilingual access

The public overview and searchable India MSP schedules are available in eight translated languages alongside English: [Telugu](https://srinathnak.github.io/OpenHarvest/te.html), [Hindi](https://srinathnak.github.io/OpenHarvest/hi.html), [Spanish](https://srinathnak.github.io/OpenHarvest/es.html), [French](https://srinathnak.github.io/OpenHarvest/fr.html), [Portuguese](https://srinathnak.github.io/OpenHarvest/pt.html), [Arabic](https://srinathnak.github.io/OpenHarvest/ar.html), [Simplified Chinese](https://srinathnak.github.io/OpenHarvest/zh-cn.html) and [Bengali](https://srinathnak.github.io/OpenHarvest/bn.html), with English-language analysis tools linked explicitly. Translations are AI-assisted and await native-speaker review. No source values change; see the [localization guide](docs/localization.md). AGMARKNET API retrieval remains inactive.

## Why

Existing systems already collect and analyze agricultural prices. This project focuses on preserving original values, identifying data-quality problems, and explicitly distinguishing units, currencies, market stages and observation flags. It is not a live price service, an official data standard, or a recommendation engine.

## Quick start

```sh
git clone https://github.com/srinathnak/OpenHarvest.git
cd OpenHarvest
python -m pip install .
openharvest compare examples/before.csv examples/after.csv --key row_id
openharvest audit examples/prices.csv --as-of 2026-12-13 --stale-days 30
python -m unittest discover -s tests -v
```

Both demonstration commands intentionally exit 1 because the invented examples contain problems. Exit 0 = no changes (compare) or no errors (audit); audit warnings do not fail the command. Exit 2 = invalid input or arguments. JSON output can be redirected to a local file; reports may include sensitive original values, so review before sharing.

## Canonical input (experimental)

UTF-8 CSV with a header; comma-separated by default; `--delimiter` accepts comma, semicolon or tab. `compare` requires a stable unique key present in both files, detects exact lexical value changes, removed/added records and columns, and ignores row and column order. Changed keys are reported as removed and added, not matched heuristically.

`audit` requires these fields: country (three uppercase letters), market_id, commodity_id, date (YYYY-MM-DD), currency (three uppercase letters), price (positive decimal with dot), unit, price_type (retail, wholesale, farmgate), price_flag (observed, imputed, forecast, aggregate, mixed_actual_aggregate, estimated), source (nonempty identifier). Currency and country codes are checked for format only, not against official registries. Date freshness threshold is configurable and must be appropriate for the source's reporting period. Forecasts are distinguished from historical records. Supported weight units: g, kg, t, lb, or explicit positive quantities such as 50 kg. Unsupported units, such as bushels, are flagged rather than guessed. Values normalized to currency per kg remain in the original currency and price stage. Conversion does not imply market comparability, account for bulk discounts, or convert currency. Duplicate observation keys are warnings, not automatic deletions. Normalized prices use Decimal with 28 significant digits. The original input is never modified; normalized results include their original records.

## HDX HAPI integration (experimental)

The `openharvest-hapi` command audits a saved HDX HAPI Food Prices CSV, preserving original fields, reporting periods, source identifiers and input SHA-256. See [the adapter guide](docs/hapi.md) for mapping choices and how to conduct a reproducible pilot. No live data is fetched by the tool; the adapter has only been exercised with synthetic fixtures so far.

## Original WFP country files (experimental)

Use `openharvest-wfp` for WFP country CSV files with an explicit country code and source identifier. It recognizes the optional HXL metadata row and preserves original values. See [the WFP guide](docs/wfp.md) for the bounded Kenya pilot and reproducibility instructions. Real-data validation depends on successful download and review of results.

## FAOSTAT global producer prices (experimental)

Use `openharvest-faostat` to audit the official normalized FAOSTAT Producer Prices ZIP. It summarizes national annual and monthly observations by source element, unit and flag without inventing currency conversions or local markets. See [the FAOSTAT pilot guide](docs/faostat.md). The adapter has passed synthetic tests and a successful real-data audit; see the report above. Independent interpretation is still required.

## Scope and next steps

The example CSV files are invented; they are not actual market quotes. The FAOSTAT report is based on a real dataset. This is an exploratory prototype; no live market data, spreadsheet converter, official code lookup, translation system, or production-scale benchmark yet. The general CSV commands load data into memory; the FAOSTAT adapter reads rows incrementally and retains observation keys for duplicate checks. It cannot reconstruct lost data without a reference, identify all errors, or establish that a price is accurate. No automatic repair. Before adding data sources, verify their licensing, attribution, schema and update frequency. Planned pilot: map a small licensed WFP/HDX dataset into the canonical format, evaluate useful findings with actual data maintainers, and revise the contract. Build upon existing standards such as Frictionless Table Schema and FAO AGROVOC where appropriate rather than inventing incompatible ones. Do not claim endorsement or adoption by the organizations below.

References:
- FAO FPMA: https://www.fao.org/giews/food-prices/price-tool/en/
- HDX HAPI food prices: https://hdx-hapi.readthedocs.io/en/latest/data_usage_guides/food_security_nutrition_and_poverty/
- FAO AGROVOC: https://www.fao.org/agrovoc/
- Frictionless validation: https://framework.frictionlessdata.io/docs/guides/validating-data.html

See [CONTRIBUTING.md](CONTRIBUTING.md) and [pilot plan](docs/pilot.md). AI-assisted prototype; review before release. MIT license.
