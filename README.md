# OpenHarvest (working name)

Experimental offline data-integrity and agricultural market-price auditing toolkit. No network requests or third-party Python runtime dependencies. Python 3.10+.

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

Use `openharvest-faostat` to audit the official normalized FAOSTAT Producer Prices ZIP. It summarizes national annual and monthly observations by source element, unit and flag without inventing currency conversions or local markets. See [the FAOSTAT pilot guide](docs/faostat.md). The adapter has synthetic tests; a successful real-data audit and independent interpretation are still required.

## Scope and next steps

All examples are invented; they are not actual market quotes. This is an exploratory proof of concept; no verified real-data pilot, live external integration, spreadsheet converter, official code lookup, live market data, translation system, or production-scale benchmark yet. The code loads CSV data into memory and is intended for small files. It cannot reconstruct lost data without a reference, identify all errors, or establish that a price is accurate. No automatic repair. Before adding data sources, verify their licensing, attribution, schema and update frequency. Planned pilot: map a small licensed WFP/HDX dataset into the canonical format, evaluate useful findings with actual data maintainers, and revise the contract. Build upon existing standards such as Frictionless Table Schema and FAO AGROVOC where appropriate rather than inventing incompatible ones. Do not claim endorsement or adoption by the organizations below.

References:
- FAO FPMA: https://www.fao.org/giews/food-prices/price-tool/en/
- HDX HAPI food prices: https://hdx-hapi.readthedocs.io/en/latest/data_usage_guides/food_security_nutrition_and_poverty/
- FAO AGROVOC: https://www.fao.org/agrovoc/
- Frictionless validation: https://framework.frictionlessdata.io/docs/guides/validating-data.html

See [CONTRIBUTING.md](CONTRIBUTING.md) and [pilot plan](docs/pilot.md). AI-assisted prototype; review before release. MIT license.
