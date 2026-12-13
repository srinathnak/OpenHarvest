"""Audit original WFP country CSV files downloaded from HDX."""
import argparse
import csv
import json
import re
import tempfile
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from openharvest import (DataError, DEFAULT_LIMITS, audit, iso_date,
                         _read_csv_snapshot, _write_canonical_csv, _check_entries,
                         _checked_report, _add_limit_arguments, _limits_from_args,
                         _add_registry_arguments, _registry_from_args)

FIELDS = {'date', 'market_id', 'commodity_id', 'unit', 'priceflag',
          'pricetype', 'currency', 'price'}
TYPES = {'retail': 'retail', 'wholesale': 'wholesale', 'farm gate': 'farmgate',
         'farmgate': 'farmgate'}
FLAGS = {'actual': 'observed', 'aggregate': 'aggregate',
         'actual,aggregate': 'mixed_actual_aggregate', 'estimated': 'estimated',
         'forecasted': 'forecast'}


def audit_wfp(path, country, source, as_of, stale_days=60, summary_only=False,
              *, limits=DEFAULT_LIMITS, registry=None):
    if not re.fullmatch(r'[A-Z]{3}', country) or not source.strip():
        raise DataError('Require explicit three-letter country and nonempty source ID')
    header, rows, provenance = _read_csv_snapshot(path, ',', limits)
    missing = FIELDS - set(header)
    if missing:
        raise DataError('Missing WFP columns: ' + ', '.join(sorted(missing)))
    originals, mapped, rejected = [], [], []
    units, flags, stages = Counter(), Counter(), Counter()
    hxl_skipped = False
    for number, row in rows:
        if number == 2 and row['date'].startswith('#date') and all(
            not value or value.startswith('#') for value in row.values()
        ):
            hxl_skipped = True
            continue
        originals.append({'source_record': number, 'original': row})
        units[row['unit']] += 1
        flags[row['priceflag']] += 1
        stages[row['pricetype']] += 1
        reasons = []
        if 'countryiso3' in row and row['countryiso3'] != country:
            reasons.append('country_mismatch')
        stage = TYPES.get(row['pricetype'].strip().lower())
        flag = FLAGS.get(row['priceflag'].strip().lower())
        if stage is None:
            reasons.append('unsupported_price_type')
        if flag is None:
            reasons.append('unsupported_price_flag')
        if reasons:
            rejected.append({'source_record': number, 'reasons': reasons})
            continue
        mapped.append((number, {
            'country': country, 'market_id': row['market_id'],
            'commodity_id': row['commodity_id'], 'date': row['date'],
            'currency': row['currency'], 'price': row['price'],
            'unit': row['unit'].strip().lower(), 'price_type': stage,
            'price_flag': flag, 'source': source,
        }))
    if not originals:
        raise DataError('No WFP observations found')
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
    dates = []
    for entry in originals:
        try:
            dates.append(iso_date(entry['original']['date']))
        except ValueError:
            pass
    report = {
        'ok': not rejected and result['ok'],
        'adapter': 'wfp-country-csv-v1',
        'country': country, 'source': source,
        'input_sha256': provenance['sha256'],
        'input': provenance, 'limits': asdict(limits),
        'code_validation': result['code_validation'],
        'as_of': as_of.isoformat(), 'stale_days': stale_days,
        'input_records': len(originals), 'mapped_records': len(mapped),
        'rejected_count': len(rejected), 'hxl_metadata_row_skipped': hxl_skipped,
        'first_valid_date': min(dates).isoformat() if dates else None,
        'last_valid_date': max(dates).isoformat() if dates else None,
        'units': dict(units), 'source_flags': dict(flags),
        'source_price_types': dict(stages),
        'normalized_count': len(result['normalized']),
        'audit_counts': result['counts'],
        'audit_findings_by_code': dict(Counter(f['code'] for f in result['findings'])),
        'mapping_rejections_by_code': dict(Counter(
            reason for r in rejected for reason in r['reasons'])),
        'note': 'Audit findings and mapping limitations are not verified source errors. Includes all commodity categories. Nested input fingerprint identifies generated canonical CSV, not the original source.',
    }
    if not summary_only:
        report.update(source_records=originals, rejected_records=rejected, audit=result)
    return _checked_report(report, limits)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    parser.add_argument('--country', required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--as-of', required=True, type=iso_date)
    parser.add_argument('--stale-days', type=int, default=60)
    parser.add_argument('--summary-only', action='store_true')
    _add_limit_arguments(parser)
    _add_registry_arguments(parser)
    args = parser.parse_args(argv)
    try:
        report = audit_wfp(args.file, args.country, args.source, args.as_of,
                           args.stale_days, args.summary_only,
                           limits=_limits_from_args(args), registry=_registry_from_args(args))
    except (OSError, UnicodeError, ValueError, csv.Error, ArithmeticError) as exc:
        parser.exit(2, f'openharvest-wfp: {exc}\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
