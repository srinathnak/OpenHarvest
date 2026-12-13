# Try OpenHarvest in a real CSV export workflow

**For agricultural researchers, data maintainers and Python developers.**

Use OpenHarvest between an original agricultural price export and the edited version you intend to publish, merge or analyze. The goal is to detect accidental changes and incomplete normalization before downstream analysis. This is an experimental, opt-in quality gate, not a claim that passing records are economically accurate.

## Five-minute developer demo

Install the verified public prerelease in a virtual environment (Python 3.10+):

```sh
python -m venv .venv
```

Activate it using `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in Windows PowerShell (subject to local execution policy), or use the virtual environment's Python executable directly. Then:

```sh
python -m pip install openharvest-prototype==0.1.0rc6
```

Read and save [examples/verify_export.py](../examples/verify_export.py) as a local Python file, or clone this repository and use the script in place. Run `python verify_export.py` (or `python examples/verify_export.py` from the checkout). The script generates invented data in a private temporary directory, calls the installed API, displays the results and removes the temporary files. No user data, accounts, API keys or network access are needed after installation.

Expected findings:

| Change | What OpenHarvest reports |
|---|---|
| Row identifier 001234 becomes 1234 | One removed and one added key, not a guessed match |
| Price text 1200.00 becomes 1200 | One exact lexical change, not proof of a numeric-price error |
| Known mass unit 50 kg becomes bag | One exact unit change and an unsupported-mass audit error |
| Edited normalization | Two of three rows normalized; incomplete |
| Conservative example quality gate | Blocked for review |

The original audit passes. The edited audit fails. Both inputs have exact SHA-256 fingerprints. The example intentionally blocks automatic publication even if a changed value is intentional; a human must review the differences. The demo itself exits normally because it is a teaching example, not a production gate.

## Integrate a review gate into a pipeline

```python
from datetime import date
from openharvest import audit, compare

# Choose a date and freshness threshold appropriate to your dataset.
report = audit("edited.csv", as_of=date(2026, 12, 13))
diff = compare("original.csv", "edited.csv", key="row_id")

if not report["ok"] or not report["normalization_complete"] or not diff["ok"]:
    raise SystemExit("Dataset requires review; do not automatically publish")
```

This policy deliberately blocks any exact change. A real project may accept explicitly reviewed changes, record its approved baseline and adopt source-specific rules. Malformed data or resource-limit exceptions should also stop the pipeline. Check a baseline audit if its cleanliness matters, as the demo does. Keep raw files unchanged; don't infer a match from altered identifiers. Do not send private input files or full reports to a public issue.

For larger keyed exports, see [disk-backed comparison](disk-comparison.md). The audit requires the canonical agricultural schema and supported explicit mass units; a non-mass observation may be legitimate but outside this contract. The [Python API guide](python-api.md) documents format, registry, provenance and memory limits.

## What we want to learn from the first integrations

Please try one genuine export workflow with permission to use the input data. A synthetic or public-data substitute is welcome. Tell us whether the audit or comparison caught something that matters, whether the schema fit, how you reviewed the findings, and what prevented integration. Share only redacted evidence and reproducible synthetic cases. [Give feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=integration-feedback.md).

This pilot is voluntary. There are no claimed adopters or independent integrations yet. Testing the package is not equivalent to using it in a real recurring workflow; we track those outcomes separately.
