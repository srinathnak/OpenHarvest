import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openharvest import CsvLimits, DataError, LimitError, compare, compare_disk

ROOT = Path(__file__).resolve().parents[1]


class DiskCompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.scratch = self.root / 'scratch'
        self.scratch.mkdir()
        self.before = self.root / 'before.csv'
        self.after = self.root / 'after.csv'

    def write(self, path, header, rows, delimiter=','):
        with path.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle, delimiter=delimiter)
            writer.writerow(header)
            writer.writerows(rows)

    def check_parity(self, delimiter=','):
        limits = CsvLimits()
        a = compare(self.before, self.after, 'id', delimiter, limits=limits)
        b = compare_disk(self.before, self.after, 'id', delimiter,
                         limits=limits, scratch_dir=self.scratch)
        self.assertEqual(b.pop('engine'), 'sqlite-disk-v1')
        self.assertEqual(b.pop('max_db_bytes'), 1024 * 1024 * 1024)
        self.assertEqual(a, b)
        self.assertEqual(list(self.scratch.iterdir()), [])
        return b

    def test_unicode_lexical_order_and_reordered_columns(self):
        rows = [('001', '1.00', 'old'), ('1', '1', 'a'), ('002', '002', 'b'),
                ('\u00e9', 'line\nbreak', 'c'), ('e\u0301', 'x', 'd'),
                ('\u4e00', '0', 'e'), ('\U0001f331', 'yes', 'f')]
        self.write(self.before, ['id', 'price', 'old_field'], rows, ';')
        changed = [(v + '!', k, 'n') for k, v, _ in reversed(rows) if k != '1']
        changed.append(('007', 'new', 'n'))
        self.write(self.after, ['price', 'id', 'new_field'], changed, ';')
        raw_before, raw_after = self.before.read_bytes(), self.after.read_bytes()
        result = self.check_parity(';')
        self.assertEqual(result['removed_keys'], ['1'])
        self.assertEqual(result['added_keys'], ['new'])
        self.assertEqual(result['removed_columns'], ['old_field'])
        self.assertEqual(result['added_columns'], ['new_field'])
        self.assertEqual([e['key'] for e in result['changed_cells']],
                         sorted(k for k, _, _ in rows if k != '1'))
        self.assertEqual(self.before.read_bytes(), raw_before)
        self.assertEqual(self.after.read_bytes(), raw_after)
        self.assertEqual(result['inputs']['before']['sha256'], hashlib.sha256(raw_before).hexdigest())

    def test_identical_decoded_records_different_raw_hash(self):
        self.before.write_bytes(b'\xef\xbb\xbfid,x\r\n001,10\r\n')
        self.after.write_bytes(b'x,id\n10,001\n')
        result = self.check_parity()
        self.assertTrue(result['ok'])
        self.assertNotEqual(result['inputs']['before']['sha256'], result['inputs']['after']['sha256'])

    def test_header_only_inputs(self):
        self.write(self.before, ['id', 'x'], [])
        self.write(self.after, ['id', 'x'], [])
        self.assertTrue(self.check_parity()['ok'])

    def test_malformed_and_duplicate_keys_fail_with_cleanup(self):
        self.before.write_text('id,x\n001,a\n', encoding='utf-8')
        for text, error in [('id,x\n001,a\n002,b\n001,c\n', DataError),
                            ('id,x\n ,a\n', DataError),
                            ('id,x\n001\n', DataError),
                            ('id,x\n001,"bad\n', csv.Error),
                            ('x,x\n1,2\n', DataError),
                            ('other,x\n1,2\n', DataError)]:
            self.after.write_text(text, encoding='utf-8')
            with self.subTest(text=text), self.assertRaises(error):
                compare_disk(self.before, self.after, 'id', scratch_dir=self.scratch)
            self.assertEqual(list(self.scratch.iterdir()), [])

    def test_limits_fail_closed_and_cleanup(self):
        self.before.write_text('id,x\n1,abcdef\n2,ghijk\n', encoding='utf-8')
        self.after.write_text('id,x\n1,zzzzzz\n2,yyyyy\n', encoding='utf-8')
        for name, limits in [('max_bytes', CsvLimits(max_bytes=5)),
                             ('max_rows', CsvLimits(max_rows=1)),
                             ('max_columns', CsvLimits(max_columns=1)),
                             ('max_cell_chars', CsvLimits(max_cell_chars=4)),
                             ('max_report_entries', CsvLimits(max_report_entries=1)),
                             ('max_report_bytes', CsvLimits(max_report_bytes=20))]:
            with self.subTest(name=name), self.assertRaisesRegex(LimitError, name):
                compare_disk(self.before, self.after, 'id', limits=limits, scratch_dir=self.scratch)
            self.assertEqual(list(self.scratch.iterdir()), [])
        with self.assertRaisesRegex(LimitError, 'max_db_bytes'):
            compare_disk(self.before, self.after, 'id', max_db_bytes=4096,
                         scratch_dir=self.scratch)
        self.assertEqual(list(self.scratch.iterdir()), [])

    def test_larger_than_default_memory_row_limit(self):
        self.write(self.before, ['id', 'price'], ((f'{i:06}', '1.00') for i in range(55001)))
        self.write(self.after, ['price', 'id'],
                   (('2.00' if i == 12345 else '1.00', f'{i:06}') for i in reversed(range(55001))))
        with self.assertRaisesRegex(LimitError, 'max_rows'):
            compare(self.before, self.after, 'id')
        report = compare_disk(self.before, self.after, 'id', scratch_dir=self.scratch)
        self.assertFalse(report['ok'])
        self.assertEqual(report['changed_cells'], [
            {'key': '012345', 'field': 'price', 'before': '1.00', 'after': '2.00'}])
        self.assertEqual(report['removed_keys'], [])
        self.assertEqual(report['added_keys'], [])
        self.assertEqual(list(self.scratch.iterdir()), [])

    def test_cli_report_and_failure_no_stdout(self):
        self.before.write_text('id,x\n1,a\n', encoding='utf-8')
        self.after.write_text('id,x\n1,b\n', encoding='utf-8')
        cmd = [sys.executable, str(ROOT / 'openharvest.py'), 'compare-disk',
               str(self.before), str(self.after), '--key', 'id', '--scratch-dir', str(self.scratch)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)['engine'], 'sqlite-disk-v1')
        for flag, limit, expected in [
            ('--max-db-bytes', '4096', 'max_db_bytes'),
            ('--max-report-bytes', '20', 'max_report_bytes'),
        ]:
            with self.subTest(flag=flag):
                result = subprocess.run(cmd + [flag, limit], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertIn(expected, result.stderr)
                self.assertNotIn('PermissionError', result.stderr)
                self.assertEqual(list(self.scratch.iterdir()), [])


    def test_nul_parser_behavior_matches_running_python(self):
        self.before.write_bytes(b'id,x\nnul\x00key,a\n')
        self.after.write_bytes(b'id,x\nnul\x00key,b\n')
        try:
            compare(self.before, self.after, 'id')
        except csv.Error:
            # Older Python CSV implementations reject NUL in input.
            with self.assertRaises(csv.Error):
                compare_disk(self.before, self.after, 'id', scratch_dir=self.scratch)
        else:
            self.check_parity()
        self.assertEqual(list(self.scratch.iterdir()), [])
