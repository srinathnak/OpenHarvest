# Contributing

OpenHarvest is an early-stage experiment in worldwide agricultural data quality.

Start by opening an issue describing a real data-quality problem, reproducible example, existing standard or proposed source adapter. Use synthetic data or appropriately licensed public datasets, with source URL, retrieval date, attribution, and terms. Do not share personal information, sensitive farm-level records, or credentials. Never invent a conversion for an ambiguous unit or missing currency.

Run the tests with `python -m unittest discover -s tests -v` from the repository root. Add tests for each change. Keep core functionality offline and distinguish evidence from assumptions. Please disclose substantial AI assistance and review generated contributions before submission. Be respectful. Contributions to code are under the MIT license; external datasets retain their own terms.

## Ways to contribute

You do not need to write code. Try the [five-minute guide](docs/quick-start.md), [share usability feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=usability-feedback.md), review [research issue #1](https://github.com/srinathnak/OpenHarvest/issues/1), suggest a translation correction or improve reproducible tests. Use the [issue template chooser](https://github.com/srinathnak/OpenHarvest/issues/new/choose). Discuss substantial changes first, preserve source terms and review the [design system](docs/design-system.md) and [localization guide](docs/localization.md).

## Develop and check

From the repository root (Python 3.10+ and Node.js 22+):

```sh
python -m unittest discover -s tests -v
node scripts/build_locales.cjs --check
node --test tests/*.test.cjs
python -m http.server 8000 --directory docs
```

Visit http://localhost:8000/ for local preview. Browser end-to-end checks use the [browser workflow](https://github.com/srinathnak/OpenHarvest/actions/workflows/dashboard-browser.yml); Playwright is a test dependency. Use synthetic input for tests, keep original records untouched and local processing private. See the [pilot user-testing guide](docs/user-testing.md) for voluntary task-based feedback.
