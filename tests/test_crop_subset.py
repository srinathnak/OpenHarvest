import csv
import io
import unittest

from scripts.build_crop_explorer import extract

HEADER = ['Area Code','Area','Item Code','Item','Element Code','Year','Months Code','Months','Unit','Value','Flag','Note']
BASE = ['100','India','15','Wheat','5532','2020','7021','Annual value','USD','123.40','A','synthetic']


def make(*rows):
    f = io.StringIO(newline='')
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(rows)
    f.seek(0)
    return f


class CropSubsetTests(unittest.TestCase):
    def test_exact_lexical_value_and_source_note(self):
        r = extract(make(BASE))
        self.assertEqual(r['observations'], [['100','15',2020,'123.40','A','USD','synthetic']])
        self.assertEqual(r['areas'], {'100':'India'})

    def test_other_element_month_and_year_excluded(self):
        changed = []
        for k,v in [(4,'5530'),(7,'January'),(5,'2014'),(1,'Other area')]:
            row = BASE.copy()
            row[k] = v
            changed.append(row)
        r = extract(make(BASE,*changed))
        self.assertEqual(len(r['observations']),1)
        self.assertEqual(r['source_records_examined'],5)

    def test_duplicates_rejected(self):
        with self.assertRaisesRegex(ValueError,'Repeated'):
            extract(make(BASE,BASE))

    def test_wrong_unit_rejected(self):
        row = BASE.copy()
        row[8] = 'LCU'
        with self.assertRaises(ValueError):
            extract(make(row))

    def test_empty_or_limit(self):
        with self.assertRaises(ValueError):
            extract(make())
        with self.assertRaises(ValueError):
            extract(make(BASE,BASE), max_rows=1)
