import copy
import json
import unittest
from pathlib import Path

from scripts.build_dashboard import BASELINE, REVIEW, PREFIX, TARGET, build_data, source_data


class DashboardTests(unittest.TestCase):
    def test_payload_matches_published_aggregates(self):
        text = TARGET.read_text(encoding='utf-8')
        self.assertTrue(text.startswith(PREFIX))
        self.assertTrue(text.rstrip().endswith(';'))
        self.assertEqual(json.loads(text[len(PREFIX):].rstrip()[:-1]), source_data())

    def test_reject_different_snapshot(self):
        baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
        review = json.loads(REVIEW.read_text(encoding='utf-8'))
        review['archive_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            build_data(baseline, review)

    def test_reject_inconsistent_counts(self):
        baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
        review = json.loads(REVIEW.read_text(encoding='utf-8'))
        review['sign_counts']['zero'] += 1
        with self.assertRaises(ValueError):
            build_data(baseline, review)

    def test_reject_private_records(self):
        baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
        review = json.loads(REVIEW.read_text(encoding='utf-8'))
        review['local_candidate_records'] = []
        with self.assertRaises(ValueError):
            build_data(baseline, review)

    def test_local_site_assets_exist(self):
        docs = TARGET.parent
        html = (docs / 'index.html').read_text(encoding='utf-8')
        for asset in ('dashboard-data.js', 'dashboard.js', 'dashboard.css'):
            self.assertIn(asset, html)
            self.assertTrue((docs / asset).is_file())

    def test_agricultural_artwork_is_local(self):
        docs = TARGET.parent
        html = (docs / 'index.html').read_text(encoding='utf-8')
        for asset in ('assets/fieldscape.svg', 'assets/harvest-mark.svg'):
            self.assertIn(asset, html)
            self.assertTrue((docs / asset).is_file())
        self.assertIn('Historical data', html)
        self.assertIn('Review candidates, not confirmed errors.', html)

    def test_production_verification_card(self):
        docs = TARGET.parent
        html = (docs / 'index.html').read_text(encoding='utf-8')
        self.assertIn('<details class="technical" id="technical">', html)
        self.assertNotIn('preview-toolbar', html)
        self.assertIn('id="verification-content" hidden', html)
        self.assertIn('id="copy-hash"', html)
        self.assertNotIn('327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d', html)

    def test_homepage_start_paths(self):
        docs = TARGET.parent
        html = (docs / 'index.html').read_text(encoding='utf-8')
        self.assertIn('id="start-here"', html)
        self.assertEqual(html.count('class="start-card" data-tool='), 4)
        for path, anchor in [('data-lab.html','workspace'),
                             ('crop-explorer.html','explorer'),
                             ('harvest-atlas.html','atlas'),
                             ('market-watch.html','market-watch')]:
            self.assertIn(f'href="{path}#{anchor}"', html)
            self.assertIn(f'id="{anchor}"', (docs / path).read_text(encoding='utf-8'))
        for path in ('home-start.css','quick-start.md','user-testing.md'):
            self.assertTrue((docs / path).is_file())
        self.assertIn('template=usability-feedback.md', html)
