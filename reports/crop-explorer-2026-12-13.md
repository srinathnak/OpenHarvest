# Crop Explorer: pinned FAOSTAT subset

Extraction verified by [GitHub Actions](https://github.com/srinathnak/OpenHarvest/actions/runs/49126335634) from the same archive audited on 13 December 2026. The full archive was not redistributed.

- Original rows examined: 1,319,583
- Selected annual USD price observations: 193
- Area codes: 8; commodity codes: 3; available area/item series: 21
- Years: 2015–2024
- All selected source flags: A (preserved verbatim); original notes blank.
- Archive SHA-256: `327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d`

| Area | Observations |
|---|---:|
| Australia | 28 |
| Brazil | 25 |
| Canada | 20 |
| France | 26 |
| Japan | 20 |
| Kenya | 24 |
| South Africa | 20 |
| United States of America | 30 |

| Commodity | Observations |
|---|---:|
| Wheat | 75 |
| Rice | 52 |
| Maize (corn) | 66 |

The selection rule requested ten named areas; eight returned eligible records. India and Argentina do not appear in this subset. This does not establish that the source has no data for those countries; other price elements, years, labels or commodities may be available. Missing combinations and years are not replaced with estimates. The explorer displays the original numeric strings, source labels, units and flags. The values are annual nominal USD per tonne producer prices, not current retail or wholesale prices. No inflation adjustment, currency conversion or economic advice is provided.

FAO. 2026. FAOSTAT: Agricultural Producer Prices (PP). Accessed on 13 December 2026. https://www.fao.org/faostat/en/#data/PP. Licence: CC-BY-4.0, subject to [FAO database terms](https://www.fao.org/contact-us/terms/db-terms-of-use/) and third-party exceptions. See [dataset metadata](https://data.fao.org/catalog/dataset/47c17894-8ca1-4bd0-ba4d-6078e919e9b1). OpenHarvest is independent; no FAO endorsement. The source dataset retains its licensing terms; project software is MIT licensed.

See [reproduction guide](../docs/crop-explorer.md) and [published subset](crop-explorer-subset-2026-12-13.json).
