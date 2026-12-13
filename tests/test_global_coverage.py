import csv
import io
import unittest
from scripts.build_global_coverage import extract

HEADER = ['Area Code','Area','Area Code (M49)','Item Code','Item','Element Code','Year','Months Code','Months','Unit','Value','Flag','Note']
BASE = ['100','India',"'356",'15','Wheat','5530','2020','7021','Annual value','LCU','1234.50','A','']

def table(*rows):
    f = io.StringIO(newline='')
    writer = csv.writer(f)
    writer.writerow(HEADER)
    writer.writerows(rows)
    f.seek(0)
    return f

class GlobalCoverageTests(unittest.TestCase):
    def test_currencies_separate(self):
        usd = BASE.copy()
        usd[5],usd[9],usd[10] = '5532','USD','17.50'
        result = extract(table(BASE,usd))
        self.assertEqual(result['coverage']['100']['annual_cereal'],{'5530':1,'5532':1})
        self.assertEqual(result['observations'][0][3],'1234.50')
        self.assertEqual(result['areas']['100']['m49'],'356')

    def test_all_source_rows_counted(self):
        other = BASE.copy()
        other[3],other[4],other[6],other[7],other[8] = '999','Other crop','2001','7001','January'
        result = extract(table(BASE,other))
        self.assertEqual(result['source_records_examined'],2)
        self.assertEqual(result['coverage']['100']['monthly'],1)
        self.assertEqual(result['coverage']['100']['items'],2)
        self.assertEqual(len(result['observations']),1)

    def test_duplicate_price_fails(self):
        with self.assertRaisesRegex(ValueError,'Repeated'):
            extract(table(BASE,BASE))

    def test_invalid_currency_fails(self):
        bad = BASE.copy()
        bad[9] = 'USD'
        with self.assertRaises(ValueError):
            extract(table(bad))

    def test_all_areas_including_no_selected_cereals(self):
        other = BASE.copy()
        other[0],other[1],other[2],other[3],other[4] = '229','United Kingdom','826','999','Other crop'
        result = extract(table(BASE,other))
        self.assertIn('229',result['areas'])
        self.assertEqual(result['coverage']['229']['annual_cereal'],{})

    def test_historical_fallback_only_for_missing_recent_series(self):
        old = BASE.copy()
        old[6] = '2001'
        other = old.copy()
        other[5],other[9] = '5532','USD'
        r = extract(table(BASE,old,other))
        self.assertEqual(len(r['observations']),2)
        self.assertEqual(r['coverage']['100']['recent_cereal'],{'5530':1})
        self.assertEqual(r['coverage']['100']['historical_cereal'],{'5532':1})
        self.assertEqual(r['coverage']['100']['price_years']['5530'],[2001,2020])
