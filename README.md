# OpenHarvest

**Open agricultural data. Reproducible research. Private data-quality tools.**

An independent, experimental open-source agricultural data observatory and CSV-integrity toolkit. Explore historical producer prices, investigate coverage and check your own agricultural records without uploading your files. The Python core runs offline without third-party runtime dependencies (Python 3.10+).

[Try the Python demo](docs/integration-pilot.md) · [PyPI release](https://pypi.org/project/openharvest-prototype/0.1.0rc6/) · [Explore the website](https://srinathnak.github.io/OpenHarvest/) · [Five-minute quick start](docs/quick-start.md) · [Contribute](CONTRIBUTING.md) · [Share feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=usability-feedback.md)

![Website browser checks](https://github.com/srinathnak/OpenHarvest/actions/workflows/dashboard-browser.yml/badge.svg) ![Python CI](https://github.com/srinathnak/OpenHarvest/actions/workflows/ci.yml/badge.svg) ![Website core tests](https://github.com/srinathnak/OpenHarvest/actions/workflows/data-lab.yml/badge.svg)

## The problem we solve

Agricultural data is distributed across government portals, international datasets and spreadsheet exports. Price measures, currencies, units, source flags and missing observations are easily confused. OpenHarvest helps researchers, agricultural economists and data teams discover available records, preserve their original values and investigate inconsistencies with reproducible checks. We are building a reusable reliability layer, not a live market feed or a crop recommendation service. User demand and independent domain validation are still being evaluated.

## Use OpenHarvest in your own Python project

The first experimental release, [`openharvest-prototype==0.1.0rc6`](https://pypi.org/project/openharvest-prototype/0.1.0rc6/), was uploaded to PyPI on 13 December 2026 through [Trusted Publishing](https://github.com/srinathnak/OpenHarvest/actions/runs/49145845912). The project is alpha-quality and has no production-readiness or stable API guarantee.

```sh
python -m pip install openharvest-prototype==0.1.0rc6
openharvest --help
```

Python 3.10+ is required. Install from a local checkout with `python -m pip install .` for development. The importable `openharvest.audit` and `openharvest.compare` functions return ordinary Python dictionaries and do not modify inputs. The following examples require the synthetic CSV files from the repository checkout; they are not installed as wheel data.

```python
from datetime import date
from openharvest import audit, compare

report = audit("examples/prices.csv", as_of=date(2026, 12, 13))
print(report["counts"])

diff = compare("examples/before.csv", "examples/after.csv", key="row_id")
print(diff["changed_cells"])
```

See the [Python integration guide](docs/python-api.md) and [release preparation guide](docs/package-release.md). The published distribution is `openharvest-prototype`; the import module is `openharvest`. The interface is experimental and may change. See the [first release record](reports/first-pypi-release-2026-12-13.md) and [public installation verification](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml).

## Try a concrete integration

A spreadsheet export may strip leading zeros from identifiers, reformat prices or replace an explicit mass quantity with an ambiguous package unit. Our [five-minute Python demo](docs/integration-pilot.md) generates two synthetic exports, runs the audit and exact comparison, and demonstrates why the edited file needs human review before downstream use. It uses the published package and does not require real agricultural data. We welcome [integration feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=integration-feedback.md), including cases where existing tools work better or our schema does not fit.

The public wheel's [hash-pinned download and fresh installation check](https://github.com/srinathnak/OpenHarvest/actions/runs/49146319574) passed. This verifies distribution functionality, not independent usage.

## Choose a tool

| Tool | Use it to |
|---|---|
| [Data Lab](https://srinathnak.github.io/OpenHarvest/data-lab.html#workspace) | Check agricultural CSVs and detect exact changes between spreadsheet exports |
| [Global Crop Explorer](https://srinathnak.github.io/OpenHarvest/crop-explorer.html#explorer) | Explore annual cereal prices by source area, currency and year |
| [Harvest Atlas](https://srinathnak.github.io/OpenHarvest/harvest-atlas.html#atlas) | Find source-area coverage, reporting years and missing series |
| [Market Watch](https://srinathnak.github.io/OpenHarvest/market-watch.html#market-watch) | Inspect Indian MSP schedules, locally import mandi CSVs and explore UK price indices |

No account is required. Start with Data Lab's **Try sample data** button. The example records are invented and intentionally contain problems. The public website is a historical-data research prototype, not a live price feed or farming recommendation system.

## What the evidence supports

The pinned FAOSTAT audit examined 1,319,583 records across 182 area codes. The published cereal selection contains 8,937 observations across 165 source areas. These counts describe coverage, not users or countries. The 56 historical zero-price keys are review candidates, not confirmed source errors. Independent interpretation is outstanding. [Global coverage report](reports/global-coverage-2026-12-13.md) · [Currency counterpart analysis](reports/faostat-counterparts-2026-12-13.md)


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

## Python CLI quick start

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

UTF-8 CSV with a header; comma-separated by default; `--delimiter` accepts comma, semicolon or tab. `compare` requires a stable unique key present in both files, detects exact lexical value changes, removed/added records and columns, and ignores row and column order. Changed keys are reported as removed and added, not matched heuristically. For larger exports, use `openharvest compare-disk original.csv revised.csv --key row_id`; see the [disk-backed engine guide](docs/disk-comparison.md) for scratch storage and limits.

`audit` requires these fields: country (three uppercase letters), market_id, commodity_id, date (YYYY-MM-DD), currency (three uppercase letters), price (positive decimal with dot), unit, price_type (retail, wholesale, farmgate), price_flag (observed, imputed, forecast, aggregate, mixed_actual_aggregate, estimated), source (nonempty identifier). Currency and country codes are checked for format by default. Python callers may supply a [reviewed hash-pinned registry manifest](docs/code-registries.md) for optional membership checks; no official list is bundled and historical validity is not established. Date freshness threshold is configurable and must be appropriate for the source's reporting period. Forecasts are distinguished from historical records. Supported weight units: g, kg, t, lb, or explicit positive quantities such as 50 kg. Unsupported units, such as bushels, and nonpositive explicit quantities are audit errors for this mass-normalization contract; no conversion is guessed. Values normalized to currency per kg remain in the original currency and price stage. Conversion does not imply market comparability, account for bulk discounts, or convert currency. Every member of a repeated canonical observation key is an error and excluded from normalization; no record is selected as the winner or deleted from the input. Audit v2 reports explicit normalized/excluded counts and completeness, input SHA-256 and effective limits. See the [audit contract](docs/audit-contract.md). Normalized prices use Decimal with 28 significant digits. The original input is never modified; normalized results include their original records.

## HDX HAPI integration (experimental)

The `openharvest-hapi` command audits a saved HDX HAPI Food Prices CSV, preserving original fields, reporting periods, source identifiers and input SHA-256. See [the adapter guide](docs/hapi.md) for mapping choices and how to conduct a reproducible pilot. No live data is fetched by the tool; the adapter has only been exercised with synthetic fixtures so far.

## Original WFP country files (experimental)

Use `openharvest-wfp` for WFP country CSV files with an explicit country code and source identifier. It recognizes the optional HXL metadata row and preserves original values. See [the WFP guide](docs/wfp.md) for the bounded Kenya pilot and reproducibility instructions. Real-data validation depends on successful download and review of results.

## FAOSTAT global producer prices (experimental)

Use `openharvest-faostat` to audit the official normalized FAOSTAT Producer Prices ZIP. It summarizes national annual and monthly observations by source element, unit and flag without inventing currency conversions or local markets. See [the FAOSTAT pilot guide](docs/faostat.md). The adapter has passed synthetic tests and a successful real-data audit; see the report above. Independent interpretation is still required.

## Scope and next steps

The example CSV files are invented; they are not actual market quotes. The FAOSTAT report is based on a real dataset. This is an exploratory prototype; no live market data, spreadsheet converter, bundled official code lists, complete localization of advanced tools, or production-scale benchmark yet. The general Python CSV commands use bounded in-memory snapshots with configurable per-file and per-report limits and exact-byte SHA-256 provenance. See [resource limits](docs/resource-limits.md). The FAOSTAT adapter reads rows incrementally and retains observation keys for duplicate checks. The optional [disk-backed comparison engine](docs/disk-comparison.md) uses temporary SQLite indexes for exact keyed comparisons with larger bounded inputs. Disk-backed canonical agricultural auditing remains unimplemented. It cannot reconstruct lost data without a reference, identify all errors, or establish that a price is accurate. No automatic repair. Before adding data sources, verify their licensing, attribution, schema and update frequency. Next priority: evaluate the existing website with real users and invite independent review of findings. WFP/HDX live validation remains outstanding. Expand sources only when access and reuse permissions are clear. Build upon existing standards such as Frictionless Table Schema and FAO AGROVOC where appropriate rather than inventing incompatible ones. Do not claim endorsement or adoption by the organizations below.

References:
- FAO FPMA: https://www.fao.org/giews/food-prices/price-tool/en/
- HDX HAPI food prices: https://hdx-hapi.readthedocs.io/en/latest/data_usage_guides/food_security_nutrition_and_poverty/
- FAO AGROVOC: https://www.fao.org/agrovoc/
- Frictionless validation: https://framework.frictionlessdata.io/docs/guides/validating-data.html

See [CONTRIBUTING.md](CONTRIBUTING.md) and [pilot plan](docs/pilot.md). AI-assisted prototype; review before release. MIT license.

## Public pilot

We welcome feedback, including problems and limitations. Try the [five-minute walkthrough](docs/quick-start.md) and use the [feedback template](https://github.com/srinathnak/OpenHarvest/issues/new?template=usability-feedback.md). The [user testing guide](docs/user-testing.md) sets a target of five willing participants and an independent research review; these are not claimed achievements. No outreach, adoption, usage analytics or endorsements are implied.
