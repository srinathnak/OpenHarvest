# Disk-backed exact CSV comparison (experimental)

`openharvest compare-disk` and the Python `compare_disk` function compare large keyed CSV exports without keeping both full tables in Python dictionaries. This is a separate, opt-in comparison engine; the existing `compare` and `audit` commands retain their contracts and defaults.

```sh
openharvest compare-disk original.csv revised.csv --key record_id
```

```python
from openharvest import compare_disk

result = compare_disk("original.csv", "revised.csv", "record_id")
print(result["ok"], result["changed_cells"])
```

Requires a stable unique nonblank key in each file. Reports exact decoded string changes, added and removed keys, and added and removed columns; ignores row and column order. Preserves leading zeros, Unicode, embedded newlines and numeric lexical differences. Uses the same CSV parser as the in-memory engine. Duplicate keys anywhere in either file fail closed. No guessed identity, automatic repair or numeric coercion. Both tables must be successfully indexed before returning a report.

## Storage and limits

The standard-library SQLite database is created in a private temporary directory with a bounded page cache and a configured maximum database page count. A bounded byte snapshot of each input is copied in chunks, hashed and parsed into a disk-backed key index, then removed. Sorted index cursors are merged without loading both full datasets. The engine retains bounded result lists and individual parsed rows in memory. It is **not** a constant-process-memory guarantee.

| Budget | Default |
|---|---:|
| Input bytes per file | 256 MiB |
| Data records per file | 1,000,000 |
| Columns per record | 128 |
| Decoded characters per cell | 65,536 |
| Report entries | 100,000 |
| Serialized report | 32 MiB |
| SQLite database | 1 GiB (rounded down to 4 KiB pages) |

Override via the usual six CSV limit flags and `--max-db-bytes`, or use the keyword-only `limits=CsvLimits(...)` and `max_db_bytes` API arguments. The Python CSV field-size limit still applies. The database limit covers the main database, **not** the input snapshot, process RAM, filesystem overhead or free disk space. Use a local trusted scratch volume with sufficient free space. The optional `--scratch-dir` / `scratch_dir` selects an existing parent directory; OpenHarvest creates and removes its own uniquely named subdirectory. No user files are overwritten or deleted. No data is transmitted. Scratch files contain original data and are not encrypted by OpenHarvest. Temporary files are intended to be cleaned on normal exit and handled failures; active merge cursors are explicitly closed before database cleanup. Abrupt termination or filesystem errors can leave files behind; cleanup is not secure erasure. Avoid shared/untrusted storage and use stable source inputs.

The database uses a disposable no-journal index, not a persistent transactional store. Disk-full, duplicate keys, malformed CSV and exceeded budgets abort without returning a partial report; CLI exit 2. Differences exit 1, no differences exit 0. Exact byte fingerprints identify input snapshots, not the authenticity of their publishers.

## Report compatibility

Returns the same `openharvest.compare.v2` fields as `compare`, with additive `engine: sqlite-disk-v1` and `max_db_bytes` fields. Differences are sorted by exact Unicode key order and original common-column order, as in the in-memory engine. Report entries and serialized bytes are checked before a complete result is returned.

This is a scoped first step toward large-data processing. Generic agricultural audit, HAPI/WFP adapters and browser tools do not use this disk engine. No production-scale benchmark or real-world adoption is asserted. Automated regression fixtures check parity, Unicode, limit failures, scratch cleanup and a 55,001-row synthetic comparison; see CI for execution results.
