# Agricultural research dashboard

The static dashboard uses only published aggregate results and no third-party application libraries. It has no database, no telemetry, and does not expose record-level data. The element filter and candidate count/share selector are independent because the source summaries do not support arbitrary joint filtering.

## Run locally

From the repository root:

```sh
python scripts/build_dashboard.py --check
python -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8765. Stop the server with Ctrl+C. The HTML also works from a local folder without a server. The dashboard's reports link to GitHub; an internet connection is needed to follow external links.

## GitHub Pages deployment

The site is deployed at https://srinathnak.github.io/OpenHarvest/ using `main` and `/docs`. If a repository administrator needs to restore the deployment: open **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/docs**, and save. Confirm the deployment before sharing the published URL. This repository does not automatically change Pages settings. Public repositories can use GitHub Pages subject to GitHub's terms and limits.

## Maintenance

To update the static payload after reviewing and publishing new aggregates, update the pinned input paths in `scripts/build_dashboard.py`, run the generator, review the diff, and run the tests. Do not use a report with local candidate records. The current site presents only the 13 December 2026 historical snapshot, not live market prices.

This is a research presentation interface, not a farmer price recommendation engine. Independent expert review remains necessary.

## Visual identity and browser verification

The approved agricultural design uses harvest yellow, royal blue and leaf green, original local SVG artwork, and Bricolage Grotesque / Figtree from Google Fonts with local system-font fallbacks. Fonts are the only externally requested page resources; no analytics, external images or third-party JavaScript are included. The dashboard remains usable with fonts blocked or offline. The checksum is available in an expandable verification card with an optional copy button. The design is informed by the clear source-oriented organization of the FAO market and trade portal and its FPMA tool; no code, branding or assets are copied. Browser checks in `.github/workflows/dashboard-browser.yml` use Playwright as a development-only dependency to test desktop/mobile rendering, research filters and horizontal overflow and capture screenshots. Browser checks also verify that the checksum starts collapsed, expands correctly, and is available without external fonts.

See [the approved design system](design-system.md) and [Data Lab](data-lab.md) for the shared visual language and new local CSV tools.
