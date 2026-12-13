import csv
import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from openharvest_faostat import MEMBER
from openharvest_faostat_review import compare_counterparts, review_csv, review_zip

HEADER = ['Area Code', 'Item Code', 'Element Code', 'Year', 'Months Code',
          'Months', 'Unit', 'Value', 'Flag', 'Note']
BASE = ['001', '002', '5530', '2024', '7021',
        'Annual value', 'LCU', '0.00', 'A', 'synthetic']


def row(**changes):
    values = dict(zip(HEADER, BASE))
    values.update(changes)
    return [values[k] for k in HEADER]


def csv_text(rows):
    handle = io.StringIO(newline='')
    writer = csv.writer(handle)
    writer.writerow(HEADER)
    writer.writerows(rows)
    return handle.getvalue()


class ReviewTests(unittest.TestCase):
    def review(self, *rows, **kwargs):
        return review_csv(io.StringIO(csv_text(rows)), **kwargs)

    def test_zero_negative_and_positive_distinct(self):
        report = self.review(BASE, row(Value='-0.000'), row(Value='-1.25'),
                             row(Value='1'))
        self.assertEqual(report['sign_counts'], {'zero': 2, 'negative': 1})
        self.assertEqual(report['nonpositive_candidates'], 3)
        self.assertEqual(report['price_records'], 4)

    def test_other_elements_excluded(self):
        report = self.review(row(**{'Element Code': '5539', 'Value': '-1'}))
        self.assertEqual(report['price_records'], 0)
        self.assertEqual(report['nonpositive_candidates'], 0)

    def test_groups_do_not_merge_different_periods(self):
        report = self.review(BASE, row(**{'Element Code': '5532', 'Unit': 'USD'}),
                             row(**{'Year': '2025'}))
        self.assertEqual(report['candidate_groups_with_complete_area_item_period_key'], 2)
        self.assertEqual(report['candidate_groups_with_multiple_price_elements'], 1)
        self.assertEqual(report['nonpositive_candidates'], 3)

    def test_flag_denominators_and_counts(self):
        report = self.review(BASE, row(Value='-1', Flag='E'), row(Value='1', Flag='E'))
        self.assertEqual(report['price_records_by_flag'], {'A': 1, 'E': 2})
        self.assertEqual(report['candidate_signs_by_flag'], {'A': {'zero': 1}, 'E': {'negative': 1}})

    def test_nonfinite_values_are_not_candidates(self):
        report = self.review(row(Value='NaN'), row(Value='-Infinity'), row(Value=''))
        self.assertEqual(report['invalid_price_values'], 3)
        self.assertEqual(report['nonpositive_candidates'], 0)

    def test_details_are_local_opt_in(self):
        self.assertNotIn('local_candidate_records', self.review(BASE))
        report = self.review(row(Value='1'), BASE, include_records=True)
        detail = report['local_candidate_records'][0]
        self.assertEqual(detail['csv_record'], 3)
        self.assertEqual(detail['original'], dict(zip(HEADER, BASE)))

    def test_incomplete_group_not_counted(self):
        report = self.review(row(**{'Area Code': ''}))
        self.assertEqual(report['nonpositive_candidates'], 1)
        self.assertEqual(report['candidate_groups_with_complete_area_item_period_key'], 0)

    def test_reject_empty_and_over_limit(self):
        with self.assertRaises(ValueError):
            self.review()
        with self.assertRaises(ValueError):
            self.review(BASE, BASE, max_rows=1)

    def test_snapshot_match_required(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'data.zip'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr(MEMBER, csv_text([BASE]))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertTrue(review_zip(path, digest)['snapshot_match'])
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                review_zip(path, '0' * 64)

    def test_duplicate_members_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'data.zip'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr(MEMBER, csv_text([BASE]))
                archive.writestr('other/' + MEMBER, csv_text([BASE]))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):
                review_zip(path, digest)


class CounterpartTests(unittest.TestCase):
    KEY = ('001', '002', '2024', '7021')

    def compare(self, *rows, keys=None):
        return compare_counterparts(io.StringIO(csv_text(rows)), {self.KEY} if keys is None else keys)

    def test_positive_and_missing(self):
        result = self.compare(row(Value='12'))
        self.assertEqual(result['paired_status_counts'], {'LCU:positive|USD:missing': 1})

    def test_zero_and_negative(self):
        result = self.compare(BASE, row(**{'Element Code': '5532', 'Value': '-2'}))
        self.assertEqual(result['paired_status_counts'], {'LCU:zero|USD:negative': 1})

    def test_multiple_and_invalid(self):
        result = self.compare(BASE, row(Value='12'),
                              row(**{'Element Code': '5532', 'Value': 'NaN'}))
        self.assertEqual(result['paired_status_counts'], {'LCU:multiple|USD:invalid': 1})

    def test_other_period_not_matched(self):
        result = self.compare(row(Year='2025', Value='10'))
        self.assertEqual(result['paired_status_counts'], {'LCU:missing|USD:missing': 1})

    def test_collect_only_slc_candidate_keys(self):
        keys = set()
        review_csv(io.StringIO(csv_text([BASE, row(**{'Element Code': '5531'}),
                                        row(**{'Element Code': '5531', 'Value': '10', 'Year': '2025'})])),
                   slc_keys=keys)
        self.assertEqual(keys, {self.KEY})

    def test_zip_comparison_preserves_aggregate_only_output(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'data.zip'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr(MEMBER, csv_text([row(**{'Element Code': '5531'}),
                                                  row(Value='15')]))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = review_zip(path, digest)
            self.assertEqual(result['slc_candidate_context']['paired_status_counts'],
                             {'LCU:positive|USD:missing': 1})
            self.assertNotIn('local_candidate_records', result)
