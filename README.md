<p align="center"><img src="docs/assets/harvest-mark.svg" alt="OpenHarvest wheat mark" width="80"></p>

# OpenHarvest

**Open-source agricultural data reliability tools.**

OpenHarvest helps researchers, agricultural economists and developers discover available agricultural data, validate price records and detect exact changes between CSV exports before downstream analysis. It preserves original values and records the evidence needed to review findings.

[Website](https://srinathnak.github.io/OpenHarvest/) · [PyPI prerelease](https://pypi.org/project/openharvest-prototype/0.1.0rc6/) · [Five-minute Python demo](docs/integration-pilot.md) · [Documentation](docs/guide.md) · [Contribute](CONTRIBUTING.md)

[![Python CI](https://github.com/srinathnak/OpenHarvest/actions/workflows/ci.yml/badge.svg)](https://github.com/srinathnak/OpenHarvest/actions/workflows/ci.yml)
[![Browser checks](https://github.com/srinathnak/OpenHarvest/actions/workflows/dashboard-browser.yml/badge.svg)](https://github.com/srinathnak/OpenHarvest/actions/workflows/dashboard-browser.yml)
[![Package checks](https://github.com/srinathnak/OpenHarvest/actions/workflows/package-check.yml/badge.svg)](https://github.com/srinathnak/OpenHarvest/actions/workflows/package-check.yml)
[![Published wheel verification](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml/badge.svg)](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml)

**Status:** Experimental MIT-licensed software, Python 3.10+, no third-party runtime dependencies. First public prerelease `0.1.0rc6` (13 December 2026). AI-assisted development and technical review; human domain validation and independent adoption are still outstanding.

## The problem

Agricultural datasets are fragmented across sources and spreadsheets. Leading zeros in record identifiers can disappear, price text can be reformatted, and units or source flags can be lost. A dataset may look usable while records are silently excluded from normalization.

OpenHarvest provides a reviewable quality gate: exact CSV comparison, explicit validation findings, normalization completeness and SHA-256 input fingerprints. It complements existing data publishers and general-purpose validation tools; it does not replace them or determine whether a market price is economically correct.

## Get started

Install the published prerelease in a virtual environment:

```sh
python -m pip install openharvest-prototype==0.1.0rc6
openharvest --help
```

The distribution is `openharvest-prototype`; the import module is `openharvest`. The official wheel was downloaded, hash-checked, installed outside the checkout and exercised in [CI](https://github.com/srinathnak/OpenHarvest/actions/runs/49146319574).

Try the [self-contained Python demo](docs/integration-pilot.md), which creates synthetic CSVs locally and shows how an altered identifier and unsupported unit block an example publication gate. Alternatively, clone the repository to use its sample files:

```sh
git clone https://github.com/srinathnak/OpenHarvest.git
cd OpenHarvest
python examples/verify_export.py
```

### Python API

```python
from datetime import date
from openharvest import audit, compare

report = audit("examples/prices.csv", as_of=date(2026, 12, 13))
diff = compare("examples/before.csv", "examples/after.csv", key="row_id")
print(report["counts"], report["normalization_complete"])
print(diff["changed_cells"])
```

These files are invented fixtures from the checkout, not installed wheel data. See the [API guide](docs/python-api.md) and [audit contract](docs/audit-contract.md).

### CLI

```sh
openharvest audit examples/prices.csv --as-of 2026-12-13
openharvest compare examples/before.csv examples/after.csv --key row_id
openharvest compare-disk examples/before.csv examples/after.csv --key row_id
```

The sample commands intentionally return exit 1 because the inputs contain findings or changes. Exit 0 indicates no audit errors or comparison differences; exit 2 indicates an unsuccessful operation (for example malformed CSV or exceeded limits). Warnings can remain after a successful audit. Review reports before sharing; they may include original values.

## Explore the website

| Tool | Purpose |
|---|---|
| [Data Lab](https://srinathnak.github.io/OpenHarvest/data-lab.html#workspace) | Local browser CSV audit and exact comparison |
| [Crop Explorer](https://srinathnak.github.io/OpenHarvest/crop-explorer.html#explorer) | Historical cereal price series with separate currencies and source flags |
| [Harvest Atlas](https://srinathnak.github.io/OpenHarvest/harvest-atlas.html#atlas) | Source-area coverage, years and availability |
| [Market Watch](https://srinathnak.github.io/OpenHarvest/market-watch.html#market-watch) | Indian MSP schedules, local mandi CSV import, UK Defra price indices |

No account is required. Browser tools process files locally; no upload service or analytics is installed. Optional fonts are external resources. The overview and India MSP tables support nine languages, while advanced tools and reports remain English. See [localization](docs/localization.md) and [privacy and limits](docs/data-lab.md).

## Evidence and research

| Verified coverage | Scope |
|---|---|
| 1,319,583 records | Pinned FAOSTAT producer-price and related observations across 182 source area codes |
| 8,937 observations | Selected annual cereal prices across 165 source areas |
| 56 historical zero-price keys | Review candidates, all with positive LCU and USD counterparts |
| 198 UK index observations | Six Defra monthly series, January 2024–September 2026 |

Area codes are not sovereign-country counts. These are dataset coverage figures, not adoption metrics. The 56 observations are **not confirmed source errors**. The data are dated snapshots, not live market prices. See the [research and source index](docs/research-index.md), [review issue #1](https://github.com/srinathnak/OpenHarvest/issues/1) and [release record](reports/first-pypi-release-2026-12-13.md).

## Canonical input (experimental)

UTF-8 CSV with unique nonblank headers; comma, semicolon or tab delimiters. The audit requires:

`country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source`

- Country/currency: uppercase three-letter format; optional reviewed code membership in Python, not bundled official lists.
- Date: YYYY-MM-DD; explicit as-of date and configurable freshness threshold.
- Price: positive decimal text with dot; units: g, kg, t, lb or positive explicit quantities (e.g. 50 kg).
- Price type: retail, wholesale, farmgate. Flags: observed, imputed, forecast, aggregate, mixed_actual_aggregate, estimated.
- Source: nonblank identifier; market and commodity identifiers are preserved exactly.

Audit rejects unsupported mass units and all repeated canonical observation keys, without removing source records. Python normalizes eligible values to original currency per kg (28 significant decimal digits); no currency conversion or automatic repair. Exact comparison requires a unique nonblank stable key in both files. The [audit contract](docs/audit-contract.md) defines identity, exclusions and limitations. [Resource limits](docs/resource-limits.md) apply; [disk comparison](docs/disk-comparison.md) uses disposable local SQLite indexes, not a disk-backed agricultural audit.

## Contribute

Try one actual or synthetic export workflow and tell us what worked and what did not. We welcome data-domain reviews, documentation, localization corrections, reproducible bugs and small integrations. No endorsement, stars or positive feedback are required.

[Integration feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=integration-feedback.md) · [Issue templates](https://github.com/srinathnak/OpenHarvest/issues/new/choose) · [Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md) · [Security](SECURITY.md) · [Community participation](docs/community.md)

## Limitations and licensing

Not a live market feed, crop recommendation engine, official data standard or production-ready validator. Historical data may be incomplete; supported measures are deliberately narrow. HAPI/WFP adapters have synthetic tests but no successful real-source validation; AGMARKNET access is intentionally inactive. No automatic source updates or currency conversions. [Roadmap and scope](docs/guide.md).

Software and project documentation: [MIT](LICENSE). Source datasets and third-party resources retain their respective licenses and attribution requirements. No endorsement or partnership is implied. See [source notes](docs/research-index.md) and [changelog](CHANGELOG.md).
