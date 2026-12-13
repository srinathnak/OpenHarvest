"""Bounded, aggregate-only audit of FAOSTAT normalized producer price archives."""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import re
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

MEMBER = 'Prices_E_All_Data_(Normalized).csv'
REQUIRED = {'Area Code', 'Item Code', 'Element Code', 'Year', 'Months Code',
            'Months', 'Unit', 'Value', 'Flag'}
EXPECTED_UNITS = {
    '5530': {'LCU', 'LCU/TONNE', 'LCU/T', '(LCU)/T'},
    '5531': {'SLC', 'SLC/TONNE', 'SLC/T', '(SLC)/T'},
    '5532': {'USD', 'USD/TONNE', 'USD/T'},
}
MAX_ROWS = 3_000_000
MAX_BYTES = 400_000_000


def fingerprint(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def audit_csv(handle, max_rows=MAX_ROWS, as_of_year=None):
    """Preserve categories, report candidates for review; never amend source values."""
    if as_of_year is None:
        as_of_year = dt.date.today().year
    reader = csv.reader(handle, strict=True)
    header = next(reader, None)
    if not header or len(header) != len(set(header)) or not REQUIRED <= set(header):
        raise ValueError('Unexpected FAOSTAT normalized CSV header')
    findings = collections.Counter()
    elements = collections.Counter()
    flags = collections.Counter()
    frequencies = collections.Counter()
    units_by_element = collections.defaultdict(collections.Counter)
    areas, items, seen = set(), set(), set()
    first_year = last_year = None
    total = 0
    for number, values in enumerate(reader, 2):
        total += 1
        if total > max_rows:
            raise ValueError('Row limit exceeded; no partial report returned')
        if len(values) != len(header):
            raise ValueError(f'Unexpected column count in record {number}')
        row = dict(zip(header, values))
        element = row['Element Code']
        unit = row['Unit'].strip().upper()
        flag = row['Flag'] or '<blank>'
        flags[flag] += 1
        elements[element] += 1
        units_by_element[element][row['Unit'] or '<blank>'] += 1
        if row['Area Code']:
            areas.add(row['Area Code'])
        if row['Item Code']:
            items.add(row['Item Code'])
        key = tuple(row[k] for k in (
            'Area Code', 'Item Code', 'Element Code', 'Year', 'Months Code'))
        if any(not re.fullmatch(r'[0-9]+', value) for value in key):
            findings['missing_or_non_numeric_key'] += 1
        else:
            if key in seen:
                findings['repeated_observation_key'] += 1
            seen.add(key)
        try:
            if not re.fullmatch(r'[0-9]{4}', row['Year']):
                raise ValueError
            year = int(row['Year'])
            if year < 1900 or year > as_of_year:
                findings['year_outside_review_range'] += 1
            first_year = year if first_year is None else min(first_year, year)
            last_year = year if last_year is None else max(last_year, year)
        except ValueError:
            findings['invalid_year'] += 1
        month = row['Months'].strip().lower()
        if month == 'annual value':
            frequencies['annual'] += 1
        elif month in ('january', 'february', 'march', 'april', 'may', 'june',
                       'july', 'august', 'september', 'october', 'november', 'december'):
            frequencies['monthly'] += 1
        else:
            frequencies['other_or_unspecified'] += 1
        if element in EXPECTED_UNITS and unit not in EXPECTED_UNITS[element]:
            findings['unexpected_price_unit_for_element'] += 1
        if not row['Value'].strip():
            findings['blank_value'] += 1
            continue
        try:
            value = Decimal(row['Value'])
            if not value.is_finite():
                raise InvalidOperation
        except InvalidOperation:
            findings['non_numeric_or_nonfinite_value'] += 1
            continue
        if element in EXPECTED_UNITS and value <= 0:
            findings['nonpositive_producer_price'] += 1
    if not total:
        raise ValueError('No FAOSTAT data records')
    return {
        'adapter': 'faostat-pp-v1',
        'records': total, 'distinct_area_codes': len(areas),
        'distinct_item_codes': len(items), 'first_year': first_year,
        'last_year': last_year, 'as_of_year': as_of_year,
        'elements': dict(elements), 'flags': dict(flags),
        'frequencies': dict(frequencies),
        'units_by_element': {k: dict(v) for k, v in units_by_element.items()},
        'review_findings': dict(findings),
        'note': 'Counts are observations, not countries or verified source defects. '
                'Repeated keys, blanks and nonpositive values require domain review. '
                'No currency conversion, imputation, or market-level inference.',
    }


def audit_zip(path, encoding='utf-8-sig', max_rows=MAX_ROWS, as_of_year=None):
    """Read only the known main CSV member; never extract archive paths."""
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        entries = [m for m in archive.infolist()
                   if m.filename.rsplit('/', 1)[-1] == MEMBER and not m.is_dir()]
        if len(entries) != 1:
            raise ValueError('Expected exactly one producer-price CSV member')
        member = entries[0]
        if member.file_size > MAX_BYTES:
            raise ValueError('Uncompressed CSV exceeds size limit')
        with archive.open(member) as raw, io.TextIOWrapper(
                raw, encoding=encoding, newline='') as handle:
            result = audit_csv(handle, max_rows, as_of_year)
    result['archive_sha256'] = fingerprint(path)
    result['archive_bytes'] = path.stat().st_size
    result['csv_member'] = member.filename
    result['encoding'] = encoding
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive')
    parser.add_argument('--encoding', choices=['utf-8-sig', 'latin-1'], default='utf-8-sig')
    parser.add_argument('--as-of-year', type=int, default=dt.date.today().year)
    args = parser.parse_args(argv)
    try:
        report = audit_zip(args.archive, args.encoding, as_of_year=args.as_of_year)
    except (ValueError, OSError, UnicodeError, csv.Error, zipfile.BadZipFile) as exc:
        parser.exit(2, f'openharvest-faostat: {exc}\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
