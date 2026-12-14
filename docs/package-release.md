# Package release preparation

OpenHarvest uploaded its first experimental Python distribution to PyPI on 13 December 2026. Version 0.1.0rc6 is a prerelease with bounded generic and HAPI/WFP CSV processing, exact-byte provenance, stricter audit semantics, optional reviewed registry membership checks and an opt-in SQLite-backed CSV comparison engine. The package helper accepts `--artifact-dir /path/to/build` for artifacts built outside the default `dist/` directory. No PyPI upload is performed by the repository's package-check workflow. The published distribution is [`openharvest-prototype`](https://pypi.org/project/openharvest-prototype/0.1.0rc6/). The [first release record](../reports/first-pypi-release-2026-12-13.md) records the successful upload, exact source revision and artifact hashes. Do not re-upload rc6; published release files are immutable.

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

## Checklist for future releases

1. Review CI results and the candidate, confirm the existing PyPI project ownership and choose a new version. Do not republish rc6.
2. Maintain the PyPI account with two-factor authentication. Keep passwords, tokens and recovery codes private; never paste them into issues, chat, source files or workflow inputs.
3. Prefer [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) and a separately reviewed GitHub Actions release workflow with an isolated publish job and protected environment. The pending publisher does not reserve a name. A separate manual-only `publish-to-pypi.yml` workflow is prepared; only its explicitly requested publish job has OIDC permission. It pins the reviewed source revision and requires the `pypi` environment. Do not trigger publication until the environment and pending publisher have been configured and reviewed.
4. Review the license, docs, version, artifacts and explicit release approval; publish only after authorization. Verify the published project, download, install and import in a new environment.
5. Announce the package only after the public install is verified. Do not claim downstream users, dependencies or downloads that are not documented.

Install the exact experimental release with `python -m pip install openharvest-prototype==0.1.0rc6`, or use `python -m pip install .` from a trusted local checkout for development. Do not install an unrelated package with a similar name.

## Release review gate

A separate AI-assisted assessment of the rc5 revision `11bf47461ce20e10c8dc94bb0943891c7dbef03e` recommended a conditional experimental release. GitHub's cross-platform CI independently identified a Windows SQLite cursor cleanup failure, so rc6 explicitly closes cursor resources before removing scratch files. The rc5 assessment does not certify rc6. Confirm all current checks and review the narrow change before authorizing publication. [Review summary](../reports/technical-review-2-2026-12-13.md).


## Historical first-release procedure (completed)

The rc6 reviewed source commit `fb26a516bf03e3a048c762f5bb1994fd50542508` passed [cross-platform CI](https://github.com/srinathnak/OpenHarvest/actions/runs/49143727353), [package checks](https://github.com/srinathnak/OpenHarvest/actions/runs/49143727340) and [browser checks](https://github.com/srinathnak/OpenHarvest/actions/runs/49143727373).

1. In [GitHub environment settings](https://github.com/srinathnak/OpenHarvest/settings/environments), create the environment `pypi`. Require an authorized reviewer before deployment and restrict deployments to the `main` branch. Check that your repository plan supports these controls; do not proceed with publication if the intended protection cannot be configured. No secrets are needed.
2. In [PyPI account publishing settings](https://pypi.org/manage/account/publishing/), add a **pending GitHub publisher** using project name `openharvest-prototype`, owner `srinathnak`, repository `OpenHarvest`, workflow filename `publish-to-pypi.yml`, environment `pypi`. If the name is not accepted or belongs to someone else, stop and review a new distribution name before changing the workflow or project metadata. Adding a pending publisher does not reserve a name.
3. Open the [release workflow](https://github.com/srinathnak/OpenHarvest/actions/workflows/publish-to-pypi.yml). Run it on `main` with `publish` **unchecked** first. It rebuilds the exact reviewed commit, executes the Python test suite, validates distributions, tests the installed wheel and uploads a temporary artifact. The publishing job must be skipped.
4. Only after verifying the dry-run and explicitly authorizing a release, manually run the workflow on `main` with `publish` checked. Review the resulting build and approve the protected environment as an authorized reviewer. Do not bypass protection rules. No upload is triggered by a push or pull request.
5. Verify the public project and installation in a fresh environment using `python -m pip install openharvest-prototype==0.1.0rc6`. This is an experimental prerelease, not a production-ready version. Do not run the install command until the official published project and ownership are verified.

The workflow uses pinned action revisions, separates the unprivileged build from publication, and targets only the known rc6 snapshot. Future releases require deliberate workflow and version updates. The verification-only run (49145538725) succeeded with the publish job skipped. The authorized publishing run (49145845912) subsequently succeeded. The separate [public installation check](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml) downloads the published wheel using a pinned SHA-256, installs into an isolated environment, and exercises the CLI and API. The [public installation run 49146319574](https://github.com/srinathnak/OpenHarvest/actions/runs/49146319574) passed, including exact wheel hash, isolated install, CLI, audit and comparison. The preceding owner setup instructions are retained as a historical procedure; do not repeat the first upload.
