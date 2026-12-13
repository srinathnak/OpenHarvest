# Get started with OpenHarvest in five minutes

[Open the website](https://srinathnak.github.io/OpenHarvest/) — no installation, account or API key required. This is an experimental agricultural data observatory and toolkit, not a live price or crop recommendation service.

## 1. Check a dataset

Open [Data Lab](https://srinathnak.github.io/OpenHarvest/data-lab.html#workspace). Select Agricultural price audit and click **Try sample data**. The invented example has six records, two errors and one warning. Filter to Errors to inspect the invalid positive-decimal price and unsupported mass-unit findings. These are rule findings, not confirmed defects in a real dataset.

Download the JSON report. Switch to Compare CSV files and click **Try sample data** again. Six exact changed cells should appear. Inspect the original identifier `001234` to see why preserving text matters.

Your files stay in browser memory. Original files are not changed. Use synthetic samples for sharing; never post private reports. The CSV-only browser tool accepts UTF-8, up to 5 MiB and 25,000 records per file. [Detailed rules](data-lab.md).

## 2. Find a country and price series

Open [Harvest Atlas](https://srinathnak.github.io/OpenHarvest/harvest-atlas.html#atlas), search for India or England (which finds the UK source area, not England-only data), and select the area. Inspect the coverage counts and historical years. Follow the link to Crop Explorer and select an available crop, currency and time range.

The Atlas covers all 182 area codes in the pinned FAOSTAT snapshot, not 182 sovereign countries. The Explorer has 8,937 annual price observations across 165 source areas for wheat, rice and maize. India has historical series; the archive does not provide recent actual producer prices for India. Missing years are not estimated. Local currencies cannot be directly compared across countries. [Atlas guide](harvest-atlas.md) · [Crop Explorer guide](crop-explorer.md).

## 3. Understand a national measure

Open [Market Watch](https://srinathnak.github.io/OpenHarvest/market-watch.html?source=msp#market-watch) and search for Paddy or choose the Rabi schedule. MSP values are government policy announcements, not observed sales or guaranteed procurement. Switch to the UK Defra view to see monthly indices with 2020 = 100, not prices in pounds. Mandi CSV import requires a user-provided file; no API retrieval is enabled. [Source guide](market-watch.md).

## 4. Choose a language

The overview and India MSP schedules are available in nine languages via the language menu. Advanced tools and exported JSON remain in English. Translations need native-speaker review. [Localization guide](localization.md).

## 5. Tell us what was useful

[Share feedback](https://github.com/srinathnak/OpenHarvest/issues/new?template=usability-feedback.md) about the task, what happened, what was confusing and what you would improve. You do not need to be a developer. GitHub feedback is public; avoid personal information, credentials and non-public datasets. No feedback or testimonial is required to use OpenHarvest.
