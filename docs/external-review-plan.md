# Independent-of-implementation review plan (AI-assisted)

The project has already passed its existing core and browser checks. Use a separate reviewer/agent to challenge assumptions, not produce artificial contributors or favorable testimonials. AI-assisted review is not a substitute for human domain review or external adoption.

## Read-only review task

Review the public repository https://github.com/srinathnak/OpenHarvest at a recorded commit SHA. Install from a local clone, build distributions, run existing tests, and try three additional synthetic edge cases for CSV parsing, unique keys and explicit agricultural units. Inspect whether API results and docs match; check that input files are unchanged, and warnings do not imply confirmed source errors. Review source archive scope and package metadata. Return a concise report with reproducible commands, expected vs actual behavior, exact paths/lines, severity and proposed fixes. Separate verified failures from hypotheses. Do not push commits, submit PRs/issues, publish packages, sign up for services or alter the website.

## Second task, only if useful

Compare OpenHarvest's data validation purpose with established open-source data-quality or agricultural tools. Cite official sources and identify one specific unsolved workflow that researchers would adopt. Return evidence, not speculative product claims, outreach lists or artificial adoption metrics.

Human pilot testing and independent agricultural interpretation remain essential.
