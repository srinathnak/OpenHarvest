# Original WFP country CSV adapter

This is separate from HDX HAPI. The WFP country data format uses date, market_id, commodity_id, unit, priceflag, pricetype, currency and price. Some files include an HXL hashtag row below the header. The adapter recognizes that row conservatively. Country and source ID must be supplied explicitly; a conflicting country column causes a rejection. Unknown flags, stages and ambiguous units are not guessed. Estimated prices remain distinct from observed, aggregated and forecast prices. No USD price conversion is used. All categories, including non-food, are included.

## Run locally

```sh
openharvest-wfp wfp_food_prices_ken.csv --country KEN --source RESOURCE_ID --as-of 2026-12-13 --stale-days 3650000 --summary-only
```

The example is a historical data-quality audit, so the deliberately large freshness threshold avoids treating historical observations as stale alerts. For current-market applications choose an appropriate threshold instead. A summary excludes individual source records; omit the option for a full local report. Exit 0 indicates no detected errors/rejections, 1 indicates errors/rejections, and 2 indicates invalid input.

## Reproducible pilot

The manually runnable WFP country pilot workflow also runs on the push that introduces the workflow. It requests the official HDX metadata, checks that the intended public resource and a recognized attribution license are present, downloads a bounded file, records the hash and retrieval time, and saves aggregate audit counts. The raw file is not committed or uploaded as an artifact. A download failure or unrecognized license stops the pilot. Passing CI does not establish that audit findings are genuine data errors. The workflow uses a fixed Kenya resource to limit requests; additional countries should be chosen after checking provider availability and metadata. Results must be independently reviewed before any substantive source-quality claims.

Source: WFP Food Prices through HDX, https://data.humdata.org/dataset/e0d3fba6-f9a2-45d7-b949-140c455197ff . No endorsement or partnership implied.

Status: adapter and pilot are experimental. Synthetic tests are not real-data validation. See the Actions run for actual execution status.

## Canonical audit v2 compatibility

Unsupported or ambiguous units are errors under the mass-normalization contract, not assertions that the source unit is invalid. Every repeated canonical key member is excluded from normalization; duplicate findings include original related source-record ordinals. A non-mass observation can be legitimate but requires a different schema. The adapter preserves the raw source fields. The outer `input_sha256` identifies original input bytes; nested `audit.input.sha256` identifies the generated canonical CSV. The configurable [resource limits](resource-limits.md) now apply to the source input, generated canonical CSV, nested report and complete outer report. Both adapters remain in-memory. WFP summary-only mode conservatively counts internal report entries too. Optional [reviewed code registries](code-registries.md) can be supplied to Python or via both CLI flags. No source-specific unit crosswalk or historical validity check is implied.
