# Reviewed reference registries (experimental)

OpenHarvest can optionally check membership in a caller-reviewed local code-list snapshot. Format-only checking remains the default and is explicitly labelled in Python audit reports. No bundled list is claimed to be official or complete. No external registry is downloaded at runtime.

## Reference sources

- [UN Statistics Division M49 overview](https://unstats.un.org/unsd/methodology/m49/overview/) includes country/area and ISO alpha-3 codes. This is a statistical area list, not a list of sovereign countries or a historical validity table.
- [SIX ISO 4217 maintenance agency](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html) provides current currencies/funds (List One) and historical currencies/funds (List Three). A historical observation must not be tested against current-only codes as if this proved historical invalidity.
- [UNECE Recommendation 20](https://unece.org/trade/uncefact/cl-recommendations) provides trade measurement codes, covering distinct quantity dimensions. We have not bundled this code list or implemented source-specific crosswalks. The versioned local measurement contract `explicit-mass-v1` still supports positive explicit g, kg, t and lb only. Non-mass measures may be legitimate; no conversion is guessed.

Before using an official list, inspect its current terms, version and scope. Keep the unmodified source files locally, record their hashes, retrieval dates and public source URLs, then make an independently reviewed deduplicated three-letter-code list appropriate to the data. Document any omissions (e.g. test/fund codes) and historical coverage in scope. Do not commit source files without appropriate permission.

## Local manifest format

The manifest contains exactly these top-level keys: `schema` (literal `openharvest.code-registry.v1`), `countries` (nonempty unique array of uppercase three-letter codes), `currencies` (same form), `country_source` and `currency_source`. Each source object contains exactly `url` (public HTTPS, no credentials, query or fragment), `retrieved_on` (ISO date), `sha256` (lowercase SHA-256 of the source file), `scope` (nonempty textual description of version and coverage). If combining official files, make a documented local reference artifact and pin it as the source for that list; retain its lineage separately. These source metadata are caller assertions, not verified signatures. Duplicate JSON keys and invalid codes are rejected. A 1 MiB manifest limit applies.

The caller must independently record the SHA-256 of the exact reviewed manifest, then use:

```python
from datetime import date
from openharvest import audit, load_code_registry

# registry_path and expected_sha256 are supplied by the caller.
registry = load_code_registry(registry_path, expected_sha256)
report = audit("examples/prices.csv", date(2026, 12, 13), registry=registry)
print(report["code_validation"])
```

CLI: `openharvest audit FILE --as-of YYYY-MM-DD --code-registry MANIFEST --registry-sha256 EXPECTED_HASH`. Both flags are required together. The same flags work for HAPI and WFP. A hash mismatch, malformed manifest or budget violation fails without a partial report.

In pinned mode, syntactically valid codes absent from the reviewed list produce `code_not_in_registry` errors and exclude the corresponding row from normalized results. This means not in that particular list, not proven invalid in the world. Reports record the manifest fingerprint, code counts and source metadata. Membership does not prove validity on an observation date, permitted use for a price, geographical status, currency-country pairing or appropriate conversion. The browser remains format-only. This is a reusable opt-in interface, not an authoritative registry distribution or historical validity engine.
