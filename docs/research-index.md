# Research, data sources and provenance

All coverage figures refer to dated datasets and source codes, not unique users, sovereign countries, confirmed data errors or product adoption. The [website](https://srinathnak.github.io/OpenHarvest/) presents historical aggregates.

## Completed research and extraction

| Report | Evidence |
|---|---|
| [FAOSTAT initial audit](../reports/faostat-2026-12-13.md) / [JSON](../reports/faostat-2026-12-13.json) | Pinned 1,319,583-record official bulk archive; 56 nonpositive review candidates |
| [Follow-up review](../reports/faostat-review-2026-12-13.md) / [JSON](../reports/faostat-review-2026-12-13.json) | Same snapshot, 56 zeros, no negatives; historical SLC series |
| [Currency counterparts](../reports/faostat-counterparts-2026-12-13.md) / [JSON](../reports/faostat-counterparts-2026-12-13.json) | Positive LCU and USD counterparts for each of 56 keys; no causal conclusion |
| [Global coverage](../reports/global-coverage-2026-12-13.md) | All 182 source area codes; 8,937 selected cereal observations across 165 areas, including historical fallback |
| [Initial cereal subset](../reports/crop-explorer-2026-12-13.md) | Historical eight-area pilot, superseded by global coverage |
| [Market Watch](../reports/market-watch-2026-12-13.md) | Official Indian MSP policy schedules and verified UK Defra index extraction |

The FAOSTAT [method](faostat.md) and [review guide](faostat-review.md) preserve source attributes, checksums, reporting periods, flag meanings and licensing notes. Independent human interpretation is requested in [issue #1](https://github.com/srinathnak/OpenHarvest/issues/1). The review candidates do not establish a currency conversion defect.

## Source boundaries and attribution

- FAOSTAT: [producer prices](https://www.fao.org/faostat/en/#data/PP). Read the report and source terms; raw archive is not redistributed.
- [FAO FPMA](https://www.fao.org/giews/food-prices/price-tool/en/) and [AGROVOC](https://www.fao.org/agrovoc/) are references, not integrated services or partners.
- [HAPI](hapi.md) and [WFP](wfp.md) are experimental offline adapters; only synthetic tests have passed. The WFP live pilot encountered an access failure; no workaround or fabricated source result.
- [Market Watch source notes](market-watch.md) document PIB policy announcements, AGMARKNET local CSV schema and the UK Defra OGL v3.0 index series. AGMARKNET access is inactive. Distinguish announced support prices, observed transactions, producer prices and indices.
- [Atlas source notes](harvest-atlas.md) cover the Natural Earth map geometry, source area mapping and missing geography.
- [Frictionless Data](https://framework.frictionlessdata.io/docs/guides/validating-data.html) and [reference registries](code-registries.md) inform potential interoperability. We do not claim conformance, endorsement or affiliation.

## Technical reviews and publication

[First review response](../reports/technical-review-response-2026-12-13.md), [resource-protection follow-up](../reports/technical-review-followup-2026-12-13.md), [adapter follow-up](../reports/technical-review-adapters-2026-12-13.md), [second review and Windows fix](../reports/technical-review-2-2026-12-13.md), [first PyPI release and public installation check](../reports/first-pypi-release-2026-12-13.md). The linked technical reports document their assessment methods and limitations. Automated technical assessments, passing tests and publication do not demonstrate human research validation or independent adoption.
