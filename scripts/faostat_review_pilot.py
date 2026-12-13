"""Follow-up review of the exact archive audited on 2026-12-13."""
import datetime as dt
import json
import tempfile
from pathlib import Path

from openharvest_faostat_review import review_zip
from scripts.faostat_pilot import URL, MAX_DOWNLOAD, get

ROOT = Path(__file__).resolve().parents[1]


def main():
    baseline = json.loads((ROOT / 'reports/faostat-2026-12-13.json').read_text(encoding='utf-8'))
    if baseline['provenance']['source_url'] != URL:
        raise ValueError('Unexpected baseline source URL')
    raw, modified = get(URL, MAX_DOWNLOAD)
    with tempfile.TemporaryDirectory() as d:
        archive = Path(d) / 'prices.zip'
        archive.write_bytes(raw)
        report = review_zip(archive, baseline['archive_sha256'], baseline['encoding'])
    expected = baseline['review_findings']['nonpositive_producer_price']
    if report['records'] != baseline['records'] or report['nonpositive_candidates'] != expected:
        raise ValueError('Follow-up counts do not reconcile with baseline')
    if report['price_records'] != sum(
            baseline['elements'][code] for code in ('5530', '5531', '5532')):
        raise ValueError('Price denominator does not reconcile with baseline')
    report['baseline_reconciled'] = True
    report['provenance'] = {
        'baseline': 'reports/faostat-2026-12-13.json',
        'source_url': URL,
        'provider': baseline['provenance']['provider'],
        'database': baseline['provenance']['database'],
        'catalogue_revision': baseline['provenance']['catalogue_revision'],
        'license': baseline['provenance']['license'],
        'terms_url': baseline['provenance']['terms_url'],
        'retrieved_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'archive_last_modified': modified,
    }
    output = Path('pilot-output')
    output.mkdir(exist_ok=True)
    (output / 'faostat-review-summary.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
