"""Self-contained synthetic demonstration of a pre-publication CSV quality gate.

Requires openharvest-prototype==0.1.0rc6 or a compatible local development
installation. Creates only temporary example files; does not access the network.
"""
import csv
import json
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from openharvest import audit, compare

HEADER = ("row_id", "country", "market_id", "commodity_id", "date",
          "currency", "price", "unit", "price_type", "price_flag", "source")
BEFORE = [
    ("001234", "IND", "market-1", "rice", "2026-12-01", "INR",
     "2400.00", "100 kg", "wholesale", "observed", "synthetic-demo"),
    ("001235", "IND", "market-2", "maize", "2026-12-01", "INR",
     "1200.00", "50 kg", "wholesale", "observed", "synthetic-demo"),
    ("001236", "IND", "market-3", "wheat", "2026-12-01", "INR",
     "2500.00", "100 kg", "wholesale", "observed", "synthetic-demo"),
]
AFTER = [
    ("1234", *BEFORE[0][1:]),
    (*BEFORE[1][:6], "1200", "bag", *BEFORE[1][8:]),
    BEFORE[2],
]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        writer.writerows(rows)


def run_demo():
    with TemporaryDirectory(prefix="openharvest-demo-") as directory:
        before = Path(directory) / "original.csv"
        after = Path(directory) / "edited.csv"
        write_csv(before, BEFORE)
        write_csv(after, AFTER)
        original = audit(before, date(2026, 12, 13))
        edited = audit(after, date(2026, 12, 13))
        changes = compare(before, after, key="row_id")
        # Conservative example policy: require both audits to pass with
        # complete normalization and require no unreviewed exact changes.
        ready = all(r["ok"] and r["normalization_complete"]
                    for r in (original, edited)) and changes["ok"]
        return {
            "synthetic": True,
            "original": original,
            "edited": edited,
            "comparison": changes,
            "ready_for_automatic_publication": ready,
        }


def main():
    result = run_demo()
    original, edited, diff = (result["original"], result["edited"], result["comparison"])
    print("OpenHarvest: synthetic agricultural CSV export check")
    print("Original audit:", "PASS" if original["ok"] else "REVIEW")
    print("Edited audit:", "PASS" if edited["ok"] else "REVIEW")
    print("Removed keys:", json.dumps(diff["removed_keys"]))
    print("Added keys:", json.dumps(diff["added_keys"]))
    for change in diff["changed_cells"]:
        print(f'{change["key"]} {change["field"]}: '
              f'{change["before"]!r} -> {change["after"]!r}')
    for finding in edited["findings"]:
        print(f'Audit record {finding["record"]}: {finding["severity"]} '
              f'{finding["code"]} ({finding["field"]})')
    print(f'Normalized edited records: {edited["normalized_count"]}/{edited["records"]}')
    print("Original SHA-256:", original["input"]["sha256"])
    print("Edited SHA-256:", edited["input"]["sha256"])
    print("Automatic publication:",
          "READY UNDER EXAMPLE POLICY" if result["ready_for_automatic_publication"]
          else "BLOCKED FOR REVIEW")
    print("All prices and edits in this example are invented. No files were uploaded.")


if __name__ == "__main__":
    main()
