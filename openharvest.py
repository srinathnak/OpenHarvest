"""Experimental offline checks for tabular data and agricultural price observations."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sqlite3
import stat
import tempfile
from contextlib import closing
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
from urllib.parse import urlsplit


class DataError(ValueError):
    """Malformed input that cannot be processed safely."""


class LimitError(DataError):
    """The requested operation exceeds its configured resource budget."""


@dataclass(frozen=True)
class CsvLimits:
    """Per-input and per-report budgets for the in-memory canonical CSV engine."""

    max_bytes: int = 8 * 1024 * 1024
    max_rows: int = 50_000
    max_columns: int = 128
    max_cell_chars: int = 65_536
    max_report_entries: int = 100_000
    max_report_bytes: int = 32 * 1024 * 1024

    def __post_init__(self):
        for name, value in asdict(self).items():
            if type(value) is not int or value < 1:
                raise DataError(f'{name} must be a positive integer')


DEFAULT_LIMITS = CsvLimits()
DISK_LIMITS = CsvLimits(max_bytes=256 * 1024 * 1024, max_rows=1_000_000)
DEFAULT_DB_BYTES = 1024 * 1024 * 1024


def _read_bounded_bytes(path, max_bytes):
    """Read one bounded snapshot of a stable local regular file."""
    path = Path(path)
    if not stat.S_ISREG(path.stat().st_mode):
        raise DataError('Input must be a regular file')
    with path.open('rb') as handle:
        # Read at most one byte beyond the limit; do not rely on file-size metadata.
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise DataError('Input must be a regular file')
        raw = handle.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise LimitError(f'Input exceeds max_bytes ({max_bytes})')
    return raw


def _read_csv_snapshot(path, delimiter, limits):
    """Hash and parse the same bounded byte snapshot, without reopening the input."""
    if delimiter not in (',', ';', '\t'):
        raise DataError('Delimiter must be comma, semicolon or tab')
    raw = _read_bounded_bytes(path, limits.max_bytes)
    provenance = {'sha256': hashlib.sha256(raw).hexdigest(),
                  'bytes': len(raw), 'encoding': 'utf-8-sig', 'delimiter': delimiter}
    with io.TextIOWrapper(io.BytesIO(raw), encoding='utf-8-sig', newline='') as handle:
        header, rows = _csv_rows(handle, delimiter, limits)
        return header, list(rows), provenance


def _csv_rows(handle, delimiter, limits):
    """Shared exact lexical parser; caller controls input storage and lifetime."""
    reader = csv.reader(handle, delimiter=delimiter, strict=True)

    def check_fields(values, number):
        if len(values) > limits.max_columns:
            raise LimitError(f'CSV record {number}: exceeds max_columns ({limits.max_columns})')
        if any(len(value) > limits.max_cell_chars for value in values):
            raise LimitError(f'CSV record {number}: exceeds max_cell_chars ({limits.max_cell_chars})')

    header = next(reader, None)
    if not header:
        raise DataError('CSV requires unique, nonempty column names')
    check_fields(header, 1)
    if any(not h.strip() for h in header) or len(set(header)) != len(header):
        raise DataError('CSV requires unique, nonempty column names')

    def records():
        for number, values in enumerate(reader, 2):
            if number - 2 >= limits.max_rows:
                raise LimitError(f'Input exceeds max_rows ({limits.max_rows})')
            check_fields(values, number)
            if len(values) != len(header):
                raise DataError(f'CSV record {number}: unexpected number of columns')
            yield number, dict(zip(header, values))

    return header, records()


def read_csv(path, delimiter=',', *, limits=DEFAULT_LIMITS):
    """Read a bounded UTF-8 CSV; retain the existing two-value return interface."""
    header, rows, _ = _read_csv_snapshot(path, delimiter, limits)
    return header, rows


def _check_entries(count, limits):
    if count > limits.max_report_entries:
        raise LimitError(f'Report exceeds max_report_entries ({limits.max_report_entries})')


def _checked_report(report, limits):
    """Measure the actual CLI JSON representation incrementally before returning."""
    size = 0
    for chunk in json.JSONEncoder(ensure_ascii=False, indent=2).iterencode(report):
        size += len(chunk.encode('utf-8'))
        if size > limits.max_report_bytes:
            raise LimitError(f'Report exceeds max_report_bytes ({limits.max_report_bytes})')
    return report


def _write_canonical_csv(path, mapped, limits):
    """Write the generated canonical CSV without exceeding its input budget."""
    if len(REQUIRED) > limits.max_columns or len(mapped) > limits.max_rows:
        raise LimitError('Generated canonical CSV exceeds max_columns or max_rows')
    size = 0
    with Path(path).open('wb') as handle:
        buffer = io.StringIO(newline='')
        writer = csv.writer(buffer)
        for values in _canonical_values(mapped):
            if any(len(value) > limits.max_cell_chars for value in values):
                raise LimitError('Generated canonical CSV exceeds max_cell_chars')
            buffer.seek(0)
            buffer.truncate(0)
            writer.writerow(values)
            chunk = buffer.getvalue().encode('utf-8')
            size += len(chunk)
            if size > limits.max_bytes:
                raise LimitError('Generated canonical CSV exceeds max_bytes')
            handle.write(chunk)


def _canonical_values(mapped):
    yield REQUIRED
    for _, row in mapped:
        yield [row[field] for field in REQUIRED]


def _add_limit_arguments(parser, defaults=DEFAULT_LIMITS):
    for field, default in asdict(defaults).items():
        parser.add_argument('--' + field.replace('_', '-'), type=int, default=default)


def _limits_from_args(args):
    return CsvLimits(**{field: getattr(args, field) for field in asdict(DEFAULT_LIMITS)})


def _add_registry_arguments(parser):
    parser.add_argument('--code-registry', help='Local reviewed code-list manifest (JSON)')
    parser.add_argument('--registry-sha256', help='Expected SHA-256 of that manifest')


def _registry_from_args(args):
    if bool(args.code_registry) != bool(args.registry_sha256):
        raise DataError('Supply both --code-registry and --registry-sha256')
    return load_code_registry(args.code_registry, args.registry_sha256) if args.code_registry else None


def compare(before, after, key, delimiter=',', *, limits=DEFAULT_LIMITS):
    """Compare exact strings, ignoring row and column order. Never guess a changed key."""
    def index(path):
        columns, rows, provenance = _read_csv_snapshot(path, delimiter, limits)
        if key not in columns:
            raise DataError(f'Missing key column: {key}')
        result = {}
        for number, row in rows:
            value = row[key]
            if not value.strip() or value in result:
                raise DataError(f'Empty or duplicate key in CSV record {number}')
            result[value] = row
        return columns, result, provenance
    old_columns, old, old_input = index(before)
    new_columns, new, new_input = index(after)
    removed_columns = sorted(set(old_columns) - set(new_columns))
    added_columns = sorted(set(new_columns) - set(old_columns))
    removed = sorted(old.keys() - new.keys())
    added = sorted(new.keys() - old.keys())
    entries = len(removed_columns) + len(added_columns) + len(removed) + len(added)
    _check_entries(entries, limits)
    changes = []
    for value in sorted(old.keys() & new.keys()):
        for col in old_columns:
            if col in new[value] and old[value][col] != new[value][col]:
                _check_entries(entries + len(changes) + 1, limits)
                changes.append({'key': value, 'field': col, 'before': old[value][col], 'after': new[value][col]})
    return _checked_report({
        'report_schema': 'openharvest.compare.v2',
        'ok': not any((removed_columns, added_columns, removed, added, changes)),
        'key_field': key, 'removed_columns': removed_columns, 'added_columns': added_columns,
        'removed_keys': removed, 'added_keys': added, 'changed_cells': changes,
        'inputs': {'before': old_input, 'after': new_input},
        'limits': asdict(limits)}, limits)



def _disk_snapshot(source, target, delimiter, limits):
    """Copy and hash identical bytes in chunks into a private scratch file."""
    source = Path(source)
    if not stat.S_ISREG(source.stat().st_mode):
        raise DataError('Input must be a regular file')
    digest = hashlib.sha256()
    size = 0
    with source.open('rb') as original, target.open('xb') as snapshot:
        if not stat.S_ISREG(os.fstat(original.fileno()).st_mode):
            raise DataError('Input must be a regular file')
        while True:
            chunk = original.read(min(1024 * 1024, limits.max_bytes - size + 1))
            if not chunk:
                break
            size += len(chunk)
            if size > limits.max_bytes:
                raise LimitError(f'Input exceeds max_bytes ({limits.max_bytes})')
            digest.update(chunk)
            snapshot.write(chunk)
    return {'sha256': digest.hexdigest(), 'bytes': size,
            'encoding': 'utf-8-sig', 'delimiter': delimiter}


def compare_disk(before, after, key, delimiter=',', *, limits=DISK_LIMITS,
                 max_db_bytes=DEFAULT_DB_BYTES, scratch_dir=None):
    """Compare large CSVs using private disposable SQLite indexes and bounded output.

    Keys are UTF-8 BLOBs, whose byte order preserves Unicode code-point order.
    Rows are JSON-encoded arrays of exact decoded strings, not SQL numeric values.
    Both complete inputs are indexed before reporting any changes.
    """
    if delimiter not in (',', ';', '\t'):
        raise DataError('Delimiter must be comma, semicolon or tab')
    if type(max_db_bytes) is not int or max_db_bytes < 4096:
        raise DataError('max_db_bytes must be an integer of at least 4096')
    if not isinstance(limits, CsvLimits):
        raise DataError('limits must be CsvLimits')
    report = {'report_schema': 'openharvest.compare.v2', 'ok': True,
              'key_field': key, 'removed_columns': [], 'added_columns': [],
              'removed_keys': [], 'added_keys': [], 'changed_cells': [],
              'inputs': {}, 'limits': asdict(limits),
              'engine': 'sqlite-disk-v1', 'max_db_bytes': max_db_bytes}
    entries = entry_bytes = 0

    def append(field, value):
        nonlocal entries, entry_bytes
        _check_entries(entries + 1, limits)
        # A compact entry's size is a lower bound on its final indented JSON size.
        # Check before retaining it, then verify the complete report at return.
        size = len(json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
        if entry_bytes + size > limits.max_report_bytes:
            raise LimitError(f'Report exceeds max_report_bytes ({limits.max_report_bytes})')
        entries += 1
        entry_bytes += size
        report[field].append(value)

    try:
        with tempfile.TemporaryDirectory(prefix='openharvest-', dir=scratch_dir) as folder:
            root = Path(folder)
            with closing(sqlite3.connect(str(root / 'index.sqlite3'))) as db, closing(db.cursor()) as cursor:
                # The database is disposable. No durability promises, no journal
                # sidecar, and no user-supplied SQL identifiers.
                cursor.execute('PRAGMA page_size=4096')
                cursor.execute('PRAGMA journal_mode=OFF')
                cursor.execute('PRAGMA synchronous=OFF')
                cursor.execute('PRAGMA cache_size=-4096')
                cursor.execute('PRAGMA temp_store=FILE')
                pages = min(max_db_bytes // 4096, 1_073_741_823)
                actual = cursor.execute(f'PRAGMA max_page_count={pages}').fetchone()[0]
                if actual > pages:
                    raise LimitError('SQLite database exceeds max_db_bytes')
                cursor.execute('CREATE TABLE old_rows (k BLOB PRIMARY KEY, payload TEXT NOT NULL) WITHOUT ROWID')
                cursor.execute('CREATE TABLE new_rows (k BLOB PRIMARY KEY, payload TEXT NOT NULL) WITHOUT ROWID')

                def index(source, label, table):
                    snapshot = root / (label + '.csv')
                    provenance = _disk_snapshot(source, snapshot, delimiter, limits)
                    with snapshot.open(encoding='utf-8-sig', newline='') as handle:
                        header, rows = _csv_rows(handle, delimiter, limits)
                        if key not in header:
                            raise DataError(f'Missing key column: {key}')
                        for number, row in rows:
                            value = row[key]
                            if not value.strip():
                                raise DataError(f'{label}: empty key in CSV record {number}')
                            payload = json.dumps([row[h] for h in header], ensure_ascii=False,
                                                 separators=(',', ':'))
                            try:
                                cursor.execute(f'INSERT INTO {table} (k, payload) VALUES (?, ?)',
                                           (value.encode('utf-8'), payload))
                            except sqlite3.IntegrityError as exc:
                                raise DataError(f'{label}: duplicate key in CSV record {number}') from exc
                    db.commit()
                    snapshot.unlink()
                    return header, provenance

                old_columns, report['inputs']['before'] = index(before, 'before', 'old_rows')
                new_columns, report['inputs']['after'] = index(after, 'after', 'new_rows')
                for col in sorted(set(old_columns) - set(new_columns)):
                    append('removed_columns', col)
                for col in sorted(set(new_columns) - set(old_columns)):
                    append('added_columns', col)
                new_positions = {col: i for i, col in enumerate(new_columns)}
                fields = [(i, new_positions[col], col) for i, col in enumerate(old_columns)
                          if col in new_positions]
                # Explicitly finalize both active statements before closing the database.
                # On Windows an unfinished cursor can retain the file lock on error.
                with closing(db.execute('SELECT k, payload FROM old_rows ORDER BY k')) as old, \
                     closing(db.execute('SELECT k, payload FROM new_rows ORDER BY k')) as new:
                    left, right = next(old, None), next(new, None)
                    while left is not None or right is not None:
                        if right is None or (left is not None and left[0] < right[0]):
                            append('removed_keys', left[0].decode('utf-8'))
                            left = next(old, None)
                        elif left is None or right[0] < left[0]:
                            append('added_keys', right[0].decode('utf-8'))
                            right = next(new, None)
                        else:
                            a, b = json.loads(left[1]), json.loads(right[1])
                            value = left[0].decode('utf-8')
                            for i, j, col in fields:
                                if a[i] != b[j]:
                                    append('changed_cells', {'key': value, 'field': col,
                                                             'before': a[i], 'after': b[j]})
                            left, right = next(old, None), next(new, None)
                report['ok'] = entries == 0
                return _checked_report(report, limits)
    except sqlite3.Error as exc:
        if getattr(exc, 'sqlite_errorcode', None) == getattr(sqlite3, 'SQLITE_FULL', 13) or 'database or disk is full' in str(exc).lower():
            raise LimitError('SQLite database exceeds max_db_bytes or available disk space') from exc
        raise DataError(f'Disk-backed comparison failed: {exc}') from exc


REQUIRED = ('country', 'market_id', 'commodity_id', 'date', 'currency', 'price', 'unit', 'price_type', 'price_flag', 'source')
AUDIT_SCHEMA = 'openharvest.audit.v2'
MASS_UNIT_SCHEMA = 'explicit-mass-v1'
IDENTITY_SCHEMA = 'canonical-observation-v1'
IDENTITY_FIELDS = tuple(field for field in REQUIRED if field != 'price')
WEIGHTS = {'g': Decimal('0.001'), 'kg': Decimal('1'), 't': Decimal('1000'), 'lb': Decimal('0.45359237')}
PRICE_TYPES = {'retail', 'wholesale', 'farmgate'}
FLAGS = {'observed', 'imputed', 'forecast', 'aggregate', 'mixed_actual_aggregate', 'estimated'}


def kilograms(unit):
    """Only convert explicit mass quantities; no volume or ambiguous package units."""
    match = re.fullmatch(r'(?:(\d+(?:\.\d+)?) )?(g|kg|t|lb)', unit.strip())
    if not match:
        return None
    quantity = Decimal(match[1] or '1')
    return quantity * WEIGHTS[match[2]] if quantity > 0 else None


def unit_error(unit):
    """Distinguish an invalid explicit mass quantity from unsupported conversion."""
    match = re.fullmatch(r'([+-]?[0-9]+(?:\.[0-9]+)?) (g|kg|t|lb)', unit.strip())
    if match and Decimal(match[1]) <= 0:
        return 'invalid_unit_quantity'
    return 'unconvertible_unit'


def duplicate_observations(rows):
    """Link every repeated key member to another member; never choose a winner."""
    first, related = {}, {}
    for number, row in rows:
        identity = tuple(row[field] for field in IDENTITY_FIELDS)
        if identity in first:
            first_number, first_price = first[identity]
            related[number] = (first_number, first_price)
            related.setdefault(first_number, (number, row['price']))
        else:
            first[identity] = (number, row['price'])
    return related


def iso_date(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Expected YYYY-MM-DD')
    return dt.date.fromisoformat(value)


@dataclass(frozen=True)
class CodeRegistry:
    """A caller-reviewed snapshot, not a built-in authoritative registry."""

    countries: frozenset
    currencies: frozenset
    sha256: str
    country_source: tuple
    currency_source: tuple

    def descriptor(self):
        names = ('url', 'retrieved_on', 'sha256', 'scope')
        return {'schema': 'openharvest.code-registry.v1', 'sha256': self.sha256,
                'countries': len(self.countries), 'currencies': len(self.currencies),
                'country_source': dict(zip(names, self.country_source)),
                'currency_source': dict(zip(names, self.currency_source)),
                'note': 'Membership only; source metadata is caller-supplied and not authenticated.'}


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DataError('Duplicate JSON key in registry manifest')
        result[key] = value
    return result


def load_code_registry(path, expected_sha256):
    """Load a small local, explicitly pinned code-list manifest without network access."""
    if not isinstance(expected_sha256, str) or not re.fullmatch(r'[a-f0-9]{64}', expected_sha256):
        raise DataError('Expected lowercase 64-character registry SHA-256')
    raw = _read_bounded_bytes(path, 1024 * 1024)
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise DataError('Registry SHA-256 mismatch')
    manifest = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=_unique_json_object)
    if not isinstance(manifest, dict) or set(manifest) != {
        'schema', 'countries', 'currencies', 'country_source', 'currency_source'
    } or manifest['schema'] != 'openharvest.code-registry.v1':
        raise DataError('Unsupported registry manifest schema')

    def codes(field):
        values = manifest[field]
        if not isinstance(values, list) or not values or any(
            not isinstance(value, str) or not re.fullmatch(r'[A-Z]{3}', value)
            for value in values
        ) or len(set(values)) != len(values):
            raise DataError(f'{field} requires unique uppercase three-letter codes')
        return frozenset(values)

    def source(field):
        value = manifest[field]
        names = ('url', 'retrieved_on', 'sha256', 'scope')
        if not isinstance(value, dict) or set(value) != set(names) or any(
            not isinstance(value[k], str) or not value[k].strip() or len(value[k]) > 2048
            for k in names
        ):
            raise DataError(f'Invalid {field} metadata')
        url = urlsplit(value['url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or url.fragment:
            raise DataError('Registry source must be a public HTTPS URL without credentials, query or fragment')
        iso_date(value['retrieved_on'])
        if not re.fullmatch(r'[a-f0-9]{64}', value['sha256']):
            raise DataError(f'Invalid {field} source SHA-256')
        return tuple(value[k] for k in names)

    return CodeRegistry(codes('countries'), codes('currencies'), expected_sha256,
                        source('country_source'), source('currency_source'))


def audit(path, as_of, stale_days=30, delimiter=',', *, limits=DEFAULT_LIMITS, registry=None):
    """Audit canonical market observations; warnings never imply that a price is false."""
    if stale_days < 0:
        raise DataError('stale-days must be nonnegative')
    if registry is not None and not isinstance(registry, CodeRegistry):
        raise DataError('Use load_code_registry to provide a reviewed registry')
    columns, rows, provenance = _read_csv_snapshot(path, delimiter, limits)
    missing = set(REQUIRED) - set(columns)
    if missing:
        raise DataError('Missing required columns: ' + ', '.join(sorted(missing)))
    findings, normalized = [], []
    duplicates = duplicate_observations(rows)
    for number, row in rows:
        start = len(findings)
        def add(code, severity, field, **context):
            _check_entries(len(findings) + len(normalized) + 1, limits)
            findings.append({'record': number, 'code': code, 'severity': severity, 'field': field, **context})
        for field in REQUIRED:
            if not row[field].strip():
                add('missing_value', 'error', field)
        for field in ('country', 'currency'):
            if not re.fullmatch(r'[A-Z]{3}', row[field]):
                add('invalid_code_format', 'error', field)
            elif registry is not None:
                allowed = registry.countries if field == 'country' else registry.currencies
                if row[field] not in allowed:
                    add('code_not_in_registry', 'error', field, value=row[field])
        if row['price_type'] not in PRICE_TYPES:
            add('unknown_price_type', 'error', 'price_type')
        if row['price_flag'] not in FLAGS:
            add('unknown_price_flag', 'error', 'price_flag')
        try:
            date = iso_date(row['date'])
            if row['price_flag'] != 'forecast':
                age = (as_of - date).days
                if age < 0:
                    add('future_nonforecast', 'error', 'date')
                elif age > stale_days:
                    add('older_than_threshold', 'warning', 'date')
        except ValueError:
            add('invalid_date', 'error', 'date')
        price = None
        try:
            if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', row['price']):
                raise InvalidOperation
            price = Decimal(row['price'])
            if price <= 0:
                raise InvalidOperation
        except InvalidOperation:
            price = None
            add('invalid_positive_decimal', 'error', 'price')
        weight = kilograms(row['unit'])
        if weight is None:
            add(unit_error(row['unit']), 'error', 'unit')
        if number in duplicates:
            related_record, related_price = duplicates[number]
            add('duplicate_observation_key', 'error', 'market_id',
                related_record=related_record, price=row['price'],
                related_price=related_price)
        row_errors = any(f['severity'] == 'error' for f in findings[start:])
        if price is not None and weight is not None and not row_errors:
            with localcontext() as ctx:
                ctx.prec = 28
                per_kg = str(price / weight)
            _check_entries(len(findings) + len(normalized) + 1, limits)
            normalized.append({'record': number, 'original': row, 'price_per_kg': per_kg,
                               'currency': row['currency'], 'price_type': row['price_type'],
                               'price_flag': row['price_flag']})
    counts = {severity: sum(f['severity'] == severity for f in findings) for severity in ('error', 'warning')}
    complete = len(normalized) == len(rows)
    return _checked_report({'report_schema': AUDIT_SCHEMA, 'identity_schema': IDENTITY_SCHEMA,
            'ok': counts['error'] == 0 and complete, 'as_of': as_of.isoformat(), 'stale_days': stale_days,
            'records': len(rows), 'normalized_count': len(normalized),
            'excluded_count': len(rows) - len(normalized), 'normalization_complete': complete,
            'counts': counts, 'findings': findings, 'normalized': normalized,
            'input': provenance, 'limits': asdict(limits),
            'measurement_schema': MASS_UNIT_SCHEMA,
            'code_validation': {'mode': 'format-only'} if registry is None else
                {'mode': 'pinned-membership', 'registry': registry.descriptor()}}, limits)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    diff = subs.add_parser('compare', help='Exact string comparison of two keyed CSV files')
    diff.add_argument('before')
    diff.add_argument('after')
    diff.add_argument('--key', required=True)
    disk = subs.add_parser('compare-disk', help='Exact keyed CSV comparison with disposable disk-backed indexes')
    disk.add_argument('before')
    disk.add_argument('after')
    disk.add_argument('--key', required=True)
    disk.add_argument('--max-db-bytes', type=int, default=DEFAULT_DB_BYTES)
    disk.add_argument('--scratch-dir', type=Path)
    check = subs.add_parser('audit', help='Audit a canonical agricultural price CSV')
    check.add_argument('file')
    check.add_argument('--as-of', required=True, type=iso_date)
    check.add_argument('--stale-days', type=int, default=30)
    for sub in (diff, check, disk):
        sub.add_argument('--delimiter', choices=[',', ';', '\t'], default=',')
        _add_limit_arguments(sub, DISK_LIMITS if sub is disk else DEFAULT_LIMITS)
    _add_registry_arguments(check)
    args = parser.parse_args(argv)
    try:
        limits = _limits_from_args(args)
        if args.command == 'compare':
            report = compare(args.before, args.after, args.key, args.delimiter, limits=limits)
        elif args.command == 'compare-disk':
            report = compare_disk(args.before, args.after, args.key, args.delimiter,
                                  limits=limits, max_db_bytes=args.max_db_bytes,
                                  scratch_dir=args.scratch_dir)
        else:
            report = audit(args.file, args.as_of, args.stale_days, args.delimiter,
                           limits=limits, registry=_registry_from_args(args))
    except (OSError, UnicodeError, ValueError, csv.Error, ArithmeticError) as exc:
        parser.exit(2, f'openharvest: {exc}\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
