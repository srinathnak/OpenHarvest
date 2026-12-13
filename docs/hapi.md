# HDX HAPI food prices integration (experimental)

## Status

The adapter implements the published HDX HAPI Food Prices contract, not the separate country-specific WFP CSV format. It has not yet been validated against a downloaded real dataset. Fixtures used by the tests are synthetic. We have not established endorsement by WFP or HDX.

- [Food Prices data usage guide](https://hdx-hapi.readthedocs.io/en/latest/data_usage_guides/food_security_nutrition_and_poverty/#food-prices-market-monitor)
- [Price flag and type definitions](https://hdx-hapi.readthedocs.io/en/latest/data_usage_guides/enums/#price-flag)
- [API access and CSV download instructions](https://hdx-hapi.readthedocs.io/en/latest/getting-started/)
- [API query interface](https://hapi.humdata.org/docs)

## Pilot procedure

1. Use the query interface to obtain a food-prices CSV for one country and a documented time period. Generate your own app identifier according to HAPI's instructions. Do not commit the identifier.
2. Review the corresponding resource metadata for license and attribution. Record retrieval date, source URL (without the identifier), resource IDs and any access restrictions. Do not redistribute data without checking permissions. Keep the unmodified download locally.
3. Install OpenHarvest and run:

```sh
openharvest-hapi food_prices.csv --as-of 2026-12-13 --stale-days 60 > pilot-report.json
```

Choose an as-of date appropriate to your dataset and question. The command stores SHA-256, original decoded CSV fields, source-record ordinals, mapping rejections, and audit findings. The original file remains unchanged. Exit 0 means no detected errors or adapter rejections (warnings may remain); 1 means detected errors or adapter rejections; 2 means invalid input.

## Explicit mapping choices

- HAPI location, market, commodity and resource identifiers stay as strings; leading zeros are retained.
- Reference period end becomes the canonical audit date; it is not an exact observation date.
- Retail, Wholesale, and Farm Gate map to separate price stages.
- actual, aggregate and actual,aggregate map separately to observed, aggregate and mixed_actual_aggregate. Unknown values are rejected, not guessed.
- Uppercase mass units are lowercased and validated by the core. Ambiguous package and volume units are not converted. Currency is unchanged.
- All original fields are retained, even for rejected records. Missing identifiers, invalid date ranges and unsupported classification mappings are reported.
- Non-food rows are not filtered automatically. This prototype does not align commodity taxonomies, compare exchange rates or decide which records are agricultural commodities.

## Limits

Staleness means older than a chosen threshold, not inaccurate. Warnings are not verified source defects. Mapping rejections may reflect an adapter limitation or schema change. No live download, pagination, HXL support or production-scale performance verification. The report can be large and contain sensitive values; review before sharing. The first real pilot must document exact file provenance, distinguish mapping failures from genuine issues, and obtain independent feedback.

## Canonical audit v2 compatibility

Unsupported or ambiguous units are errors under the mass-normalization contract, not assertions that the source unit is invalid. Every repeated canonical key member is excluded from normalization; duplicate findings include original related source-record ordinals. A non-mass observation can be legitimate but requires a different schema. The adapter preserves the raw source fields. The outer `input_sha256` identifies original input bytes; nested `audit.input.sha256` identifies the generated canonical CSV. The configurable [resource limits](resource-limits.md) now apply to the source input, generated canonical CSV, nested report and complete outer report. Both adapters remain in-memory. WFP summary-only mode conservatively counts internal report entries too. Optional [reviewed code registries](code-registries.md) can be supplied to Python or via both CLI flags. No source-specific unit crosswalk or historical validity check is implied.
