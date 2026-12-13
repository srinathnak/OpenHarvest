import unittest
from unittest.mock import patch
from scripts.fetch_agmarknet import collect, fetch_page, PilotError, PAGE, STATE

KEY = 'synthetic-credential-for-tests'
def record(i=0,**changes):
    r={'state':STATE,'district':'Test district','market':f'Test market {i}',
       'commodity':'Maize','variety':'Local','grade':'A','arrival_date':'01/12/2026',
       'min_price':'001.00','max_price':'3.00','modal_price':'2.00'}
    r.update(changes)
    return r

def pages(*responses):
    def fetch(key,offset):
        assert key == KEY
        payload=responses[offset//PAGE]
        return payload,'0'*64
    return fetch

class AgmarknetTests(unittest.TestCase):
    def test_reconciled_pages_preserve_values(self):
        a=[record(i) for i in range(PAGE)]
        report,rows=collect(KEY,pages({'total':PAGE+1,'count':PAGE,'records':a},
                                      {'total':PAGE+1,'count':1,'records':[record(PAGE)]}))
        self.assertEqual(report['records_retrieved'],PAGE+1)
        self.assertEqual(report['latest_arrival_date'],'2026-12-01')
        self.assertEqual(rows[0]['min_price'],'001.00')
        self.assertNotIn(KEY,str(report))
        self.assertEqual(report['status'],'review_required')

    def test_missing_secret_never_calls_network(self):
        with self.assertRaises(PilotError):
            collect('',lambda *_:self.fail('unexpected request'))

    def test_wrong_scope_rejected(self):
        with self.assertRaisesRegex(PilotError,'State filter'):
            collect(KEY,pages({'total':1,'records':[record(state='Other')]}))

    def test_total_cap_and_empty_rejected(self):
        for total in (0,2001):
            with self.assertRaises(PilotError):
                collect(KEY,pages({'total':total,'records':[]}))

    def test_changed_total_rejected(self):
        with self.assertRaisesRegex(PilotError,'Pagination'):
            collect(KEY,pages({'total':PAGE+1,'records':[record(i) for i in range(PAGE)]},
                              {'total':PAGE+2,'records':[record(PAGE)]}))

    def test_credential_echo_rejected(self):
        with self.assertRaises(PilotError) as ctx:
            collect(KEY,pages({'total':1,'records':[record(market=KEY)]}))
        self.assertNotIn(KEY,str(ctx.exception))

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(PilotError,'Duplicate'):
            collect(KEY,pages({'total':2,'records':[record(),record()]}))

    def test_price_strings_are_not_repaired(self):
        _,rows=collect(KEY,pages({'total':1,'records':[record(modal_price='')]}))
        self.assertEqual(rows[0]['modal_price'],'')

    def test_invalid_date_rejected(self):
        with self.assertRaisesRegex(PilotError,'Invalid reporting date'):
            collect(KEY,pages({'total':1,'records':[record(arrival_date='31/02/2026')]}))

    def test_connection_error_redacted(self):
        with patch('urllib.request.build_opener') as make:
            make.return_value.open.side_effect=OSError('request failed: '+KEY)
            with self.assertRaises(PilotError) as ctx:
                fetch_page(KEY,0)
        self.assertNotIn(KEY,str(ctx.exception))
