# Package release preparation

OpenHarvest is preparing its first public Python package. Version 0.1.0rc6 is a pre-release candidate with bounded generic and HAPI/WFP CSV processing, exact-byte provenance, stricter audit semantics, optional reviewed registry membership checks and an opt-in SQLite-backed CSV comparison engine. The package helper accepts `--artifact-dir /path/to/build` for artifacts built outside the default `dist/` directory. No PyPI upload is performed by the repository's package-check workflow. The existing provisional distribution name `openharvest-prototype` is retained to avoid unapproved renaming; check name availability and ownership before registering or publishing.

## Verify the release candidate

Run:

```sh
python -m unittest discover -s tests -v
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
python scripts/check_package.py
```

The [package verification workflow](https://github.com/srinathnak/OpenHarvest/actions/workflows/package-check.yml) builds the wheel and source distribution, checks metadata and archive scope, and installs the wheel with no network index or runtime dependencies into an isolated virtual environment. It exercises the installed API and five CLI entry points outside the source checkout. Build tools are development dependencies. Verified distributions are retained as a temporary CI artifact, not published to a package registry.

Only core code, license, documentation and small synthetic examples belong in distribution archives. Historical source datasets and reports are deliberately excluded. Release candidates are experimental, not production assurance.

## Before the first public upload

1. Review CI results, independently review the candidate and confirm PyPI project name availability.
2. Create or sign into a PyPI account with two-factor authentication. Never share passwords, tokens or recovery codes with anyone or an AI agent.
3. Prefer [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) and a separately reviewed GitHub Actions release workflow with an isolated publish job and protected environment. The pending publisher does not reserve a name. No publishing workflow or elevated OIDC permission is enabled yet.
4. Review the license, docs, version, artifacts and explicit release approval; publish only after authorization. Verify the published project, download, install and import in a new environment.
5. Announce the package only after the public install is verified. Do not claim downstream users, dependencies or downloads that are not documented.

For now use `python -m pip install .` from a local checkout. Do not install an unrelated package with a similar name.

## Release review gate

A separate AI-assisted assessment of the rc5 revision `11bf47461ce20e10c8dc94bb0943891c7dbef03e` recommended a conditional experimental release. GitHub's cross-platform CI independently identified a Windows SQLite cursor cleanup failure, so rc6 explicitly closes cursor resources before removing scratch files. The rc5 assessment does not certify rc6. Confirm all current checks and review the narrow change before authorizing publication. [Review summary](../reports/technical-review-2-2026-12-13.md).
