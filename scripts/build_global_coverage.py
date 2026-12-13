"""Extract global coverage and selected cereal price series from the pinned FAOSTAT archive."""
import argparse
import csv
import datetime as dt
import io
import json
import re
import tempfile
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from openharvest_faostat import EXPECTED_UNITS, MAX_BYTES, MAX_ROWS, MEMBER, fingerprint
from scripts.faostat_pilot import URL, MAX_DOWNLOAD, get

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'reports/faostat-2026-12-13.json'
ITEMS = {'15', '27', '56'}
FIRST, LAST = 2015, 2024
HISTORICAL_FIRST = 1991
FIELDS = {'Area Code','Area','Item Code','Item','Element Code','Year','Months Code','Months','Unit','Value','Flag'}
MONTHS = {'january','february','march','april','may','june','july','august','september','october','november','december'}


def extract(handle, max_rows=MAX_ROWS):
    reader = csv.DictReader(handle, strict=True)
    header = reader.fieldnames
    if not header or len(header) != len(set(header)) or not FIELDS <= set(header):
        raise ValueError('Unexpected normalized FAOSTAT price CSV header')
    areas, items, coverage, prices, seen = {}, {}, {}, [], set()
    total = 0
    older = defaultdict(list)
    recent_series = set()
    for row in reader:
        total += 1
        if total > max_rows or None in row or None in row.values():
            raise ValueError('Row limit or invalid CSV width')
        a, i, e = row['Area Code'], row['Item Code'], row['Element Code']
        if not all(re.fullmatch(r'[0-9]+', v) for v in (a,i,e)) or not re.fullmatch(r'[0-9]{4}',row['Year']):
            raise ValueError('Invalid identifier or year')
        y = int(row['Year'])
        name = row['Area']
        m49 = row.get('Area Code (M49)', '').strip().lstrip("'")
        if m49 and not re.fullmatch(r'[0-9]{1,3}',m49):
            raise ValueError('Unexpected M49 code')
        m49 = m49.zfill(3) if m49 else ''
        area = {'name':name,'m49':m49}
        if areas.setdefault(a,area) != area:
            raise ValueError('Conflicting area metadata')
        c = coverage.setdefault(a, {'count':0,'first':y,'last':y,'annual':0,'monthly':0,'other':0,'elements':Counter(),'years':Counter(),'items':set(),'annual_cereal':Counter(),'recent_cereal':Counter(),'historical_cereal':Counter(),'price_years':{}})
        c['count'] += 1
        c['first'],c['last'] = min(c['first'],y),max(c['last'],y)
        c['elements'][e] += 1
        c['years'][str(y)] += 1
        c['items'].add(i)
        period = row['Months'].strip().lower()
        frequency = 'annual' if period == 'annual value' else ('monthly' if period in MONTHS else 'other')
        c[frequency] += 1
        if e in EXPECTED_UNITS:
            dates = c['price_years'].setdefault(e, [y,y])
            dates[0],dates[1] = min(dates[0],y),max(dates[1],y)
        if frequency != 'annual' or i not in ITEMS or e not in EXPECTED_UNITS or not HISTORICAL_FIRST <= y <= LAST:
            continue
        value = row['Value']
        if (not re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?',value)
                or abs(Decimal(value)) > Decimal('1e12')
                or row['Unit'].strip().upper() not in EXPECTED_UNITS[e]):
            raise ValueError('Invalid selected price value or unit')
        if items.setdefault(i,row['Item']) != row['Item']:
            raise ValueError('Conflicting item metadata')
        key = (a,i,e,y)
        if key in seen:
            raise ValueError('Repeated annual price key')
        seen.add(key)
        price = [a,i,y,value,row['Flag'],row['Unit'],row.get('Note',''),e]
        series = (a,i,e)
        if y >= FIRST:
            prices.append(price)
            recent_series.add(series)
            c['annual_cereal'][e] += 1
            c['recent_cereal'][e] += 1
        else:
            older[series].append(price)
    # A worldwide fallback rule: preserve older series when the recent window has none.
    for series, history in older.items():
        if series not in recent_series:
            prices.extend(history)
            a,i,e = series
            coverage[a]['annual_cereal'][e] += len(history)
            coverage[a]['historical_cereal'][e] += len(history)
    if not total or not prices:
        raise ValueError('No observations')
    if len(prices) > 25000:
        raise ValueError('Public subset exceeds browser limit')
    for c in coverage.values():
        c['items'] = len(c['items'])
        for k in ('elements','years','annual_cereal','recent_cereal','historical_cereal'):
            c[k] = dict(c[k])
    return {'schema':2,'areas':areas,'items':items,'coverage':coverage,
            'observations':sorted(prices,key=lambda r:(r[0],r[1],r[7],r[2])),
            'source_records_examined':total,'header':header}


def build(path, baseline, retrieved):
    digest = fingerprint(path)
    if digest != baseline['archive_sha256']:
        raise ValueError('Archive does not match baseline')
    with zipfile.ZipFile(path) as z:
        members = [m for m in z.infolist() if not m.is_dir() and m.filename.rsplit('/',1)[-1] == MEMBER]
        if len(members) != 1 or members[0].file_size > MAX_BYTES:
            raise ValueError('Unexpected archive member')
        with z.open(members[0]) as raw, io.TextIOWrapper(raw,encoding=baseline['encoding'],newline='') as handle:
            result = extract(handle)
    if result['source_records_examined'] != baseline['records'] or len(result['areas']) != baseline['distinct_area_codes'] or fingerprint(path) != digest:
        raise ValueError('Baseline totals do not reconcile')
    result['source'] = {
        'provider':'FAO','database':'FAOSTAT: Agricultural Producer Prices (PP)',
        'catalogue_revision':baseline['provenance']['catalogue_revision'],
        'retrieved_utc':retrieved,'archive_sha256':digest,
        'source_url':baseline['provenance']['source_url'],
        'terms_url':baseline['provenance']['terms_url'],
        'license':'CC BY 4.0 subject to FAO database terms and third-party exceptions',
        'selection':'All source areas; annual wheat, rice and maize price elements 5530, 5531 and 5532, 2015–2024, plus 1991–2014 records for each area/item/element series with no recent record. No imputation or conversion.',
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory() as d:
        path = args.archive
        if path is None:
            raw,_ = get(URL,MAX_DOWNLOAD)
            path = Path(d)/'source.zip'
            path.write_bytes(raw)
        result = build(path,baseline,dt.datetime.now(dt.timezone.utc).isoformat())
    out = Path('pilot-output/global-coverage.json')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    # One compact line per area; publication must reconcile every row.
    meta = {k:v for k,v in result.items() if k not in ('coverage','observations','areas')}
    print('GLOBAL_META '+json.dumps(meta,ensure_ascii=True,separators=(',',':')))
    grouped = defaultdict(list)
    for row in result['observations']:
        grouped[row[0]].append(row[1:])
    for a, area in sorted(result['areas'].items()):
        print('GLOBAL_AREA '+json.dumps([a,area,result['coverage'][a],grouped[a]],ensure_ascii=True,separators=(',',':')))
    print('GLOBAL_COUNT '+str(len(result['observations'])))


if __name__ == '__main__':
    main()
