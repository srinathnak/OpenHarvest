import contextlib
import io
import runpy
import unittest
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "examples" / "verify_export.py"


class ExportIntegrationDemoTests(unittest.TestCase):
    def test_synthetic_export_gate(self):
        module = runpy.run_path(str(DEMO))
        result = module["run_demo"]()
        self.assertTrue(result["synthetic"])
        self.assertTrue(result["original"]["ok"])
        self.assertTrue(result["original"]["normalization_complete"])
        self.assertEqual(result["original"]["counts"], {"error": 0, "warning": 0})
        self.assertFalse(result["edited"]["ok"])
        self.assertEqual(result["edited"]["counts"], {"error": 1, "warning": 0})
        self.assertEqual(result["edited"]["normalized_count"], 2)
        self.assertEqual(result["edited"]["findings"][0]["code"], "unconvertible_unit")
        self.assertEqual(result["comparison"]["removed_keys"], ["001234"])
        self.assertEqual(result["comparison"]["added_keys"], ["1234"])
        self.assertEqual(result["comparison"]["changed_cells"], [
            {"key": "001235", "field": "price", "before": "1200.00", "after": "1200"},
            {"key": "001235", "field": "unit", "before": "50 kg", "after": "bag"},
        ])
        self.assertEqual(result["original"]["input"]["sha256"],
                         result["comparison"]["inputs"]["before"]["sha256"])
        self.assertEqual(result["edited"]["input"]["sha256"],
                         result["comparison"]["inputs"]["after"]["sha256"])
        self.assertFalse(result["ready_for_automatic_publication"])

    def test_demo_prints_review_outcome(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            runpy.run_path(str(DEMO), run_name="__main__")
        self.assertIn("Original audit: PASS", output.getvalue())
        self.assertIn("Automatic publication: BLOCKED FOR REVIEW", output.getvalue())
