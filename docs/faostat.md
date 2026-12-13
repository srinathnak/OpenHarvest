# FAOSTAT global producer-price pilot

FAOSTAT's Producer Prices (PP) data include national annual and monthly records. They are not market-level WFP observations. The documented element codes 5530, 5531 and 5532 distinguish LCU, SLC and USD per tonne; price indices and other elements remain separate. We retain the original units and flags as counts and never infer an ISO currency from LCU or SLC. No conversion or adjustment of data is performed.

Sources:
- Official dataset metadata: https://data.fao.org/catalog/dataset/47c17894-8ca1-4bd0-ba4d-6078e919e9b1
- Official FAOSTAT: https://www.fao.org/faostat/en/#data/PP
- Bulk catalogue: https://bulks-faostat.fao.org/production/datasets_E.json
- Producer prices methodology: https://sws-methodology.github.io/faoswsProducerPricesDocumentation/
- FAO database terms: https://www.fao.org/contact-us/terms/db-terms-of-use/

The dataset is identified as CC BY 4.0 subject to the database terms and third-party exceptions. Use it for statistical/research purposes, review current terms, attribute FAO, and never imply endorsement. Do not republish raw source files as project artifacts. Cite FAO with the catalogue revision year and access date recorded by the pilot.

## Usage

Download the normalized producer-price archive from FAOSTAT and preserve it locally. Run:

```sh
openharvest-faostat 'Prices_E_All_Data_(Normalized).zip' --as-of-year 2026
```

The report contains a checksum, area and item code counts, annual/monthly counts, classifications, flags, unit distributions and candidate data-quality findings. A repeated key refers to area/item/element/year/month; no claim of a confirmed duplicate source error is made. Blank values, unusual prices and unexpected units require manual interpretation. An area may be a regional aggregate and must not be counted as a country without a country-code crosswalk.

The workflow downloads a bounded public archive and emits an aggregate JSON summary. It does not upload or commit the original dataset. The archive and row limits fail closed rather than silently truncate. This is an exploratory research audit, not a live price service or independently validated research result. The exact input snapshot must be retained by a researcher if reproducing a historical result, since the provider may replace archives in place.

## Current pilot status

The previous WFP Kenya pilot failed at HDX metadata retrieval with HTTP 403. The provider's restrictions were not bypassed. The FAOSTAT workflow is a separate experiment using a different public source. Its corrected run succeeded on 13 December 2026: 1,319,583 observations, catalogue row count matched, and 56 nonpositive producer-price candidates. See the [exploratory report](../reports/faostat-2026-12-13.md) and [JSON summary](../reports/faostat-2026-12-13.json). These are automated review candidates, not verified defects; domain expert review remains outstanding.

The official JSON catalogue nests entries under `Datasets.Dataset`. The pilot checks the PP entry and official archive URL, records the catalogue hash and advertised row count, and reports whether it matches the downloaded archive. A mismatch requires review (for example, a source revision between requests); it is not proof of corruption.

For the next stage, see the [pinned-snapshot nonpositive-price review](faostat-review.md). This preserves source categories, verifies the baseline archive fingerprint and emits an aggregate follow-up summary.
