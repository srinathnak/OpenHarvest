# Follow-up on nonpositive producer prices

The [13 December 2026 audit](../reports/faostat-2026-12-13.md) recorded 56 nonpositive producer-price candidates among 886,117 price-element observations. This follow-up is a descriptive analysis, not proof of a data error.

## Reproduce the exact snapshot

Use the SHA-256 recorded in the [baseline JSON](../reports/faostat-2026-12-13.json). Download or retrieve a locally preserved copy of the normalized producer-price archive. Install the repository and run:

```sh
openharvest-faostat-review 'Prices_E_All_Data_(Normalized).zip' --sha256 327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d
```

The command refuses an archive with a different hash. It reports zero/negative counts, candidate breakdowns by original flag and price element, years and geographic/item code counts. The denominator includes all three price elements, including invalid values if present. An area/item/year/month group containing candidates from several price elements suggests a relationship but does not establish a duplicate or a common underlying event. It is not an independent-event count. No row is corrected, deleted or converted.

For authorized local record-level review, append `--include-records` and redirect output to a private local file. This includes source record ordinals (header is record 1) and original CSV fields. Do not commit or upload that file or redistribute raw data without reviewing the FAO terms and applicable third-party rights. The public workflow deliberately emits aggregates only.

## Questions for an agricultural economist or data maintainer

- Is each zero or negative observation permitted by the relevant source methodology?
- What do the original status flags and source notes mean for the specific observation?
- Are currency-element records derived from one source price? Can an apparent cluster be explained by conversions or rounding?
- Can reviewers distinguish an actual source defect from a valid observation or a limitation of our rule?
- Should this rule remain advisory, become more specific, or be removed?

FAOSTAT methodology and attribution: see [the pilot guide](faostat.md). Track the investigation in [issue #1](https://github.com/srinathnak/OpenHarvest/issues/1). No FAO endorsement or independent verification is implied.

## Status

The follow-up workflow downloads the same official archive once and stops if the hash or baseline counts do not match. The first run succeeded: [published findings](../reports/faostat-review-2026-12-13.md), [JSON](../reports/faostat-review-2026-12-13.json). All 56 candidates were zero-price SLC records from 1991–1995. If the archive has changed and a matching local copy is unavailable, reproduce against a separately documented snapshot rather than claiming a reproduction of this one.

Version 0.0.7 adds a second bounded CSV pass matching complete SLC candidate area/item/year/month keys against LCU and USD records. Counts classify each unique key as positive, zero, negative, invalid, missing or multiple for each element; multiple rows are not resolved. The extension's pinned-snapshot pilot passed all 56 tests and found one positive LCU and one positive USD counterpart for every one of the 56 SLC candidate keys. See the [counterpart report](../reports/faostat-counterparts-2026-12-13.md) and [JSON](../reports/faostat-counterparts-2026-12-13.json). No cause or confirmed defect is inferred.
