# OpenHarvest website design system

Approved design direction: use the current visual identity for new pages and components, unless the maintainers explicitly approve a redesign.

- Harvest yellow #ffcf3f for hero areas and emphasis; deep navy #14213d for text and primary buttons; royal blue #1d3a8a for evidence/statistics; leaf green #1f7a4d for validation and agricultural accents; pale green #f3f7f4 background; soil #a4471f for caution.
- Shared typography and variables in docs/dashboard.css: Bricolage Grotesque headings, Figtree body, local system fallbacks. Google Fonts are optional external styling resources, never required for operation.
- Reuse the wheat logo, original agricultural fieldscape, rounded panels, pill buttons, responsive grid and readable section labels. No generic AI imagery or unverified metrics. Favor agriculture-specific terminology, real research and original/licensed imagery.
- Preserve keyboard navigation, focus styles, reduced-motion behavior, readable contrast, mobile overflow checks and meaningful labels. Use clear plain-language findings; keep technical verification available in expandable details.
- Keep validation local by default. Distinguish source observations, review candidates and actual confirmed defects. No fictional live prices or unsupported claims of endorsement. New features should link to source and limitations.

Data Lab extends the shared CSS, rather than replacing the approved homepage theme.

Crop Explorer and Harvest Atlas also reuse the shared approved visual system. Geographic maps include source attribution, an accessible searchable table and explicit unmatched/coverage states. Never imply complete country coverage or combine local currency, USD and price indices.

Market Watch also uses the same shared styling. National sources must label price measures, reporting dates and units; do not combine support prices, actual wholesale prices and indices.

Localization: preserve the approved palette, original field artwork, and card/button design. Use script-appropriate typography with readable line heights. Native-language pages declare their language, preserve original source values, and explicitly label English-only tools. See [localization guide](localization.md).

The nine-language selector uses native language names and an accessible disclosure. Preserve script-appropriate typography and bidirectional text isolation for RTL languages. Use localized display grouping without changing numerical source values. Maintain translated presentation content through the localization catalog and generator.

Homepage onboarding: use task-oriented cards and a clear primary action rather than repeated full-width promotional panels. Preserve the approved hero, shared colors, typography and research sections. Feedback links must make public visibility and privacy clear. Keep tool cards keyboard accessible and usable without JavaScript.
