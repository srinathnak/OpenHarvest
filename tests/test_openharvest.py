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
        self.assertEqual(report['counts'], {'error': 1, 'warning': 2})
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
