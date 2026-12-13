import datetime as dt
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from openharvest import DataError, audit, compare, kilograms, iso_date

ROOT = Path(__file__).resolve().parents[1]


class IntegrityTests(unittest.TestCase):
    def test_exact_changes(self):
        report = compare(ROOT/'examples/before.csv', ROOT/'examples/after.csv', 'row_id')
        self.assertFalse(report['ok'])
        self.assertEqual(len(report['changed_cells']), 6)
        self.assertEqual(report['added_keys'], [])

    def test_identical(self):
        file = ROOT/'examples/before.csv'
        self.assertTrue(compare(file, file, 'row_id')['ok'])

    def test_duplicate_key(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d)/'rows.csv'
            file.write_text('id,val\n1,a\n1,b\n')
            with self.assertRaises(DataError):
                compare(file, file, 'id')

    def test_changed_key_not_guessed(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/'a.csv', Path(d)/'b.csv'
            a.write_text('id,val\n001,abc\n')
            b.write_text('id,val\n1,abc\n')
            result = compare(a,b,'id')
            self.assertEqual(result['removed_keys'], ['001'])
            self.assertEqual(result['added_keys'], ['1'])

    def test_utf8_and_semicolon(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d)/'a.csv', Path(d)/'b.csv'
            a.write_text('id;crop\n1;\u0c2c\u0c3f\u0c2f\u0c4d\u0c2f\u0c02\n', encoding='utf-8')
            b.write_text(a.read_text(encoding='utf-8'), encoding='utf-8')
            self.assertTrue(compare(a,b,'id',';')['ok'])

    def test_invalid_rows(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'bad.csv'
            p.write_text('id,val\n1\n')
            with self.assertRaises(DataError):
                compare(p,p,'id')


class AgricultureTests(unittest.TestCase):
    def test_weight_units(self):
        self.assertEqual(kilograms('100 kg'), Decimal('100'))
        self.assertEqual(kilograms('lb'), Decimal('0.45359237'))
        self.assertIsNone(kilograms('bushel'))
        self.assertIsNone(kilograms('0 kg'))

    def test_audit_demo(self):
        report = audit(ROOT/'examples/prices.csv', dt.date(2026,12,13))
        self.assertEqual(report['counts'], {'error': 2, 'warning': 1})
        self.assertEqual(len(report['normalized']), 4)
        self.assertEqual(report['normalized'][0]['price_per_kg'], '24')
        self.assertEqual(report['normalized'][0]['currency'], 'INR')
        self.assertFalse(report['ok'])

    def test_invalid_date(self):
        for value in ('12/13/2026', '2026-02-30', '20261213'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                iso_date(value)

    def test_forecast_separate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'p.csv'
            p.write_text('country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\nKEN,k1,maize,2027-01-01,KES,10,kg,retail,forecast,demo\n')
            self.assertTrue(audit(p, dt.date(2026,12,13))['ok'])
            p.write_text(p.read_text().replace('forecast','observed'))
            self.assertFalse(audit(p, dt.date(2026,12,13))['ok'])


    def test_duplicate_group_excludes_first_and_later_rows(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'prices.csv'
            header = 'country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\n'
            rows = ['KEN,k1,maize,2026-12-12,KES,2400,100 kg,wholesale,observed,demo\n',
                    'KEN,k2,maize,2026-12-12,KES,1800,100 kg,wholesale,observed,demo\n',
                    'KEN,k1,maize,2026-12-12,KES,2500,100 kg,wholesale,observed,demo\n',
                    'KEN,k1,maize,2026-12-12,KES,2400,100 kg,wholesale,observed,demo\n']
            text = header + ''.join(rows)
            p.write_text(text, encoding='utf-8')
            report = audit(p, dt.date(2026, 12, 13))
            self.assertFalse(report['ok'])
            self.assertFalse(report['normalization_complete'])
            self.assertEqual(report['report_schema'], 'openharvest.audit.v2')
            self.assertEqual(report['identity_schema'], 'canonical-observation-v1')
            self.assertEqual(report['normalized_count'], 1)
            self.assertEqual(report['excluded_count'], 3)
            self.assertEqual(report['normalized'][0]['record'], 3)
            self.assertEqual(report['counts'], {'error': 3, 'warning': 0})
            self.assertEqual([x['record'] for x in report['findings']], [2, 4, 5])
            self.assertEqual(report['findings'][0]['related_record'], 4)
            self.assertEqual(report['findings'][0]['related_price'], '2500')
            self.assertEqual(report['findings'][1]['related_record'], 2)
            self.assertEqual(p.read_text(encoding='utf-8'), text)

    def test_units_cannot_silently_reduce_normalized_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'prices.csv'
            header = 'country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\n'
            rows = [f'KEN,k{i},maize,2026-12-12,KES,100,{unit},wholesale,observed,demo\n'
                    for i, unit in enumerate(('50 kg', 'bushel', '0 kg', '-2 kg'))]
            p.write_text(header + ''.join(rows), encoding='utf-8')
            report = audit(p, dt.date(2026, 12, 13))
            self.assertFalse(report['ok'])
            self.assertFalse(report['normalization_complete'])
            self.assertEqual(report['normalized_count'], 1)
            self.assertEqual(report['excluded_count'], 3)
            self.assertEqual(report['normalized'][0]['price_per_kg'], '2')
            self.assertEqual([x['code'] for x in report['findings']],
                             ['unconvertible_unit', 'invalid_unit_quantity', 'invalid_unit_quantity'])
            self.assertTrue(all(x['severity'] == 'error' for x in report['findings']))

    def test_complete_normalization_can_have_freshness_warning(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'prices.csv'
            p.write_text('country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\n'
                         'KEN,k1,maize,2026-01-01,KES,100,50 kg,wholesale,observed,demo\n')
            report = audit(p, dt.date(2026, 12, 13))
            self.assertTrue(report['ok'])
            self.assertTrue(report['normalization_complete'])
            self.assertEqual(report['counts'], {'error': 0, 'warning': 1})
            self.assertEqual(report['normalized_count'], 1)
            self.assertEqual(report['excluded_count'], 0)
