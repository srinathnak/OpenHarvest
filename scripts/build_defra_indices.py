"""Fetch and validate a dated UK Defra agricultural price index release."""
import csv
import datetime as dt
import hashlib
import io
import json
import re
import urllib.request
from decimal import Decimal
from pathlib import Path

URL = 'https://assets.publishing.service.gov.uk/media/6b06dca6c29db7468056c008/API_20261126.csv'
PAGE = 'https://www.gov.uk/government/statistics/agricultural-price-indices'
LIMIT = 2_000_000
START, END = '2024-01-01', '2026-09-01'
SERIES = {
    ('output','wheat'), ('output','barley'), ('output','oats'),
    ('output','potatoes'), ('output','all_agricultural_outputs'),
    ('input','all_agricultural_inputs')
}

def extract(raw):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames) or set(reader.fieldnames) != {'type','category','date','index'}:
        raise ValueError('Unexpected Defra CSV header')
    rows, seen = [], set()
    total, blanks = 0, 0
    for r in reader:
        total += 1
        if total > 100000 or None in r or None in r.values():
            raise ValueError('Unexpected record width or row count')
        if (r['type'],r['category']) not in SERIES:
            continue
        date = r['date']
        if not re.fullmatch(r'\d{4}-\d{2}-01',date):
            raise ValueError('Unexpected selected month format')
        dt.date.fromisoformat(date)
        if not START <= date <= END:
            continue
        key = (r['type'],r['category'],date)
        if key in seen:
            raise ValueError('Duplicate selected monthly key')
        seen.add(key)
        value = r['index']
        if value.strip() in ('','NA'):
            blanks += 1
            continue
        if not re.fullmatch(r'\d+(?:\.\d+)?',value) or not 0 < Decimal(value) <= 100000:
            raise ValueError('Unexpected selected index')
        rows.append([*key,value])
    if not rows or {tuple(r[:2]) for r in rows} != SERIES or max(r[2] for r in rows) != END:
        raise ValueError('Selected coverage does not match expected dated release')
    return {'schema':1,'source':{'provider':'Department for Environment, Food & Rural Affairs (Defra)','title':'Agricultural Price Index (2020 = 100)','release':'2026-11-26','source_url':URL,'publication_url':PAGE,'license':'Open Government Licence v3.0','license_url':'https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/','archive_sha256':hashlib.sha256(raw).hexdigest(),'retrieved_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'selection':'Six monthly series, January 2024 to September 2026; missing values not imputed.'},'records_examined':total,'blank_selected_records':blanks,'rows':sorted(rows)}

def main():
    request = urllib.request.Request(URL, headers={'User-Agent':'OpenHarvest/1.0 public data research'})
    with urllib.request.urlopen(request,timeout=60) as response:
        raw = response.read(LIMIT+1)
    if len(raw)>LIMIT:
        raise ValueError('Download exceeds size limit')
    result = extract(raw)
    out = Path('pilot-output/uk-defra.json')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('DEFRA_META '+json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=True))
    for r in result['rows']:
        print('DEFRA_ROW '+json.dumps(r,separators=(',',':')))
    print('DEFRA_COUNT '+str(len(result['rows'])))

if __name__ == '__main__':
    main()
