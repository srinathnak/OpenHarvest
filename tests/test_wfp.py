import csv
import datetime as dt
import tempfile
import unittest
from pathlib import Path

from openharvest import CsvLimits, DataError, LimitError
from openharvest_wfp import audit_wfp

HEADER = ['date','market_id','commodity_id','unit','priceflag','pricetype','currency','price','countryiso3']
BASE = ['2026-10-15','001','002','90 KG','actual','Wholesale','KES','4500','KEN']


class WfpTests(unittest.TestCase):
    def report(self, rows, summary_only=False, **kwargs):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'sample.csv'
            with path.open('w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(HEADER)
                writer.writerows(rows)
            return audit_wfp(path, 'KEN', 'synthetic-test', dt.date(2026,12,13),
                             60, summary_only, **kwargs)

    def test_hxl_and_weight(self):
        row = ['#date','#market+code','#item+code','#item+unit','#item+price+flag',
               '#item+price+type','#currency','#value','#country+code']
        report = self.report([row, BASE])
        self.assertTrue(report['ok'])
        self.assertTrue(report['hxl_metadata_row_skipped'])
        self.assertEqual(report['input_records'], 1)
        self.assertEqual(report['audit']['normalized'][0]['source_record'], 3)
        self.assertEqual(report['audit']['normalized'][0]['price_per_kg'], '50')
        self.assertEqual(report['source_records'][0]['original']['market_id'], '001')

    def test_summary_does_not_include_original_records(self):
        report = self.report([BASE], True)
        self.assertNotIn('source_records', report)
        self.assertNotIn('audit', report)
        self.assertEqual(report['normalized_count'], 1)

    def test_country_mismatch(self):
        row = BASE[:-1] + ['BRA']
        report = self.report([row])
        self.assertFalse(report['ok'])
        self.assertEqual(report['mapping_rejections_by_code'], {'country_mismatch': 1})

    def test_unknown_unit_is_not_converted(self):
        row = list(BASE)
        row[3] = 'L'
        report = self.report([row])
        self.assertFalse(report['ok'])
        self.assertEqual(report['normalized_count'], 0)
        self.assertEqual(report['audit_counts'], {'error': 1, 'warning': 0})
        self.assertEqual(report['audit_findings_by_code'], {'unconvertible_unit': 1})
        self.assertFalse(report['audit']['normalization_complete'])
        self.assertEqual(report['source_records'][0]['original']['unit'], 'L')

    def test_estimated_flag_distinct(self):
        row = list(BASE)
        row[4] = 'estimated'
        report = self.report([row])
        self.assertEqual(report['audit']['normalized'][0]['price_flag'], 'estimated')

    def test_unknown_flag_rejected(self):
        row = list(BASE)
        row[4] = 'unknown'
        self.assertFalse(self.report([row])['ok'])

    def test_empty(self):
        with self.assertRaises(DataError):
            self.report([])

    def test_duplicate_related_source_ordinals(self):
        skipped = list(BASE)
        skipped[-1] = 'BRA'
        conflict = list(BASE)
        conflict[7] = '4600'
        report = self.report([skipped, BASE, conflict])
        self.assertFalse(report['ok'])
        self.assertEqual(report['normalized_count'], 0)
        findings = report['audit']['findings']
        self.assertEqual([f['source_record'] for f in findings], [3, 4])
        self.assertEqual([f['related_source_record'] for f in findings], [4, 3])
        self.assertNotEqual(report['input_sha256'], report['audit']['input']['sha256'])


    def test_source_and_outer_report_limits(self):
        report = self.report([BASE], limits=CsvLimits(max_rows=1))
        self.assertEqual(report['input']['sha256'], report['input_sha256'])
        self.assertEqual(report['limits']['max_rows'], 1)
        for name, limits in [
            ('max_bytes', CsvLimits(max_bytes=10)),
            ('max_rows', CsvLimits(max_rows=1)),
            ('max_columns', CsvLimits(max_columns=5)),
            ('max_cell_chars', CsvLimits(max_cell_chars=4)),
            ('max_report_entries', CsvLimits(max_report_entries=1)),
            ('max_report_bytes', CsvLimits(max_report_bytes=100)),
        ]:
            rows = [BASE, BASE] if name == 'max_rows' else [BASE]
            with self.subTest(name=name), self.assertRaisesRegex(LimitError, name):
                self.report(rows, limits=limits)
        with self.assertRaisesRegex(LimitError, 'max_report_entries'):
            self.report([BASE], True, limits=CsvLimits(max_report_entries=1))
