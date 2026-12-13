import datetime as dt
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from openharvest import CsvLimits, DataError, LimitError, audit, compare, kilograms, iso_date, read_csv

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


class ResourceAndProvenanceTests(unittest.TestCase):
    def test_exact_bytes_fingerprint_includes_bom_and_line_endings(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.csv', Path(d) / 'b.csv'
            original = b'\xef\xbb\xbfid;value\r\n001;hello\r\n'
            updated = b'id;value\n001;hello\n'
            a.write_bytes(original)
            b.write_bytes(updated)
            result = compare(a, b, 'id', ';')
            self.assertTrue(result['ok'])
            self.assertEqual(result['report_schema'], 'openharvest.compare.v2')
            self.assertEqual(result['inputs']['before']['sha256'], hashlib.sha256(original).hexdigest())
            self.assertEqual(result['inputs']['after']['sha256'], hashlib.sha256(updated).hexdigest())
            self.assertEqual(result['inputs']['before']['bytes'], len(original))
            self.assertEqual(result['inputs']['before']['delimiter'], ';')
            self.assertNotEqual(result['inputs']['before']['sha256'], result['inputs']['after']['sha256'])
            self.assertEqual(a.read_bytes(), original)
            self.assertEqual(b.read_bytes(), updated)

    def test_audit_fingerprint_and_limits(self):
        p = ROOT / 'examples/prices.csv'
        raw = p.read_bytes()
        limits = CsvLimits(max_bytes=len(raw), max_rows=6)
        result = audit(p, dt.date(2026, 12, 13), limits=limits)
        self.assertEqual(result['input']['sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result['input']['bytes'], len(raw))
        self.assertEqual(result['limits']['max_rows'], 6)
        self.assertEqual(result['normalized_count'] + result['excluded_count'], 6)
        with self.assertRaisesRegex(LimitError, 'max_bytes'):
            audit(p, dt.date(2026, 12, 13), limits=CsvLimits(max_bytes=len(raw)-1))
        with self.assertRaisesRegex(LimitError, 'max_rows'):
            audit(p, dt.date(2026, 12, 13), limits=CsvLimits(max_rows=5))

    def test_column_cell_and_row_limits(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'table.csv'
            p.write_text('id,value\n1,abcd\n2,efgh\n', encoding='utf-8')
            self.assertEqual(len(read_csv(p, limits=CsvLimits(max_rows=2))[1]), 2)
            for name, kwargs in [('max_rows', {'max_rows': 1}),
                                 ('max_columns', {'max_columns': 1}),
                                 ('max_cell_chars', {'max_cell_chars': 3})]:
                with self.subTest(name=name), self.assertRaisesRegex(LimitError, name):
                    read_csv(p, limits=CsvLimits(**kwargs))
            p.write_text('id,x\n1,abcdef\n', encoding='utf-8')
            with self.assertRaisesRegex(LimitError, 'max_cell_chars'):
                read_csv(p, limits=CsvLimits(max_cell_chars=3))

    def test_report_entry_budget_audit_and_compare(self):
        with self.assertRaisesRegex(LimitError, 'max_report_entries'):
            audit(ROOT / 'examples/prices.csv', dt.date(2026, 12, 13),
                  limits=CsvLimits(max_report_entries=6))
        with self.assertRaisesRegex(LimitError, 'max_report_entries'):
            compare(ROOT / 'examples/before.csv', ROOT / 'examples/after.csv',
                    'row_id', limits=CsvLimits(max_report_entries=5))
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.csv', Path(d) / 'b.csv'
            a.write_text('id,x\n1,a\n2,b\n', encoding='utf-8')
            b.write_text('id,x\n3,a\n4,b\n', encoding='utf-8')
            with self.assertRaisesRegex(LimitError, 'max_report_entries'):
                compare(a, b, 'id', limits=CsvLimits(max_report_entries=3))

    def test_output_byte_limit_and_cli_fails_without_partial_json(self):
        p = ROOT / 'examples/prices.csv'
        with self.assertRaisesRegex(LimitError, 'max_report_bytes'):
            audit(p, dt.date(2026, 12, 13), limits=CsvLimits(max_report_bytes=100))
        result = subprocess.run([sys.executable, str(ROOT / 'openharvest.py'),
                                 'audit', str(p), '--as-of', '2026-12-13',
                                 '--max-report-bytes', '100'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('max_report_bytes', result.stderr)

    def test_invalid_limits(self):
        for value in (0, -1, True, 1.5, '10'):
            with self.subTest(value=value), self.assertRaises(DataError):
                CsvLimits(max_rows=value)

    def test_unicode_report_byte_limit(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.csv', Path(d) / 'b.csv'
            a.write_text('id,x\n1,abc\n', encoding='utf-8')
            b.write_text('id,x\n1,' + chr(0x4e00) * 500 + '\n', encoding='utf-8')
            report = compare(a, b, 'id')
            self.assertEqual(report['changed_cells'][0]['after'], chr(0x4e00) * 500)
            with self.assertRaisesRegex(LimitError, 'max_report_bytes'):
                compare(a, b, 'id', limits=CsvLimits(max_report_bytes=1400))


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'registry.json'
        source = {'url': 'https://example.org/synthetic-codes',
                  'retrieved_on': '2026-12-13', 'sha256': '0' * 64,
                  'scope': 'Synthetic test fixture, not official'}
        self.manifest = {'schema': 'openharvest.code-registry.v1',
                         'countries': ['IND', 'KEN'], 'currencies': ['INR', 'KES'],
                         'country_source': source, 'currency_source': dict(source)}

    def load(self):
        from openharvest import load_code_registry
        raw = json.dumps(self.manifest).encode('utf-8')
        self.path.write_bytes(raw)
        return load_code_registry(self.path, hashlib.sha256(raw).hexdigest())

    def test_membership_is_optional_and_pinned(self):
        p = Path(self.tmp.name) / 'input.csv'
        p.write_text('country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\n'
                     'IND,m1,rice,2026-12-13,INR,100,kg,retail,observed,synthetic\n'
                     'ZZZ,m2,rice,2026-12-13,ABC,100,kg,retail,observed,synthetic\n', encoding='utf-8')
        registry = self.load()
        plain = audit(p, dt.date(2026, 12, 13))
        self.assertTrue(plain['ok'])
        self.assertEqual(plain['code_validation']['mode'], 'format-only')
        report = audit(p, dt.date(2026, 12, 13), registry=registry)
        self.assertFalse(report['ok'])
        self.assertEqual(report['normalized_count'], 1)
        self.assertEqual(report['excluded_count'], 1)
        self.assertEqual(report['measurement_schema'], 'explicit-mass-v1')
        self.assertEqual(report['code_validation']['registry']['sha256'],
                         hashlib.sha256(self.path.read_bytes()).hexdigest())
        self.assertEqual([f['code'] for f in report['findings']], ['code_not_in_registry'] * 2)
        self.assertEqual([f['field'] for f in report['findings']], ['country', 'currency'])

    def test_pin_mismatch_and_invalid_manifest(self):
        from openharvest import load_code_registry
        self.load()
        with self.assertRaisesRegex(DataError, 'SHA-256 mismatch'):
            load_code_registry(self.path, '1' * 64)
        self.manifest['countries'] = ['IND', 'IND']
        with self.assertRaisesRegex(DataError, 'unique uppercase'):
            self.load()
        self.manifest['countries'] = ['IND']
        self.manifest['country_source']['url'] = 'https://user:secret@example.org/'
        with self.assertRaisesRegex(DataError, 'public HTTPS'):
            self.load()

    def test_duplicate_json_key_rejected(self):
        from openharvest import load_code_registry
        raw = b'{"schema":"openharvest.code-registry.v1","schema":"duplicate"}'
        self.path.write_bytes(raw)
        with self.assertRaisesRegex(DataError, 'Duplicate JSON key'):
            load_code_registry(self.path, hashlib.sha256(raw).hexdigest())

    def test_cli_registry_arguments_required_together(self):
        p = ROOT / 'examples/prices.csv'
        result = subprocess.run([sys.executable, str(ROOT / 'openharvest.py'), 'audit',
                                 str(p), '--as-of', '2026-12-13',
                                 '--code-registry', str(self.path)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('Supply both', result.stderr)
