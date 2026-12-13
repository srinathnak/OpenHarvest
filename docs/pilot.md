# WFP/HDX real-data pilot (historical proposal)

**Status:** WFP live validation remains incomplete after the source download encountered an access failure. Do not bypass restrictions. The separate FAOSTAT pilot succeeded; see the [research index](research-index.md). Synthetic test records are not market quotations.

## Goal

Validate whether the audit helps agricultural data maintainers catch meaningful errors without creating misleading price comparisons. Build on public data providers and existing schemas instead of duplicating market monitoring services.

## Pilot design

1. Identify a small WFP food-price dataset on HDX and review its dataset-specific license, attribution, version and access conditions before downloading or redistributing it.
2. Document a reproducible retrieval process and checksum, and map the source's schema into OpenHarvest's experimental contract. Preserve the original values and source row references. Do not guess market stage, currency, unit or observation flag. Report unsupported values separately.
3. Run checks on a limited sample, with the as-of date aligned to the dataset's reporting period. Record parse failures, unsupported units, duplicates and validation findings.
4. Manually review a sample of flagged and unflagged rows. Distinguish actual source errors from mapping limitations and legitimate historical observations.
5. Invite data maintainers and agricultural researchers to review the method and findings. Record concrete feedback and changes, not vanity metrics.
6. Expand to independent data sources in other regions only after the mapping and validation approach is reproducible.

## Acceptance criteria

- Repeatable results on a pinned source version.
- No silent coercion or loss of original values.
- No conversion across currencies or ambiguous units; no claims of comparability across grades, market stages or dates.
- Clear separation of input errors, audit warnings, mapping limitations and unsupported data.
- At least one independent maintainer or researcher review before claiming usefulness beyond the prototype.

## Future compatibility

Evaluate HDX HAPI and Frictionless Table Schema compatibility. Investigate FAO AGROVOC mappings for multilingual commodity identifiers. No partnership or endorsement is implied.
