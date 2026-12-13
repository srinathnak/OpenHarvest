# First experimental PyPI release — 13 December 2026

- Distribution: [openharvest-prototype 0.1.0rc6](https://pypi.org/project/openharvest-prototype/0.1.0rc6/)
- Source revision: `fb26a516bf03e3a048c762f5bb1994fd50542508`
- Release workflow revision: `7a07e392ac044d932d5b5f6e34b217e4bf6835af`
- [Verified source CI](https://github.com/srinathnak/OpenHarvest/actions/runs/49143727353)
- [Verification-only release build](https://github.com/srinathnak/OpenHarvest/actions/runs/49145538725)
- [Successful authorized Trusted Publishing run](https://github.com/srinathnak/OpenHarvest/actions/runs/49145845912)

The publishing job completed on 13 December 2026 at 18:20:38 UTC. Its logs show wheel and source distribution uploads to the official PyPI endpoint and digital attestations generated for both files.

| Published file | SHA-256 from publishing logs |
|---|---|
| openharvest_prototype-0.1.0rc6-py3-none-any.whl | `561ae5aae421fabda9221eb4f4dbdeb4929f31b4cab7cef5fd532848fed1592e` |
| openharvest_prototype-0.1.0rc6.tar.gz | `0e5f0ec4767932363438fc4e140ecd1c7d2907dbf7b7e00c15dd68818bd326b4` |

Installation command: `python -m pip install openharvest-prototype==0.1.0rc6`. This is an experimental prerelease. A separate [public installation workflow](https://github.com/srinathnak/OpenHarvest/actions/workflows/verify-pypi-install.yml) checks download, the wheel hash and fresh installation; this release record documents upload success, not the outcome of that separate workflow. The PyPI page was not retrievable in the assistant browser at the time of publication.

No external users, downstream dependencies, download counts, production readiness, independent human agricultural validation or acceptance to any sponsorship program are asserted. Automated downloads for verification are not evidence of independent adoption.

## Public installation verification

[Run 49146319574](https://github.com/srinathnak/OpenHarvest/actions/runs/49146319574) completed successfully. The official PyPI wheel was downloaded with the pinned SHA-256, installed without an index into an isolated environment outside the source checkout, and the installed version, CLI, canonical audit, in-memory comparison and SQLite comparison parity were verified. This is automated release validation, not evidence of external adoption.
