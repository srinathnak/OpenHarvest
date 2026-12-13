import csv
import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from openharvest_faostat import MEMBER, audit_csv, audit_zip

HEADER = ['Area Code','Item Code','Element Code','Year','Months Code','Months','Unit','Value','Flag']
BASE = ['001','002','5532','2024','7021','Annual value','USD','240','A']


def csv_text(rows):
    handle = io.StringIO(newline='')
    writer = csv.writer(handle)
    writer.writerow(HEADER)
    writer.writerows(rows)
    return handle.getvalue()


class FaostatTests(unittest.TestCase):
    def report(self, *rows, **kwargs):
        return audit_csv(io.StringIO(csv_text(rows)), as_of_year=2026, **kwargs)

    def test_annual_and_monthly_distinct(self):
        monthly = BASE.copy()
        monthly[4:6] = ['7001','January']
        report = self.report(BASE, monthly)
        self.assertEqual(report['frequencies'], {'annual': 1, 'monthly': 1})
        self.assertEqual(report['review_findings'], {})

    def test_price_types_are_not_merged(self):
        local = BASE.copy()
        local[2], local[6], local[8] = '5530','LCU','E'
        report = self.report(BASE, local)
        self.assertEqual(report['elements'], {'5532': 1, '5530': 1})
        self.assertEqual(report['flags'], {'A': 1, 'E': 1})

    def test_repeated_key_is_review_candidate(self):
        report = self.report(BASE, BASE)
        self.assertEqual(report['review_findings']['repeated_observation_key'], 1)

    def test_blanks_and_nonfinite_values(self):
        blank, nonfinite = BASE.copy(), BASE.copy()
        blank[7], nonfinite[7] = '', 'NaN'
        report = self.report(blank, nonfinite)
        self.assertEqual(report['review_findings']['blank_value'], 1)
        self.assertEqual(report['review_findings']['non_numeric_or_nonfinite_value'], 1)

    def test_element_unit_mismatch(self):
        row = BASE.copy()
        row[6] = 'LCU'
        self.assertEqual(self.report(row)['review_findings'],
                         {'unexpected_price_unit_for_element': 1})

    def test_index_not_treated_as_price(self):
        row = BASE.copy()
        row[2], row[6], row[7] = '55392', 'Index', '0'
        self.assertEqual(self.report(row)['review_findings'], {})

    def test_row_limit(self):
        with self.assertRaises(ValueError):
            self.report(BASE, BASE, max_rows=1)

    def test_archive_and_fingerprint(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'data.zip'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr(MEMBER, csv_text([BASE]))
                archive.writestr('../ignored.txt', 'not extracted')
            report = audit_zip(path, as_of_year=2026)
            self.assertEqual(report['records'], 1)
            self.assertEqual(report['archive_sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertFalse((Path(d).parent/'ignored.txt').exists())

    def test_invalid_header(self):
        with self.assertRaises(ValueError):
            audit_csv(io.StringIO('wrong,header\n1,2\n'))

    def test_documented_unit_notation(self):
        local, standard = BASE.copy(), BASE.copy()
        local[2], local[6] = '5530', '(LCU)/t'
        standard[2], standard[6] = '5531', '(SLC)/t'
        self.assertEqual(self.report(local, standard)['review_findings'], {})
