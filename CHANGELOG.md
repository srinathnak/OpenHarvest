# Changelog

## Unreleased

- Added a self-contained synthetic export-integrity integration demo and feedback template.
- Recorded successful public-wheel download, hash verification and isolated installation.
- Reorganized repository onboarding, research navigation and contributor support guidance.
- Simplified general project descriptions and adopted tool-neutral contributor review requirements; retained technical assessment and translation methodology.

## 0.1.0rc6 — 2026-12-13

First public experimental [PyPI release](https://pypi.org/project/openharvest-prototype/0.1.0rc6/).

- Offline canonical agricultural price audit and exact keyed CSV comparison.
- Reject repeated canonical observation keys and unsupported/nonpositive mass quantities.
- Report normalization completeness, SHA-256 provenance and configurable resource budgets.
- Optional reviewed hash-pinned country/currency membership lists.
- Experimental offline HAPI, WFP and FAOSTAT adapters.
- Opt-in SQLite-backed comparison for larger keyed CSVs; explicit cursor cleanup for Windows.
- Passed cross-platform CI, package verification and public wheel installation.

See the [release record](reports/first-pypi-release-2026-12-13.md) for exact source revision and artifact hashes. Earlier rc revisions were development candidates, not public PyPI releases. No stable API or production-readiness claim.
