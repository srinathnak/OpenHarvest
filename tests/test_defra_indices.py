import unittest
from scripts.build_defra_indices import extract, SERIES

def fixture():
    return ('type,category,date,index\n'+''.join(f'{t},{c},2026-09-01,123.400\n' for t,c in sorted(SERIES))).encode()

class DefraTests(unittest.TestCase):
    def test_select_and_preserve(self):
        result=extract(fixture())
        self.assertEqual(len(result['rows']),6)
        self.assertTrue(all(r[3]=='123.400' for r in result['rows']))
    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            extract(fixture()+b'output,wheat,2026-09-01,123\n')
    def test_missing_series_rejected(self):
        with self.assertRaises(ValueError):
            extract(b'type,category,date,index\noutput,wheat,2026-09-01,123\n')
    def test_incorrect_value_rejected(self):
        with self.assertRaises(ValueError):
            extract(fixture().replace(b'123.400',b'NaN'))
