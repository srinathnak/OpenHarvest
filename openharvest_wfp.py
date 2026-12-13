"""Audit original WFP country CSV files downloaded from HDX."""
import argparse
import csv
import hashlib
import io
import json
import re
import tempfile
from collections import Counter
from pathlib import Path
from openharvest import DataError, REQUIRED, audit, iso_date

FIELDS = {'date', 'market_id', 'commodity_id', 'unit', 'priceflag',
          'pricetype', 'currency', 'price'}
TYPES = {'retail': 'retail', 'wholesale': 'wholesale', 'farm gate': 'farmgate',
         'farmgate': 'farmgate'}
FLAGS = {'actual': 'observed', 'aggregate': 'aggregate',
         'actual,aggregate': 'mixed_actual_aggregate', 'estimated': 'estimated',
         'forecasted': 'forecast'}


def audit_wfp(path, country, source, as_of, stale_days=60, summary_only=False):
    if not re.fullmatch(r'[A-Z]{3}', country) or not source.strip():
        raise DataError('Require explicit three-letter country and nonempty source ID')
    data = Path(path).read_bytes()
    reader = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    header = next(reader, None)
    if not header or any(not h.strip() for h in header) or len(set(header)) != len(header):
        raise DataError('CSV requires unique nonempty headers')
    missing = FIELDS - set(header)
    if missing:
        raise DataError('Missing WFP columns: ' + ', '.join(sorted(missing)))
    originals, mapped, rejected = [], [], []
    units, flags, stages = Counter(), Counter(), Counter()
    hxl_skipped = False
    for number, values in enumerate(reader, 2):
        if len(values) != len(header):
            raise DataError(f'CSV record {number}: unexpected column count')
        row = dict(zip(header, values))
        if number == 2 and row['date'].startswith('#date') and all(
            not value or value.startswith('#') for value in values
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
        with target.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=REQUIRED)
            writer.writeheader()
            writer.writerows(row for _, row in mapped)
        result = audit(target, as_of, stale_days)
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
        'input_sha256': hashlib.sha256(data).hexdigest(),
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
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    parser.add_argument('--country', required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--as-of', required=True, type=iso_date)
    parser.add_argument('--stale-days', type=int, default=60)
    parser.add_argument('--summary-only', action='store_true')
    args = parser.parse_args(argv)
    try:
        report = audit_wfp(args.file, args.country, args.source, args.as_of,
                           args.stale_days, args.summary_only)
    except (OSError, UnicodeError, ValueError, csv.Error, ArithmeticError) as exc:
        parser.exit(2, f'openharvest-wfp: {exc}\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
