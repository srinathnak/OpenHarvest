# Security policy

OpenHarvest is experimental; the current public version is `0.1.0rc6`. There is no production support commitment or guaranteed response time.

For a suspected vulnerability, use [GitHub private vulnerability reporting](https://github.com/srinathnak/OpenHarvest/security/advisories/new) if the repository offers that option. Do not post exploit details, credentials or sensitive input in a public issue. If private reporting is unavailable, open a non-sensitive issue requesting a private reporting channel and wait for a maintainer to provide one.

Include the affected version, operating system, impact and a minimal synthetic reproduction. Do not access another person's files or accounts, conduct denial-of-service testing on shared infrastructure or disclose private data. Ordinary bugs belong in the [issue templates](https://github.com/srinathnak/OpenHarvest/issues/new/choose).

## Data handling

The generic Python tools process local files, with explicit resource budgets. Disk-backed comparisons write unencrypted temporary snapshots and indexes; use a trusted local volume and remember cleanup is not secure erasure. Browser tools retain imported CSVs in memory and do not upload them. JSON reports can contain original sensitive values. Never share credentials or unreviewed reports. Verify published package identity and version before installing.

See [limits and provenance](docs/resource-limits.md), [disk comparison](docs/disk-comparison.md) and [browser privacy](docs/data-lab.md).
