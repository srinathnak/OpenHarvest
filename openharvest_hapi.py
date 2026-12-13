"""Audit a saved HDX HAPI Food Prices CSV without altering the source."""
import argparse
import csv
import json
import tempfile
from dataclasses import asdict
from pathlib import Path

from openharvest import (DataError, DEFAULT_LIMITS, audit, iso_date,
                         _read_csv_snapshot, _write_canonical_csv, _check_entries,
                         _checked_report, _add_limit_arguments, _limits_from_args,
                         _add_registry_arguments, _registry_from_args)

HAPI_FIELDS = (
    'location_code', 'market_code', 'commodity_code', 'reference_period_start',
    'reference_period_end', 'currency_code', 'price', 'unit', 'price_type',
    'price_flag', 'resource_hdx_id',
)
TYPES = {'Retail': 'retail', 'Wholesale': 'wholesale', 'Farm Gate': 'farmgate'}
FLAGS = {'actual': 'observed', 'aggregate': 'aggregate',
         'actual,aggregate': 'mixed_actual_aggregate'}


def audit_hapi(path, as_of, stale_days=60, *, limits=DEFAULT_LIMITS, registry=None):
    """Preserve all source records and distinguish adapter rejections from audit findings."""
    header, rows, provenance = _read_csv_snapshot(path, ',', limits)
    missing = set(HAPI_FIELDS) - set(header)
    if missing:
        raise DataError('Missing HAPI fields: ' + ', '.join(sorted(missing)))
    mapped, rejected, originals = [], [], []
    for number, row in rows:
        original = {'source_record': number, 'original': row}
        originals.append(original)
        reasons = []
        if row['price_type'] not in TYPES:
            reasons.append('unsupported_price_type')
        if row['price_flag'] not in FLAGS:
            reasons.append('unsupported_price_flag')
        try:
            start = iso_date(row['reference_period_start'])
            end = iso_date(row['reference_period_end'])
            if end < start:
                reasons.append('reversed_reference_period')
        except ValueError:
            reasons.append('invalid_reference_period')
        if not row['resource_hdx_id'].strip():
            reasons.append('missing_resource_id')
        if reasons:
            rejected.append({'source_record': number, 'reasons': reasons})
            continue
        mapped.append((number, {
            'country': row['location_code'],
            'market_id': row['market_code'],
            'commodity_id': row['commodity_code'],
            'date': row['reference_period_end'],
            'currency': row['currency_code'],
            'price': row['price'],
            'unit': row['unit'].strip().lower(),
            'price_type': TYPES[row['price_type']],
            'price_flag': FLAGS[row['price_flag']],
            'source': row['resource_hdx_id'],
        }))
    if not originals:
        raise DataError('Input contains no data records')
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / 'canonical.csv'
        _write_canonical_csv(target, mapped, limits)
        result = audit(target, as_of, stale_days, limits=limits, registry=registry)
    # Bound the full report construction, including retained source records.
    _check_entries(len(originals) + len(rejected) + len(result['findings']) +
                   len(result['normalized']), limits)
    for entry in result['findings'] + result['normalized']:
        entry['source_record'] = mapped[entry['record'] - 2][0]
        if 'related_record' in entry:
            entry['related_source_record'] = mapped[entry['related_record'] - 2][0]
    report = {
        'ok': not rejected and result['ok'],
        'adapter': 'hdx-hapi-food-prices-v1',
        'input_sha256': provenance['sha256'],
        'input': provenance, 'limits': asdict(limits),
        'input_records': len(originals),
        'mapped_records': len(mapped),
        'rejected_records': rejected,
        'source_records': originals,
        'audit': result,
        'date_policy': 'Reference period end, not exact observation date',
        'note': 'Unsupported mappings and audit findings are not evidence of source errors. Nested input fingerprint identifies generated canonical CSV, not the original source.',
    }
    return _checked_report(report, limits)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', help='Saved HDX HAPI food prices CSV')
    parser.add_argument('--as-of', required=True, type=iso_date)
    parser.add_argument('--stale-days', type=int, default=60)
    _add_limit_arguments(parser)
    _add_registry_arguments(parser)
    args = parser.parse_args(argv)
    try:
        report = audit_hapi(args.file, args.as_of, args.stale_days,
                            limits=_limits_from_args(args), registry=_registry_from_args(args))
    except (OSError, UnicodeError, ValueError, csv.Error, ArithmeticError) as exc:
        parser.exit(2, f'openharvest-hapi: {exc}\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
