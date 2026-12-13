"""Download an official public FAOSTAT producer-price archive once and audit it."""
import datetime as dt
import json
import hashlib
import tempfile
import urllib.request
from pathlib import Path
from openharvest_faostat import audit_zip

URL = 'https://bulks-faostat.fao.org/production/Prices_E_All_Data_(Normalized).zip'
CATALOG = 'https://bulks-faostat.fao.org/production/datasets_E.json'
MAX_DOWNLOAD = 30_000_000
METADATA = 'https://data.fao.org/catalog/dataset/47c17894-8ca1-4bd0-ba4d-6078e919e9b1'
TERMS = 'https://www.fao.org/contact-us/terms/db-terms-of-use/'


def get(url, limit):
    request = urllib.request.Request(url, headers={'User-Agent': 'OpenHarvest data-quality research pilot/0.0.5'})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(limit + 1)
        modified = response.headers.get('Last-Modified')
    if len(data) > limit:
        raise ValueError('Download exceeds pilot limit')
    return data, modified


def producer_entry(catalog):
    """Accept the official Datasets.Dataset wrapper or a flat list."""
    entries = catalog
    if isinstance(entries, dict):
        entries = entries.get('Datasets')
    if isinstance(entries, dict):
        entries = entries.get('Dataset')
    if not isinstance(entries, list):
        raise ValueError('Unexpected FAOSTAT catalogue format')
    matches = [entry for entry in entries if isinstance(entry, dict)
               and entry.get('DatasetCode') == 'PP']
    if len(matches) != 1:
        raise ValueError('Expected exactly one Producer Prices catalogue entry')
    entry = matches[0]
    if not entry.get('DateUpdate'):
        raise ValueError('Producer Prices catalogue revision not found')
    if entry.get('FileLocation') != URL:
        raise ValueError('Unexpected Producer Prices download URL; manual review needed')
    rows = entry.get('FileRows')
    if type(rows) is not int or rows < 1:
        raise ValueError('Invalid Producer Prices catalogue row count')
    return entry


def main():
    catalog_bytes, catalog_modified = get(CATALOG, 5_000_000)
    entry = producer_entry(json.loads(catalog_bytes))
    revision = str(entry['DateUpdate'])
    raw, modified = get(URL, MAX_DOWNLOAD)
    now = dt.datetime.now(dt.timezone.utc)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)/'prices.zip'
        path.write_bytes(raw)
        try:
            report = audit_zip(path, as_of_year=now.year)
        except UnicodeDecodeError:
            # FAOSTAT bulk files may use legacy encodings; record the fallback.
            report = audit_zip(path, encoding='latin-1', as_of_year=now.year)
    report['provenance'] = {
        'provider': 'Food and Agriculture Organization of the United Nations (FAO)',
        'database': 'FAOSTAT: Agricultural Producer Prices',
        'dataset_code': 'PP', 'catalogue_revision': revision,
        'catalogue_sha256': hashlib.sha256(catalog_bytes).hexdigest(),
        'catalogue_last_modified': catalog_modified,
        'catalogue_reported_rows': entry['FileRows'],
        'catalogue_row_count_matches_archive': report['records'] == entry['FileRows'],
        'archive_last_modified': modified, 'retrieved_utc': now.isoformat(),
        'source_url': URL, 'catalogue_url': CATALOG, 'metadata_url': METADATA,
        'license': 'CC BY 4.0, subject to FAO database terms and third-party exceptions',
        'terms_url': TERMS,
        'scope': 'Research-only aggregate audit of published historical observations',
    }
    output = Path('pilot-output')
    output.mkdir(exist_ok=True)
    (output/'faostat-summary.json').write_text(json.dumps(report, indent=2) + '\n',
                                               encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
