import csv
import datetime as dt
import hashlib
import tempfile
import unittest
from pathlib import Path

from openharvest import CsvLimits, DataError, LimitError
from openharvest_hapi import HAPI_FIELDS, audit_hapi


class HapiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'sample.csv'
        self.base = dict(zip(HAPI_FIELDS, (
            'KEN', '0001', '002', '2026-10-01', '2026-10-31', 'KES',
            '4500.00', '90 KG', 'Wholesale', 'actual', 'synthetic-resource',
        )))

    def report(self, *rows, **kwargs):
        with self.path.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=HAPI_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return audit_hapi(self.path, dt.date(2026, 12, 13), **kwargs)

    def test_exact_source_and_conversion(self):
        report = self.report(self.base)
        self.assertTrue(report['ok'])
        self.assertEqual(report['source_records'][0]['original'], self.base)
        self.assertEqual(report['input_sha256'], hashlib.sha256(self.path.read_bytes()).hexdigest())
        normalized = report['audit']['normalized'][0]
        self.assertEqual(normalized['price_per_kg'], '50.00')
        self.assertEqual(normalized['original']['market_id'], '0001')
        self.assertEqual(normalized['original']['date'], '2026-10-31')

    def test_flags_remain_distinct(self):
        rows = [dict(self.base, price_flag=f) for f in ('actual', 'aggregate', 'actual,aggregate')]
        report = self.report(*rows)
        self.assertEqual([n['price_flag'] for n in report['audit']['normalized']],
                         ['observed', 'aggregate', 'mixed_actual_aggregate'])

    def test_unknown_flag_and_source_record_mapping(self):
        report = self.report(dict(self.base, price_flag='unknown'), self.base)
        self.assertFalse(report['ok'])
        self.assertEqual(report['rejected_records'][0]['source_record'], 2)
        self.assertEqual(report['audit']['normalized'][0]['source_record'], 3)

    def test_bad_period(self):
        report = self.report(dict(self.base, reference_period_start='2026-11-01'))
        self.assertEqual(report['mapped_records'], 0)
        self.assertIn('reversed_reference_period', report['rejected_records'][0]['reasons'])

    def test_unsupported_unit_is_not_guessed(self):
        report = self.report(dict(self.base, unit='BAG'))
        self.assertFalse(report['ok'])
        self.assertFalse(report['audit']['normalization_complete'])
        self.assertEqual(report['audit']['excluded_count'], 1)
        self.assertEqual(report['audit']['normalized'], [])
        self.assertEqual(report['audit']['findings'][0]['code'], 'unconvertible_unit')
        self.assertEqual(report['audit']['findings'][0]['severity'], 'error')
        self.assertEqual(report['source_records'][0]['original']['unit'], 'BAG')

    def test_missing_resource(self):
        report = self.report(dict(self.base, resource_hdx_id=''))
        self.assertFalse(report['ok'])

    def test_empty_input(self):
        with self.assertRaises(DataError):
            self.report()

    def test_duplicate_related_source_ordinals(self):
        report = self.report(dict(self.base, price_flag='unknown'),
                             self.base, dict(self.base, price='4600'))
        self.assertFalse(report['ok'])
        self.assertEqual(report['audit']['normalized'], [])
        findings = report['audit']['findings']
        self.assertEqual([f['source_record'] for f in findings], [3, 4])
        self.assertEqual([f['related_source_record'] for f in findings], [4, 3])
        self.assertNotEqual(report['input_sha256'], report['audit']['input']['sha256'])


    def test_source_and_outer_report_limits(self):
        report = self.report(self.base, limits=CsvLimits(max_rows=1))
        self.assertEqual(report['input']['sha256'], report['input_sha256'])
        self.assertEqual(report['input']['bytes'], len(self.path.read_bytes()))
        self.assertEqual(report['limits']['max_rows'], 1)
        for name, limits in [
            ('max_bytes', CsvLimits(max_bytes=10)),
            ('max_rows', CsvLimits(max_rows=1)),
            ('max_columns', CsvLimits(max_columns=5)),
            ('max_cell_chars', CsvLimits(max_cell_chars=4)),
            ('max_report_entries', CsvLimits(max_report_entries=1)),
            ('max_report_bytes', CsvLimits(max_report_bytes=100)),
        ]:
            rows = (self.base, self.base) if name == 'max_rows' else (self.base,)
            with self.subTest(name=name), self.assertRaisesRegex(LimitError, name):
                self.report(*rows, limits=limits)
