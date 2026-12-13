"""Experimental offline checks for tabular data and agricultural price observations."""
import argparse
import csv
import datetime as dt
import json
import re
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path


class DataError(ValueError):
    """Malformed input that cannot be processed safely."""


def read_csv(path, delimiter=','):
    with Path(path).open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.reader(handle, delimiter=delimiter, strict=True)
        header = next(reader, None)
        if not header or any(not h.strip() for h in header) or len(set(header)) != len(header):
            raise DataError('CSV requires unique, nonempty column names')
        rows = []
        for number, values in enumerate(reader, 2):
            if len(values) != len(header):
                raise DataError(f'CSV record {number}: unexpected number of columns')
            rows.append((number, dict(zip(header, values))))
    return header, rows


def compare(before, after, key, delimiter=','):
    """Compare exact strings, ignoring row and column order. Never guess a changed key."""
    def index(path):
        columns, rows = read_csv(path, delimiter)
        if key not in columns:
            raise DataError(f'Missing key column: {key}')
        result = {}
        for number, row in rows:
            value = row[key]
            if not value.strip() or value in result:
                raise DataError(f'Empty or duplicate key in CSV record {number}')
            result[value] = row
        return columns, result
    old_columns, old = index(before)
    new_columns, new = index(after)
    removed_columns = sorted(set(old_columns) - set(new_columns))
    added_columns = sorted(set(new_columns) - set(old_columns))
    removed = sorted(old.keys() - new.keys())
    added = sorted(new.keys() - old.keys())
    changes = []
    for value in sorted(old.keys() & new.keys()):
        for col in old_columns:
            if col in new[value] and old[value][col] != new[value][col]:
                changes.append({'key': value, 'field': col, 'before': old[value][col], 'after': new[value][col]})
    return {'ok': not any((removed_columns, added_columns, removed, added, changes)),
            'key_field': key, 'removed_columns': removed_columns, 'added_columns': added_columns,
            'removed_keys': removed, 'added_keys': added, 'changed_cells': changes}


REQUIRED = ('country', 'market_id', 'commodity_id', 'date', 'currency', 'price', 'unit', 'price_type', 'price_flag', 'source')
AUDIT_SCHEMA = 'openharvest.audit.v2'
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


def audit(path, as_of, stale_days=30, delimiter=','):
    """Audit canonical market observations; warnings never imply that a price is false."""
    if stale_days < 0:
        raise DataError('stale-days must be nonnegative')
    columns, rows = read_csv(path, delimiter)
    missing = set(REQUIRED) - set(columns)
    if missing:
        raise DataError('Missing required columns: ' + ', '.join(sorted(missing)))
    findings, normalized = [], []
    duplicates = duplicate_observations(rows)
    for number, row in rows:
        start = len(findings)
        def add(code, severity, field, **context):
            findings.append({'record': number, 'code': code, 'severity': severity, 'field': field, **context})
        for field in REQUIRED:
            if not row[field].strip():
                add('missing_value', 'error', field)
        for field in ('country', 'currency'):
            if not re.fullmatch(r'[A-Z]{3}', row[field]):
                add('invalid_code_format', 'error', field)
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
            normalized.append({'record': number, 'original': row, 'price_per_kg': per_kg,
                               'currency': row['currency'], 'price_type': row['price_type'],
                               'price_flag': row['price_flag']})
    counts = {severity: sum(f['severity'] == severity for f in findings) for severity in ('error', 'warning')}
    complete = len(normalized) == len(rows)
    return {'report_schema': AUDIT_SCHEMA, 'identity_schema': IDENTITY_SCHEMA,
            'ok': counts['error'] == 0 and complete, 'as_of': as_of.isoformat(), 'stale_days': stale_days,
            'records': len(rows), 'normalized_count': len(normalized),
            'excluded_count': len(rows) - len(normalized), 'normalization_complete': complete,
            'counts': counts, 'findings': findings, 'normalized': normalized}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    diff = subs.add_parser('compare', help='Exact string comparison of two keyed CSV files')
    diff.add_argument('before')
    diff.add_argument('after')
    diff.add_argument('--key', required=True)
    check = subs.add_parser('audit', help='Audit a canonical agricultural price CSV')
    check.add_argument('file')
    check.add_argument('--as-of', required=True, type=iso_date)
    check.add_argument('--stale-days', type=int, default=30)
    for sub in (diff, check):
        sub.add_argument('--delimiter', choices=[',', ';', '\t'], default=',')
    args = parser.parse_args(argv)
    try:
        report = (compare(args.before, args.after, args.key, args.delimiter) if args.command == 'compare'
                  else audit(args.file, args.as_of, args.stale_days, args.delimiter))
    except (OSError, UnicodeError, ValueError, csv.Error, ArithmeticError) as exc:
        parser.exit(2, f'openharvest: {exc}\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
