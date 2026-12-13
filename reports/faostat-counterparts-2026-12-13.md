# Matched currency-series investigation

**Audit date:** 13 December 2026 (UTC)  
**Code:** OpenHarvest v0.0.7, [pinned commit](https://github.com/srinathnak/OpenHarvest/tree/dd80e65793d879a47fcb2e8b45f474f4f2cba418)  
**Status:** Reproduced automated result; independent economic interpretation remains outstanding.

## Main result

The [previous follow-up](faostat-review-2026-12-13.md) found 56 zero-valued historical standard local currency (SLC, element 5531) records. For each unique complete area/item/year/month candidate key, the new two-pass audit searched the same archive for local currency (LCU, element 5530) and US dollar (USD, element 5532) counterparts. The archive fingerprint and baseline counts matched.

| Counterpart status | LCU | SLC candidate | USD |
| --- | ---: | ---: | ---: |
| Positive | 56 | 0 | 56 |
| Zero | 0 | 56 | 0 |
| Negative, missing, invalid or multiple matches | 0 | 0 | 0 |

All 56 candidate keys have one positive LCU and one positive USD counterpart. There were no missing or ambiguous multiple counterparts in these two series. The finding concerns matching source keys, not proof of identical underlying events or of a conversion defect. All candidates remain concentrated in 1991–1995, across two area codes and 47 item codes; no new market prices are inferred.

## Why this matters

A program that treats the SLC zero as a free commodity price, or divides by it, may mislead users or fail. The corresponding positive series make a conversion or reporting explanation worth investigating. Historical currency changes, rounding and source conventions are hypotheses, not findings. A data user should review the source notes and methodology rather than substitute a price automatically. The audit does not measure overall FAOSTAT accuracy.

## Reproduce

- [Successful GitHub Actions run](https://github.com/srinathnak/OpenHarvest/actions/runs/49123086288) (56 tests passed before the audit)
- [Machine-readable result](faostat-counterparts-2026-12-13.json), captured from the workflow logs
- [Pinned-snapshot guide](../docs/faostat-review.md)
- Archive SHA-256: `327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d`
- Retrieval UTC: 2026-12-13T14:42:43.754424+00:00
- Catalogue revision: 9 October 2026.

Use the pinned commit and an archive with the exact fingerprint; a changed archive is not a reproduction. The original source archive is not redistributed.

## Next research task

An independent reviewer should inspect the exact local source records, their original status flags and national currency/conversion documentation, and establish whether these zeros are intentional or require correction. Review the [FAOSTAT methodology](https://sws-methodology.github.io/faoswsProducerPricesDocumentation/) and contribute evidence to [issue #1](https://github.com/srinathnak/OpenHarvest/issues/1). Do not claim endorsement, verified data errors or peer review.

Source: FAO (2026), [FAOSTAT Agricultural Producer Prices](https://www.fao.org/faostat/en/#data/PP), accessed 13 December 2026. Data identified as CC BY 4.0 subject to [FAO database terms](https://www.fao.org/contact-us/terms/db-terms-of-use/) and third-party exceptions. AI-assisted independent analysis.
