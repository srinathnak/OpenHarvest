# Agricultural research dashboard

The static dashboard uses only published aggregate results and no third-party runtime resources. It has no database, no telemetry, and does not expose record-level data. The element filter and candidate count/share selector are independent because the source summaries do not support arbitrary joint filtering.

## Run locally

From the repository root:

```sh
python scripts/build_dashboard.py --check
python -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8765. Stop the server with Ctrl+C. The HTML also works from a local folder without a server. The dashboard's reports link to GitHub; an internet connection is needed to follow external links.

## Publish via GitHub Pages

Repository administrator: open **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/docs**, and save. Confirm the deployment before sharing the published URL. This repository does not automatically change Pages settings. Public repositories can use GitHub Pages subject to GitHub's terms and limits.

## Maintenance

To update the static payload after reviewing and publishing new aggregates, update the pinned input paths in `scripts/build_dashboard.py`, run the generator, review the diff, and run the tests. Do not use a report with local candidate records. The current site presents only the 13 December 2026 historical snapshot, not live market prices.

This is a research presentation interface, not a farmer price recommendation engine. Independent expert review remains necessary.

## Visual identity and browser verification

The agricultural editorial design uses original SVG fieldscape and wheat-mark artwork stored under `docs/assets/`, system fonts, and locally hosted CSS and JavaScript. No external images, trackers, fonts or runtime libraries are loaded. The design is informed by the clear source-oriented organization of the FAO market and trade portal and its FPMA tool; no code, branding or assets are copied. Browser checks in `.github/workflows/dashboard-browser.yml` use Playwright as a development-only dependency to test desktop/mobile rendering, research filters and horizontal overflow and capture screenshots. Results remain pending until the workflow completes.
