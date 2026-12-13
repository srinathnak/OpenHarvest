# Harvest Atlas

The Atlas examines all area codes and counts records in the same pinned FAOSTAT Agricultural Producer Prices archive previously audited. Coverage counts include prices and indices, not crop production. Select annual, monthly or selected cereal price counts. Years show any archive record for the area, not complete coverage of every crop. The three cereal price elements are kept separate. England search aliases United Kingdom; UK data do not represent England separately.

## Reproduce

Run `python -m scripts.build_global_coverage --archive /path/to/matching.zip` or the Global coverage and cereal extraction workflow. The extractor verifies the original archive SHA-256, total row count and distinct area codes. It collects per-area counts, years, item-code counts and selected annual price counts. No estimates or currency conversions. Published data are reviewed and committed separately.

Map geometry is derived from Natural Earth 1:110m Admin 0 Countries, public domain, via https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson (source Git blob 1e6ab74c7042f97013be69ceec798be8e1aff27d). Geometry is projected equirectangularly and coordinates rounded to one tenth of a display unit. Matching prefers the source M49 code and Natural Earth ISO numeric code, then exact names or explicit aliases; ambiguous/unmatched areas are not guessed. All source areas are searchable regardless of map match. Small islands may not appear at this map scale. Boundaries are cartographic, not an endorsement or geopolitical position. See https://www.naturalearthdata.com/about/terms-of-use/.

FAO source data remain subject to CC BY 4.0 and FAO database terms/third-party exceptions, including attribution and no commercial promotion or implied endorsement. See https://www.fao.org/contact-us/terms/db-terms-of-use/. OpenHarvest is an independent noncommercial research project. The raw archive is not redistributed.

Verified results: [global coverage report](../reports/global-coverage-2026-12-13.md). National source links are informational only; market and index measures are not mixed into FAOSTAT price series.
