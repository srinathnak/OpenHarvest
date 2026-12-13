# OpenHarvest public pilot: user testing

Goal: learn whether the existing website helps real agricultural researchers, students, data maintainers and interested farmers understand or check data. This is a proposed evaluation, not completed research or a claim of adoption.

## Recruit

Invite five willing participants through genuine personal contacts, relevant university groups or communities where feedback requests are permitted. Explain that the project is free, experimental and AI-assisted. Participation is voluntary; no reward tied to stars, forks, positive reviews or contributions. Obtain permission before quoting feedback. Do not collect names, contact details, exact farm locations or private data in a public issue.

## Give one task without coaching

| Task | Evidence of completion |
|---|---|
| Check the sample agricultural CSV | Finds the error and understands that warnings are not proof of a defect |
| Compare the two sample CSVs | Locates a changed identifier and explains why it matters |
| Find India or the UK in the Atlas | Distinguishes archive coverage from recent price availability |
| Explore a historical series | Selects a crop and currency, interprets missing years correctly |
| Find a support price in a preferred language | Distinguishes MSP from an actual mandi sale |

Ask what they expected before the task. Observe without steering. Record only task outcome (completed / completed with help / not completed), approximate minutes, confusing wording, technical blockers, desired improvement and device/browser category if voluntarily supplied. A small sample is not representative.

## Record and act

Use the [feedback template](https://github.com/srinathnak/OpenHarvest/issues/new?template=usability-feedback.md) for voluntary public feedback. Participants can also share a sanitized summary privately with the maintainer. Reproduce bugs with public or synthetic examples and prioritize blockers before major new features.

Pilot targets: five genuine participants, three distinct tasks attempted, no unresolved critical usability failures before a broader launch, and one independent agricultural-domain review of [research issue #1](https://github.com/srinathnak/OpenHarvest/issues/1). These are goals, not achieved outcomes. Record negative feedback as well as positive. No usage tracking is installed.

## Invitation (send individually, where appropriate)

I'm building OpenHarvest, a free open-source agricultural data observatory and CSV-quality toolkit. Would you be willing to try one task and tell me what works or doesn't? It takes about five minutes. You can use built-in sample data, so no private files are needed: https://srinathnak.github.io/OpenHarvest/. Here's the [quick-start guide](https://github.com/srinathnak/OpenHarvest/blob/main/docs/quick-start.md). Feedback is optional; no registration is needed to explore.

## Developer integration pilot

The first PyPI prerelease is available. Use the [five-minute integration demo](integration-pilot.md) as a starting point, then invite a willing researcher or developer to test an actual, permissioned CSV export workflow. Capture whether installation succeeded, the schema fit, findings were useful, and the tool was integrated into recurring work. Collect only sanitized, voluntary feedback via the [integration template](https://github.com/srinathnak/OpenHarvest/issues/new?template=integration-feedback.md). Distinguish a demo run from an actual integration; neither a GitHub star nor an automated package download is adoption evidence. Seek at least one genuine recurring integration as a pilot goal, not a claimed result.
