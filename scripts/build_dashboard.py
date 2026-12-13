"""Regenerate the public dashboard payload from published aggregate reports."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'reports/faostat-2026-12-13.json'
REVIEW = ROOT / 'reports/faostat-counterparts-2026-12-13.json'
TARGET = ROOT / 'docs/dashboard-data.js'
PREFIX = 'window.OPENHARVEST_DATA = '
BASELINE_FIELDS = (
    'records', 'distinct_area_codes', 'distinct_item_codes', 'first_year',
    'last_year', 'elements', 'frequencies', 'archive_sha256',
)
REVIEW_FIELDS = (
    'price_records', 'price_records_by_element', 'nonpositive_candidates',
    'sign_counts', 'candidate_signs_by_element', 'candidate_signs_by_flag',
    'candidates_by_year', 'candidate_area_code_count', 'candidate_item_code_count',
    'slc_candidate_context', 'snapshot_match', 'baseline_reconciled',
)


def build_data(baseline, review):
    if (baseline['archive_sha256'] != review['archive_sha256']
            or baseline['records'] != review['records']
            or not review['snapshot_match'] or not review['baseline_reconciled']):
        raise ValueError('Baseline and counterpart snapshot do not match')
    if sum(baseline['elements'].values()) != baseline['records']:
        raise ValueError('Baseline elements do not reconcile')
    if sum(review['price_records_by_element'].values()) != review['price_records']:
        raise ValueError('Price elements do not reconcile')
    for key in ('sign_counts', 'candidates_by_year'):
        if sum(review[key].values()) != review['nonpositive_candidates']:
            raise ValueError('Candidate counts do not reconcile: ' + key)
    context = review['slc_candidate_context']
    if sum(context['paired_status_counts'].values()) != context['unique_complete_slc_candidate_keys']:
        raise ValueError('Counterpart counts do not reconcile')
    if 'local_candidate_records' in review:
        raise ValueError('Private record-level output cannot be used for the public site')
    return {
        'baseline': {key: baseline[key] for key in BASELINE_FIELDS},
        'review': {key: review[key] for key in REVIEW_FIELDS},
        'provenance': {
            'catalogue_revision': baseline['provenance']['catalogue_revision'],
            'retrieved_utc': review['provenance']['retrieved_utc'],
        },
    }


def source_data():
    return build_data(json.loads(BASELINE.read_text(encoding='utf-8')),
                      json.loads(REVIEW.read_text(encoding='utf-8')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = source_data()
    if args.check:
        text = TARGET.read_text(encoding='utf-8')
        if not text.startswith(PREFIX) or not text.rstrip().endswith(';'):
            raise SystemExit('Dashboard data wrapper is invalid')
        if json.loads(text[len(PREFIX):].rstrip()[:-1]) != data:
            raise SystemExit('Dashboard data is stale; regenerate it')
    else:
        TARGET.write_text(PREFIX + json.dumps(data, ensure_ascii=True, indent=2) + ';\n',
                          encoding='utf-8')


if __name__ == '__main__':
    main()
