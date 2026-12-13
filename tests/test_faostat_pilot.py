import unittest

from scripts.faostat_pilot import URL, producer_entry


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.entry = {'DatasetCode': 'PP', 'DateUpdate': '2026-01-09T00:00:00',
                      'FileLocation': URL, 'FileRows': 1319563}

    def test_official_nested_catalogue(self):
        wrapped = {'Datasets': {'-xmlns:xsi': 'example',
                                 'Dataset': [{'DatasetCode': 'QCL'}, self.entry]}}
        self.assertEqual(producer_entry(wrapped), self.entry)

    def test_flat_catalogue(self):
        self.assertEqual(producer_entry([self.entry]), self.entry)

    def test_wrong_url_rejected(self):
        with self.assertRaises(ValueError):
            producer_entry([dict(self.entry, FileLocation='https://example.com/wrong.zip')])

    def test_duplicate_producer_entries_rejected(self):
        with self.assertRaises(ValueError):
            producer_entry([self.entry, self.entry])

    def test_invalid_row_count_rejected(self):
        with self.assertRaises(ValueError):
            producer_entry([dict(self.entry, FileRows=0)])

    def test_unrecognized_structure_rejected(self):
        with self.assertRaises(ValueError):
            producer_entry({'Datasets': {'WrongKey': []}})
