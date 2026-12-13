# Python integration guide

OpenHarvest's experimental Python API provides deterministic offline data-quality checks. It requires Python 3.10 or later and has no third-party runtime dependencies. The first [experimental PyPI release](https://pypi.org/project/openharvest-prototype/0.1.0rc6/) was uploaded on 13 December 2026:

```sh
python -m pip install openharvest-prototype==0.1.0rc6
```

The distribution is named `openharvest-prototype`; the module is `openharvest`. This is an API preview, not a stable compatibility guarantee. For local development use `python -m pip install .` from a trusted checkout. Examples below refer to synthetic CSV files in the repository checkout, not data installed by the wheel. See the [public installation verification workflow](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml).

Try the [self-contained export integration demo](integration-pilot.md) first. It uses only invented inputs and demonstrates a review gate without requiring a repository dataset.

## Audit agricultural price observations

```python
from datetime import date
from openharvest import audit

report = audit("examples/prices.csv", as_of=date(2026, 12, 13), stale_days=30)
assert isinstance(report, dict)
for finding in report["findings"]:
    print(finding["record"], finding["severity"], finding["code"], finding["field"])
```

Signature: `audit(path, as_of, stale_days=30, delimiter=',', *, limits=DEFAULT_LIMITS, registry=None)`. Provide a filesystem path and an explicit Python date. The canonical CSV fields are documented in the README. Returns `ok`, `as_of`, `stale_days`, `records`, `counts`, `findings`, `normalized`, `report_schema`, `identity_schema`, `normalized_count`, `excluded_count` and `normalization_complete`. In audit v2, unresolved duplicate keys and unsupported mass units are errors. Every member of a duplicate group is excluded from normalization, and no winner is selected. Check `ok` and `normalization_complete` before downstream use. Read the [audit contract](audit-contract.md) for the exact key, field semantics and migration notes. A warning is not proof of economic inaccuracy. Only explicitly supported mass units are converted, in original currency and price stage; no exchange-rate conversion or interpolation occurs. Normalized rows contain original fields. Choose freshness thresholds appropriate for the reporting schedule. An optional [reviewed code registry](code-registries.md) checks exact membership in hash-pinned local lists; format-only remains the default. The API loads bounded snapshots into memory and returns the exact byte fingerprint and configured limits. Defaults are 8 MiB, 50,000 records, 128 columns and 65,536 decoded characters per cell, with separate entry and report-byte budgets. See [resource limits and provenance](resource-limits.md).

## Exact comparison

```python
from openharvest import compare

report = compare("examples/before.csv", "examples/after.csv", key="row_id")
for change in report["changed_cells"]:
    print(change["key"], change["field"], change["before"], change["after"])
```

Signature: `compare(before, after, key, delimiter=',', *, limits=DEFAULT_LIMITS)`. Compare v2 returns both exact-byte input fingerprints and effective limits. Requires unique, nonblank stable keys. Reports added/removed keys and columns and exact lexical changes, ignoring row and column order. Does not infer a changed identity, restore missing values or repair the originals. All values remain strings.

## Larger CSV comparisons

Use `compare_disk(before, after, key, delimiter=',', *, limits=DISK_LIMITS, max_db_bytes=DEFAULT_DB_BYTES, scratch_dir=None)` for larger keyed exports. It returns the same exact difference fields plus engine metadata. See [disk comparison documentation](disk-comparison.md) for storage, privacy, limits and failure semantics. This engine is opt-in and does not perform agricultural price normalization.

## Errors and adapters

Budget failures raise `openharvest.LimitError` (a subclass of `DataError`), never a partial report. Malformed inputs may raise `openharvest.DataError`, `ValueError`, `csv.Error`, `OSError` or decoding/arithmetic errors. Treat these as an unsuccessful validation, not as clean results. The CLI converts those failures to exit status 2; findings or changes use 1; no errors or changes use 0. Review any report before sharing because it can contain original values.

Use existing [FAOSTAT](faostat.md), [HDX HAPI](hapi.md) and [WFP](wfp.md) adapter guides for source-specific semantics. FAOSTAT has a verified real-data pilot; HAPI has synthetic tests and WFP live validation remains blocked. No AGMARKNET API is enabled.

See the [package release guide](package-release.md) and [contribution guide](../CONTRIBUTING.md). Feedback on integration needs, schemas and reproducible findings is welcome.
