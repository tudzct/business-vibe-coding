---
artifact_type: bug-fixing-sub-prompt
uc_id: "UC-01"
run_id: "UC-01-GPT-5.6-TERRA"
repair_index: 1
defect_id: "DEF-UC01-01"
defect_fingerprint: "sha256:4784c48e1a7cd98dc000f3ca57b9a660464dc8f8937c77473e989c42c0361f24"
source_revision: "sha256:30dd9485531ac771edf5ffddad3df9e2ebfc14c019ee99f70b7d89592d418927"
---

# Repair 1 — Enforce display name readiness

## Evidence

Evidence items for `DEF-UC01-01`:

### Defect Summary

- Category: `business_rule`
- Description: `PreviewService.prepare` currently derives `isReadyToJoin` from media permissions and availability, ignoring whether `displayName` is non-null and its trimmed length is 1 through 50. `App.tsx` does not consume readiness or enforce name readiness on the pre-join CTA.
- Reproduction steps:
  1. Open the preview with an empty display name and click Go Live.
  2. Enter 55 characters and inspect input truncation and CTA enabled state.
  3. Inspect the `isReadyToJoin` calculation in `PreviewService.prepare`.

### Evidence 1

- Source file: `finalsource/fe/src/services/previewService.ts`
- Lines: N/A
- Locator: `PreviewService.prepare isReadyToJoin calculation`
- Defect finding: `isReadyToJoin` ignores `command.displayName` and instead checks device permissions and availability.
- Content: The inspected calculation combines `requestCamera`/`requestMicrophone` with granted and available device state. The audit found the result may be true for a blank or overlong name and false for a valid name when a device fails. Required readiness is `displayName != null && displayName.trim().length > 0 && displayName.trim().length <= 50`.

### Evidence 2

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-BF1-001/runtime-trace.md`
- Lines: N/A
- Locator: `OBS-UC01-BF1-001 step 3`
- Defect finding: Blank and 55-character names both left Go Live enabled, with no validation or truncation.
- Content: Runtime observation recorded an empty name and then 55 `A` characters; the CTA remained enabled in both states and the input accepted all 55 characters. No API calls occurred during the interaction.

### Evidence 3

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-BF1-001/bf1-empty-name.png`
- Lines: N/A
- Locator: Preview with blank `displayName`
- Defect finding: The empty Enter name input is shown while Go Live remains enabled.
- Content: Browser screenshot of the preview with a cleared name field and enabled blue Go Live CTA.

### Evidence 4

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-BF1-001/bf1-55chars.png`
- Lines: N/A
- Locator: Preview with 55-character `displayName`
- Defect finding: The 55-character name is accepted and Go Live remains active.
- Content: Browser screenshot after entering 55 `A` characters in Enter name; the CTA remains active.

## Required correction

Implement the BR-RJPP-03 readiness rule exactly: `isReadyToJoin` must equal `command.displayName != null && command.displayName.trim().length > 0 && command.displayName.trim().length <= 50`. Preserve trimmed boundary behavior, and make the pre-join interface reflect that readiness in the name input and Go Live / Join Now CTA. Keep media permission state from changing the name readiness result.

## Scope

- Known affected files: `finalsource/fe/src/services/previewService.ts`, `finalsource/fe/src/App.tsx`
- Affected targets: BR-RJPP-03; BF-1 steps BF-1.4 and BF-1.5; Enter name input; Go Live / Join Now primary CTA.

## Completion

Report changed files, verification evidence, and reassessment of BR-RJPP-03 and BF-1 steps BF-1.4/BF-1.5. Preserve first-pass evidence without overwriting it.
