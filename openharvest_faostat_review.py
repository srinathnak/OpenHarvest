"""Investigate nonpositive producer prices without claiming source errors."""
import argparse
import csv
import io
import json
import re
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openharvest_faostat import (
    EXPECTED_UNITS, MAX_BYTES, MAX_ROWS, MEMBER, REQUIRED, fingerprint,
)


def nested_counts(mapping):
    return {key: dict(sorted(counts.items())) for key, counts in sorted(mapping.items())}


def review_csv(handle, max_rows=MAX_ROWS, include_records=False, *, slc_keys=None):
    """Inspect signs and source categories; opt in to local record-level context."""
    reader = csv.reader(handle, strict=True)
    header = next(reader, None)
    if not header or len(header) != len(set(header)) or not REQUIRED <= set(header):
        raise ValueError('Unexpected FAOSTAT normalized CSV header')
    records = price_records = invalid_price_values = 0
    price_elements, price_flags = Counter(), Counter()
    signs, years = Counter(), Counter()
    by_element, by_flag = defaultdict(Counter), defaultdict(Counter)
    candidate_areas, candidate_items = set(), set()
    groups = defaultdict(set)
    details = []
    for number, values in enumerate(reader, 2):
        records += 1
        if records > max_rows:
            raise ValueError('Row limit exceeded; no partial report returned')
        if len(values) != len(header):
            raise ValueError(f'Unexpected column count in record {number}')
        row = dict(zip(header, values))
        element = row['Element Code']
        if element not in EXPECTED_UNITS:
            continue
        price_records += 1
        flag = row['Flag'] or '<blank>'
        price_elements[element] += 1
        price_flags[flag] += 1
        try:
            value = Decimal(row['Value'])
            if not value.is_finite():
                raise InvalidOperation
        except InvalidOperation:
            invalid_price_values += 1
            continue
        if value > 0:
            continue
        sign = 'zero' if value.is_zero() else 'negative'
        signs[sign] += 1
        by_element[element][sign] += 1
        by_flag[flag][sign] += 1
        years[row['Year'] or '<blank>'] += 1
        area, item = row['Area Code'], row['Item Code']
        if area:
            candidate_areas.add(area)
        if item:
            candidate_items.add(item)
        # Only group candidates by the original codes and period, never by price.
        # A shared key suggests a possible relationship, not a proven common source.
        key = (area, item, row['Year'], row['Months Code'])
        if all(key):
            groups[key].add(element)
            if slc_keys is not None and element == '5531':
                slc_keys.add(key)
        if include_records:
            details.append({'csv_record': number, 'sign': sign, 'original': row})
    if records == 0:
        raise ValueError('No FAOSTAT data records')
    report = {
        'adapter': 'faostat-pp-nonpositive-review-v1',
        'records': records,
        'price_records': price_records,
        'invalid_price_values': invalid_price_values,
        'price_records_by_element': dict(sorted(price_elements.items())),
        'price_records_by_flag': dict(sorted(price_flags.items())),
        'nonpositive_candidates': sum(signs.values()),
        'sign_counts': {'zero': signs['zero'], 'negative': signs['negative']},
        'candidate_signs_by_element': nested_counts(by_element),
        'candidate_signs_by_flag': nested_counts(by_flag),
        'candidates_by_year': dict(sorted(years.items())),
        'candidate_area_code_count': len(candidate_areas),
        'candidate_item_code_count': len(candidate_items),
        'candidate_groups_with_complete_area_item_period_key': len(groups),
        'candidate_groups_with_multiple_price_elements': sum(
            len(elements) > 1 for elements in groups.values()),
        'note': (
            'Candidate groups use area, item, year and month codes only. '
            'They are not verified independent events or proof of duplication. '
            'Zero and negative prices may have legitimate interpretations. '
            'Status flags are preserved verbatim; no cause is inferred. '
            'Counts by flag and element are available for contextual review.'
        ),
    }
    if include_records:
        report['local_candidate_records'] = details
    return report



def counterpart_status(text):
    """Classify the original lexical value without changing its currency."""
    try:
        value = Decimal(text)
        if not value.is_finite():
            raise InvalidOperation
    except InvalidOperation:
        return 'invalid'
    if value.is_zero():
        return 'zero'
    return 'positive' if value > 0 else 'negative'


def compare_counterparts(handle, keys, max_rows=MAX_ROWS):
    """Describe LCU and USD rows for the same exact SLC candidate keys."""
    reader = csv.reader(handle, strict=True)
    header = next(reader, None)
    if not header or len(header) != len(set(header)) or not REQUIRED <= set(header):
        raise ValueError('Unexpected FAOSTAT normalized CSV header')
    keys = set(keys)
    matches = defaultdict(dict)
    for number, values in enumerate(reader, 2):
        if number - 1 > max_rows:
            raise ValueError('Row limit exceeded; no partial report returned')
        if len(values) != len(header):
            raise ValueError(f'Unexpected column count in record {number}')
        row = dict(zip(header, values))
        element = row['Element Code']
        if element not in ('5530', '5532'):
            continue
        key = tuple(row[k] for k in ('Area Code', 'Item Code', 'Year', 'Months Code'))
        if key not in keys:
            continue
        previous = matches[key].get(element)
        matches[key][element] = (
            'multiple' if previous is not None else counterpart_status(row['Value']))
    by_element = {'5530': Counter(), '5532': Counter()}
    paired = Counter()
    for key in keys:
        lcu = matches[key].get('5530', 'missing')
        usd = matches[key].get('5532', 'missing')
        by_element['5530'][lcu] += 1
        by_element['5532'][usd] += 1
        paired[f'LCU:{lcu}|USD:{usd}'] += 1
    return {
        'unique_complete_slc_candidate_keys': len(keys),
        'counterpart_status_by_element': nested_counts(by_element),
        'paired_status_counts': dict(sorted(paired.items())),
        'note': 'Counts are unique SLC candidate keys, not independent events. '
                'Multiple matches are not resolved; no conversion, correction or causal inference.'
    }


def review_zip(path, expected_sha256, encoding='utf-8-sig',
               max_rows=MAX_ROWS, include_records=False):
    """Require an exact archive fingerprint; refuse silently changed snapshots."""
    if not re.fullmatch(r'[0-9a-fA-F]{64}', expected_sha256):
        raise ValueError('Expected SHA-256 must contain 64 hexadecimal characters')
    path = Path(path)
    actual = fingerprint(path)
    if actual != expected_sha256.lower():
        raise ValueError('Archive SHA-256 mismatch; not the requested snapshot')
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
            keys = set()
            report = review_csv(handle, max_rows, include_records, slc_keys=keys)
        with archive.open(member) as raw, io.TextIOWrapper(
                raw, encoding=encoding, newline='') as handle:
            report['slc_candidate_context'] = compare_counterparts(handle, keys, max_rows)
    if fingerprint(path) != actual:
        raise ValueError('Archive changed during review')
    report.update(archive_sha256=actual, csv_member=member.filename,
                  encoding=encoding, snapshot_match=True)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive')
    parser.add_argument('--sha256', required=True,
                        help='Expected SHA-256 of the exact source archive')
    parser.add_argument('--encoding', choices=['utf-8-sig', 'latin-1'], default='utf-8-sig')
    parser.add_argument('--include-records', action='store_true',
                        help='Include original candidate rows for local research; review before sharing')
    args = parser.parse_args(argv)
    try:
        result = review_zip(args.archive, args.sha256, args.encoding,
                            include_records=args.include_records)
    except (ValueError, OSError, UnicodeError, csv.Error, zipfile.BadZipFile) as exc:
        parser.exit(2, f'openharvest-faostat-review: {exc}\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
