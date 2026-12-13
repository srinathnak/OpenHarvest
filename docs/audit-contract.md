# Canonical agricultural price audit contract (v2, experimental)

The generic audit is scoped to explicit mass-based agricultural price observations, not every valid agricultural measure. It is not a source-wide accuracy or completeness guarantee. Volume, count, package, area, index and ambiguous commodity-specific units require separate source-aware schemas. The API and browser never guess those conversions.

## Identity

`identity_schema: canonical-observation-v1` uses the exact decoded strings in this order: country, market_id, commodity_id, date, currency, unit, price_type, price_flag, source. Price is deliberately excluded. No trimming, case folding, key repair or heuristic mapping of additional source dimensions is applied. A source with more distinguishing dimensions requires a source-specific mapping; do not collapse distinct source observations to this key without a justified mapping.

All members of a repeated canonical key (including identical-price repeats) receive the error `duplicate_observation_key`. Each finding includes the related record number and exact price strings. Python excludes every member of the repeated group from normalized output. Neither API removes records from the source nor chooses which row is correct.

## Mass-unit scope

Positive explicit quantities in g, kg, t and lb are supported. Zero and negative explicit mass quantities receive `invalid_unit_quantity`; unknown or unsupported units receive `unconvertible_unit`. Both are errors under this canonical mass audit, not assertions that the underlying source observation is economically false. No conversion factor is guessed. Valid non-mass observations require a different contract. Age-threshold findings remain warnings.

## Python report

`report_schema: openharvest.audit.v2`. `records = normalized_count + excluded_count`. `normalization_complete` is true only when every input record has a normalized row. `ok` is true only when no errors are present and normalization is complete. Normalized rows may still contain warnings. Do not treat partial normalized output as a complete dataset. Inspect findings and review the source before using any result. All original source fields in normalized rows are preserved; output may contain sensitive data.

The browser report `openharvest.browser-audit.v2` implements the same stricter findings and canonical identity, but does not emit normalized prices. Its success is rule-specific only.

## Migration from v1

Previously unsupported units and duplicate keys could produce warnings with `ok: true`. Consumers must handle these as errors in v2 and check normalization completeness. CLI exit code 1 now includes these error findings. The core API remains experimental. The Python engine exposes the versioned mass-only contract and optional caller-pinned country/currency code membership. See [code registries](code-registries.md). Bundled official lists, source-specific measurement crosswalks, historical validity checks and out-of-core processing remain planned. The Python API now includes bounded in-memory processing and byte-level input fingerprints; see [resource limits and provenance](resource-limits.md). Browser audit v2 retains its existing separate limits and does not yet emit fingerprints.
