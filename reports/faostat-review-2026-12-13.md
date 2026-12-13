# Follow-up research: historical zero-price observations in FAOSTAT

**Date:** 13 December 2026 (UTC)  
**Software:** OpenHarvest v0.0.6 ([pinned commit](https://github.com/srinathnak/OpenHarvest/tree/5a8f135599069e5c0773d6e6761cc12ea2e0017f))  
**Status:** Reproduced automated exploratory finding; no independent expert validation.

## Findings

The [initial audit](faostat-2026-12-13.md) flagged 56 nonpositive producer-price records. The follow-up downloaded the official archive again and matched its SHA-256 and baseline counts. All 50 unit tests passed in the successful pilot.

| Result | Count |
| --- | ---: |
| All observations | 1,319,583 |
| Producer-price element records | 886,117 |
| Zero prices | 56 |
| Negative prices | 0 |
| Distinct candidate area codes | 2 |
| Distinct candidate item codes | 47 |
| Complete area/item/year/month candidate groups | 56 |
| Candidate groups with more than one flagged price element | 0 |

### By year

| Year | Zero-price records |
| --- | ---: |
| 1991 | 45 |
| 1992 | 1 |
| 1993 | 0 |
| 1994 | 9 |
| 1995 | 1 |

### By source element

| Element | All price records | Zero prices |
| --- | ---: | ---: |
| 5530 (LCU) | 547,350 | 0 |
| 5531 (SLC) | 171,178 | 56 |
| 5532 (USD) | 167,589 | 0 |

All candidates are in the standard local currency series (SLC), amounting to approximately 0.0327% of that series. Of the 56 candidates, 28 carry source flag A and 28 carry X. These source flags remain unmodified. The grouping result does not establish whether positive counterpart records exist in the other two elements.

## Interpretation and next test

The published [producer-price methodology](https://sws-methodology.github.io/faoswsProducerPricesDocumentation/) describes the conversion of local-currency prices into standard local currency and US dollars, and lists the three price element codes. This provides a rationale for a specific follow-up test: match the candidate keys against original LCU and USD records and categorize each counterpart as positive, zero, negative, invalid, missing or multiple. Historical currency changes or numerical rounding are hypotheses, not established explanations. The audit did not examine source notes, exchange rates, conversion factors or historical national publications, and the two area codes have not been identified in this aggregate report. Do not describe these as 56 confirmed data defects or infer a current market price.

## Reproduction

- [Successful workflow](https://github.com/srinathnak/OpenHarvest/actions/runs/49122937199)
- [Original artifact](https://github.com/srinathnak/OpenHarvest/actions/runs/49122937199/artifacts/16679298223) (may expire)
- [Machine-readable summary captured from workflow logs](faostat-review-2026-12-13.json)
- Archive SHA-256: `327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d`
- Retrieval time: 2026-12-13T14:41:11.689507+00:00
- Source: [FAOSTAT Agricultural Producer Prices](https://www.fao.org/faostat/en/#data/PP), revision 9 October 2026.

Use a locally retained archive matching the recorded fingerprint. To reproduce the exact original follow-up, check out the pinned commit, install and run the command in the [review guide](../docs/faostat-review.md). If the provider updates the archive, a different fingerprint is not a reproduction. The original source file is not redistributed.

## Attribution and limitations

Source: FAO (2026), FAOSTAT: Agricultural Producer Prices (PP), accessed 13 December 2026. Data identified as CC BY 4.0, subject to [FAO database terms](https://www.fao.org/contact-us/terms/db-terms-of-use/) and third-party exceptions. OpenHarvest's AI-assisted descriptive analysis is not endorsed by FAO or peer-reviewed. No claim of data corruption, price accuracy or overall source reliability is made. See [research issue #1](https://github.com/srinathnak/OpenHarvest/issues/1) for independent review.

## Subsequent investigation

The [matched currency-series audit](faostat-counterparts-2026-12-13.md) has since verified positive LCU and USD counterparts for all 56 SLC zero-price keys. Independent interpretation remains outstanding.
