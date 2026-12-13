# Market Watch national sources — 13 December 2026

## UK: verified dated Defra CSV

The [successful extraction](https://github.com/srinathnak/OpenHarvest/actions/runs/49127435376) downloaded the official November 26, 2026 Agricultural Price Index release (2020 = 100). The raw CSV was fingerprinted and parsed with strict schema, unique selected series/month keys and numeric validation. Source: https://assets.publishing.service.gov.uk/media/6b06dca6c29db7468056c008/API_20261126.csv.

| Measure | Result |
|---|---:|
| Source records examined | 16,026 |
| Selected monthly observations | 198 |
| Selected series | 6 |
| Months per selected series | 33 |
| Blank selected index values | 0 |

Each of six series contains every month from January 2024 to September 2026. Categories: wheat, barley, oats, potatoes, all agricultural outputs, all agricultural inputs. The original lexical index values are preserved. The interface rounds the headline for readability; the table and JSON retain the exact strings. These are relative indices, not monetary prices. Defra uses proxy measures and varying geographic coverage in some cases. UK is not England-only.

Source SHA-256: `aa595255156465b03cfb8ec532c4a4c6d4b0f90886e819ff2373f06eee4b3653`. Retrieved: 2026-12-13T15:24:11.751046+00:00. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Provider: Department for Environment, Food & Rural Affairs. [Publication and methodology](https://www.gov.uk/government/statistics/agricultural-price-indices). No endorsement implied.

## India: policy schedule and local wholesale tool

The MSP data transcribe 17 Kharif crop/grade prices for 2026–27 and six Rabi crops for each of 2026–27 and announced 2027–28 (29 numeric policy values) from the official PIB releases listed in [Market Watch source guide](../docs/market-watch.md). These are not realized market transactions. The AGMARKNET importer accepts user-downloaded files and flags review candidates. It has been exercised only with synthetic fixtures; no verified hosted Indian wholesale snapshot or registered API credential is available. No automatic collection is configured.

Each national measure is presented separately. Code is MIT licensed; provider data remain subject to their respective terms.
