# Python CSV resource limits and provenance

The generic Python `audit` and `compare` functions accept keyword-only `limits=CsvLimits(...)`. The command-line equivalents accept the same budgets as flags. These are explicit fail-closed limits for a bounded **in-memory** engine, not a claim of constant-memory streaming, operating-system isolation, or unlimited dataset size.

| Limit | Default | Scope |
|---|---:|---|
| max_bytes | 8 MiB (8,388,608 bytes) | Each input file, including BOM and line endings |
| max_rows | 50,000 | Each input's data records, excluding header |
| max_columns | 128 | Header and each row |
| max_cell_chars | 65,536 | Each decoded cell, including header |
| max_report_entries | 100,000 | Combined findings and normalized rows for audit; changed cells plus added/removed keys and columns for compare |
| max_report_bytes | 32 MiB (33,554,432 bytes) | UTF-8 JSON representation using the CLI's two-space indentation, excluding final newline |

All values must be positive integers. File and report limits are not a process memory budget; parsed dictionaries, indexes and JSON encoding require additional memory. Increasing limits may substantially increase memory usage. The CSV module's own field size limit also applies. Do not globally change it inside a library call. Inputs must be regular local files. A bounded raw snapshot (at most max_bytes + 1 bytes) is read once, then hashed and parsed from that snapshot; row limits are enforced during iteration. The generic engine still retains rows, indexes and result lists. It is intended for bounded, trusted local files. It does not lock files against concurrent writers; use stable inputs. No partial output or sampling is returned when a limit is exceeded.

```python
from datetime import date
from openharvest import audit, CsvLimits, LimitError

try:
    result = audit("examples/prices.csv", date(2026, 12, 13),
                   limits=CsvLimits(max_rows=1000))
except LimitError as exc:
    print("No report:", exc)
else:
    print(result["input"]["sha256"], result["normalization_complete"])
```

```sh
openharvest audit examples/prices.csv --as-of 2026-12-13 --max-rows 1000
openharvest compare examples/before.csv examples/after.csv --key row_id --max-bytes 1048576
```

All six flags are shown in each subcommand's `--help`. Budget failures raise `LimitError` (a subclass of `DataError`) and exit 2 in the CLI with no report on stdout. Malformed CSV/decoding errors also fail the operation. The report byte budget is measured incrementally before returning the dictionary or printing JSON; it is not a cap on the size of an individual parsed field beyond its separate cell limit.

## Fingerprints

Audit v2 now includes additive fields `input` and `limits`. Compare v2 includes `inputs.before`, `inputs.after`, and `limits`. Each input descriptor contains `sha256`, `bytes`, `encoding` (utf-8-sig) and `delimiter`. SHA-256 identifies the exact raw byte sequence parsed, including any BOM and newline differences. Identical decoded records can have different fingerprints. It does not establish source authenticity, source licensing, economic accuracy or publisher identity. No local file path, account information or filesystem timestamp is included in the descriptors. Original values may still be included in findings and normalized records, so review reports before sharing. The browser engine and FAOSTAT adapter have separate contracts. HAPI and WFP now accept the same keyword-only limits and CLI flags. Input limits cover each original source CSV (including any WFP HXL metadata row) and each generated canonical CSV, which is written with a byte budget. Outer report entries count retained source records, mapping rejections, findings and normalized records together; WFP summary-only mode conservatively applies the same count budget. The outer serialized JSON must also fit the byte limit. The outer fingerprint identifies original source bytes, while the nested fingerprint identifies generated canonical bytes. Both remain bounded in-memory adapters, not streaming.

## Remaining work

[Disk-backed comparison](disk-comparison.md) is now available separately, with higher default input limits, bounded SQLite indexes and global unique-key checks. Disk-backed agricultural auditing, separate source version/retrieval metadata, official registry distributions, historical validity checks, and real workload benchmarks remain future work. Splitting a dataset may hide duplicates across partitions, so do not treat independent chunk checks as a global duplicate audit.
