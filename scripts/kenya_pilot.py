"""One bounded download of WFP Kenya data; publish only aggregate audit results."""
import datetime as dt
import json
import tempfile
import urllib.request
from pathlib import Path

from openharvest_wfp import audit_wfp

PACKAGE_ID = 'e0d3fba6-f9a2-45d7-b949-140c455197ff'
RESOURCE_ID = '517ee1bf-2437-4f8c-aa1b-cb9925b9d437'
METADATA_URL = 'https://data.humdata.org/api/3/action/package_show?id=' + PACKAGE_ID
DATA_URL = ('https://data.humdata.org/dataset/' + PACKAGE_ID + '/resource/' +
            RESOURCE_ID + '/download/wfp_food_prices_ken.csv')


def download(url, limit):
    req = urllib.request.Request(url, headers={'User-Agent': 'OpenHarvest research pilot/0.0.3'})
    with urllib.request.urlopen(req, timeout=40) as res:
        content = res.read(limit + 1)
    if len(content) > limit:
        raise ValueError('Download exceeds pilot size limit')
    return content


def main():
    metadata = json.loads(download(METADATA_URL, 2_000_000))
    if not metadata.get('success'):
        raise ValueError('HDX metadata lookup failed')
    dataset = metadata['result']
    if dataset.get('id') != PACKAGE_ID or dataset.get('private'):
        raise ValueError('Unexpected or nonpublic dataset')
    license_id = dataset.get('license_id', '')
    if license_id not in ('cc-by-igo', 'cc-by-3.0-igo', 'cc-by', 'cc-by-4.0'):
        raise ValueError('Dataset license needs manual review: ' + str(license_id))
    if not any(r.get('id') == RESOURCE_ID for r in dataset.get('resources', [])):
        raise ValueError('Pilot resource no longer exists; review dataset manually')
    raw = download(DATA_URL, 20_000_000)
    now = dt.datetime.now(dt.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'kenya.csv'
        path.write_bytes(raw)
        # A historical dataset contains old observations by design.
        # Use a large threshold here, not a market freshness alert.
        report = audit_wfp(path, 'KEN', RESOURCE_ID, now.date(),
                           stale_days=3650000, summary_only=True)
    report['provenance'] = {
        'provider': 'World Food Programme (WFP), via HDX',
        'dataset_id': PACKAGE_ID, 'resource_id': RESOURCE_ID,
        'dataset_title': dataset.get('title'), 'license_id': license_id,
        'license_title': dataset.get('license_title'),
        'source_url': DATA_URL, 'metadata_url': METADATA_URL,
        'retrieved_utc': now.isoformat(), 'bytes': len(raw),
        'scope': 'Entire bounded country CSV; historical audit, not live prices',
    }
    output = Path('pilot-output')
    output.mkdir(exist_ok=True)
    (output/'kenya-summary.json').write_text(json.dumps(report, indent=2) + '\n',
                                            encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
