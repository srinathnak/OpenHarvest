"""Build a small, attributed annual USD producer-price research subset."""
import argparse
import csv
import datetime as dt
import io
import json
import re
import tempfile
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openharvest_faostat import EXPECTED_UNITS, MAX_BYTES, MAX_ROWS, MEMBER, fingerprint
from scripts.faostat_pilot import URL, MAX_DOWNLOAD, get

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'reports/faostat-2026-12-13.json'
AREAS = frozenset(('Argentina', 'Australia', 'Brazil', 'Canada', 'France', 'India',
                   'Japan', 'Kenya', 'South Africa', 'United States of America'))
ITEMS = frozenset(('15', '27', '56'))  # FAOSTAT wheat, rice, maize; display original names
FIRST, LAST = 2015, 2024
FIELDS = {'Area Code', 'Area', 'Item Code', 'Item', 'Element Code', 'Year',
          'Months Code', 'Months', 'Unit', 'Value', 'Flag'}


def extract(handle, max_rows=MAX_ROWS):
    reader = csv.reader(handle, strict=True)
    header = next(reader, None)
    if not header or len(header) != len(set(header)) or not FIELDS <= set(header):
        raise ValueError('Unexpected normalized FAOSTAT price CSV header')
    areas, items, rows, seen = {}, {}, [], set()
    total = 0
    for number, values in enumerate(reader, 2):
        total += 1
        if total > max_rows or len(values) != len(header):
            raise ValueError('Row limit or invalid CSV width')
        row = dict(zip(header, values))
        if (row['Element Code'] != '5532' or row['Months'] != 'Annual value'
                or row['Area'] not in AREAS or row['Item Code'] not in ITEMS):
            continue
        if not re.fullmatch(r'[0-9]{4}', row['Year']):
            raise ValueError('Invalid year in selected record')
        year = int(row['Year'])
        if not FIRST <= year <= LAST:
            continue
        a, i = row['Area Code'], row['Item Code']
        if (not re.fullmatch(r'[0-9]+', a) or not row['Item'].strip()
                or row['Unit'].strip().upper() not in EXPECTED_UNITS['5532']):
            raise ValueError('Invalid selected series identifiers or unit')
        value = row['Value']
        try:
            if not re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?', value) or not Decimal(value).is_finite():
                raise InvalidOperation
        except InvalidOperation:
            raise ValueError('Invalid selected price value; no partial subset returned')
        if areas.setdefault(a, row['Area']) != row['Area'] or items.setdefault(i, row['Item']) != row['Item']:
            raise ValueError('Conflicting source labels')
        key = (a, i, year)
        if key in seen:
            raise ValueError('Repeated annual series key; no automatic aggregation')
        seen.add(key)
        rows.append([a, i, year, value, row['Flag'], row['Unit'], row.get('Note', '')])
    if not rows:
        raise ValueError('No eligible price observations')
    if len(rows) > len(AREAS) * len(ITEMS) * (LAST - FIRST + 1):
        raise ValueError('Subset exceeds planned scope')
    return {'areas': areas, 'items': items, 'observations': sorted(rows, key=lambda r: (r[0],r[1],r[2])),
            'source_records_examined': total}


def build(archive, baseline, retrieved):
    digest = fingerprint(archive)
    if digest != baseline['archive_sha256']:
        raise ValueError('Archive changed; expected the audited snapshot')
    with zipfile.ZipFile(archive) as z:
        entries = [m for m in z.infolist() if not m.is_dir() and m.filename.rsplit('/',1)[-1] == MEMBER]
        if len(entries) != 1 or entries[0].file_size > MAX_BYTES:
            raise ValueError('Unexpected archive member')
        with z.open(entries[0]) as raw, io.TextIOWrapper(raw, encoding=baseline['encoding'], newline='') as handle:
            result = extract(handle)
    if result['source_records_examined'] != baseline['records'] or fingerprint(archive) != digest:
        raise ValueError('Archive or record count does not match baseline')
    result.update(schema=1, source={
        'provider': 'FAO', 'database': 'FAOSTAT: Agricultural Producer Prices (PP)',
        'catalogue_revision': baseline['provenance']['catalogue_revision'],
        'retrieved_utc': retrieved, 'archive_sha256': digest,
        'source_url': baseline['provenance']['source_url'],
        'terms_url': baseline['provenance']['terms_url'],
        'license': 'CC BY 4.0 subject to FAO database terms and third-party exceptions',
        'selection': 'Selected areas and three source commodity codes, 2015–2024; annual element 5532 only. No imputation or value changes.',
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='A locally retained archive matching the original audit')
    parser.add_argument('--output', type=Path, default=Path('pilot-output/crop-explorer.json'))
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    if baseline['provenance']['source_url'] != URL:
        raise ValueError('Unexpected baseline source')
    with tempfile.TemporaryDirectory() as d:
        archive = args.archive
        if archive is None:
            content, _ = get(URL, MAX_DOWNLOAD)
            archive = Path(d) / 'source.zip'
            archive.write_bytes(content)
        result = build(archive, baseline, dt.datetime.now(dt.timezone.utc).isoformat())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    # Bounded, machine-readable output for a reviewable publication step.
    print('CROP_META ' + json.dumps({k:v for k,v in result.items() if k!='observations'}, ensure_ascii=True))
    for row in result['observations']:
        print('CROP_ROW ' + json.dumps(row, ensure_ascii=True, separators=(',',':')))
    print('CROP_COUNT ' + str(len(result['observations'])))


if __name__ == '__main__':
    main()
