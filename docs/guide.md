# Documentation

Start with the [project README](../README.md). OpenHarvest is experimental and published on [PyPI](https://pypi.org/project/openharvest-prototype/0.1.0rc6/).

| I want to… | Read |
|---|---|
| Try a five-minute task | [Website walkthrough](quick-start.md) / [Python integration demo](integration-pilot.md) |
| Use the Python API or CLI | [API](python-api.md), [canonical audit contract](audit-contract.md), [resource limits and provenance](resource-limits.md) |
| Compare larger exports | [Disk-backed comparison](disk-comparison.md) |
| Check country and currency codes | [Reviewed reference registries](code-registries.md) |
| Understand the website | [Dashboard](dashboard.md), [Data Lab](data-lab.md), [Crop Explorer](crop-explorer.md), [Harvest Atlas](harvest-atlas.md), [Market Watch](market-watch.md) |
| Understand data and research | [Research and source index](research-index.md) |
| Build or review an adapter | [FAOSTAT](faostat.md), [HAPI](hapi.md), [WFP](wfp.md), [inactive AGMARKNET pilot](agmarknet-setup.md) |
| Contribute or translate | [Contributing](../CONTRIBUTING.md), [localization](localization.md), [approved design system](design-system.md) |
| Reproduce the release | [Package release procedure](package-release.md), [first release record](../reports/first-pypi-release-2026-12-13.md), [changelog](../CHANGELOG.md) |
| Join the pilot | [User testing](user-testing.md), [community participation](community.md), [support](../SUPPORT.md) |

## Priorities

1. Ask willing users to test a real CSV export workflow; record sanitized failures and feedback.
2. Obtain human domain interpretation of the pinned FAOSTAT candidate observations.
3. Fix reproduced integration blockers and evaluate interoperability with existing standards.
4. Expand source-specific schemas, official code-list applicability and disk-backed auditing only where demonstrated user needs justify the work.

These are goals, not achieved adoption. Data access restrictions and source terms must be respected. No AGMARKNET access, live market feed, public release automation or sponsorship acceptance is promised. Website changes must preserve the approved design.
