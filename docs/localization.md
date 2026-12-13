# Multilingual access

OpenHarvest provides nine language options: English, Simplified Chinese (简体中文), Hindi (हिन्दी), Spanish (Español), Arabic (العربية), French (Français), Bengali (বাংলা), Portuguese (Português; Brazilian formatting) and Telugu (తెలుగు). All five primary English pages and eight localized overviews provide a native-language selector that works without JavaScript. Arabic uses a right-to-left document layout; numbers and original English source names are isolated as left-to-right content. The existing yellow, navy and green styling is retained, with optional Noto fonts and script-specific fallbacks.

The overviews explain the agricultural tools, coverage, research findings and limitations. India MSP tables are searchable in the selected language or English. Source values and original English names are preserved; displayed numbers use locale-appropriate grouping with Latin digits, and original data files are shared. No values are copied into the translation catalog. Advanced tools, original reports, input headers and JSON exports remain in English; localized links identify this. Initial translations are AI-assisted and await native-speaker and agricultural terminology review. No automatic translation API, tracking or cookie is used. AGMARKNET API retrieval remains inactive.

## Language order

The catalog and menu follow descending estimated total speakers (first and second language combined) among supported languages, based on [Ethnologue 2026](https://www.ethnologue.com/insights/ethnologue200/) and its [published ranking summary](https://en.wikipedia.org/wiki/List_of_languages_by_total_number_of_speakers). Simplified Chinese uses the Mandarin/Standard Chinese estimate; Arabic uses Modern Standard Arabic rather than summing spoken varieties. The catalog's key order is the source of truth. Update it when adding a language and regenerate the shared menu, alternate links and dictionary. Estimates are not site usage metrics and may change between editions.

## Maintain translations

`locales/catalog.json` holds language names, paths, labels, dynamic translations and the static presentation copy for the six new pages. Existing Telugu and Hindi static content remains in its original HTML pages; their dynamic labels are in the same catalog. Use `node scripts/build_locales.cjs` to generate the new overview pages, shared language picker/alternate links and dynamic dictionary. Run `node scripts/build_locales.cjs --check` to check freshness. Do not edit generated new pages directly; edit the catalog and regenerate. Preserve all data limitations, units, values, source names and dates. Crop names may have regional variations; invite corrections with references. For new languages supply full translated copy, dynamic crop/variety mappings and test native search and layout. Do not merely change the language tag.

Run `node --test tests/locales.test.cjs` and the dashboard browser workflow. Browser checks cover all eight localized overviews at desktop and mobile widths, native crop searches, original source values, language selection, RTL direction and horizontal overflow with optional fonts blocked. Script rendering still depends on available fonts.

### Cached language pages

Language menu links carry a `langrev` query parameter to distinguish releases of the navigation from older browser/CDN cache entries. Canonical and alternate URLs remain unchanged. If the language navigation changes, bump `LANGUAGE_REVISION` in `scripts/build_locales.cjs` and regenerate the pages. Regression tests switch directly between Hindi, Telugu, Spanish and English. Cache-busting links do not guarantee that a deployment has completed; check Pages deployment status separately.
