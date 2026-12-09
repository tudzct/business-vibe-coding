---
artifact_type: bug-fixing-sub-prompt
uc_id: "UC-01"
run_id: "UC-01-GPT-5.6-TERRA"
repair_index: 2
defect_id: "DEF-UC01-02"
defect_fingerprint: "sha256:bfdf7a5648d55eede49d0272fad774bc17964a5913fce40000493133e45638b3"
source_revision: "sha256:30dd9485531ac771edf5ffddad3df9e2ebfc14c019ee99f70b7d89592d418927"
---

# Repair 2 — Keep VIEWER preview media muted

## Evidence

Evidence items for `DEF-UC01-02`:

### Defect Summary

- Category: `business_rule`
- Description: `PreviewService.prepare` ignores `command.role === 'VIEWER'`, so successful media requests may enable camera or microphone. The UI also leaves the media toggles active for VIEWER.
- Reproduction steps:
  1. Open `?role=VIEWER&participantKey=af1-viewer-01`.
  2. Click Enable microphone in the bottom control bar.
  3. Observe the control become Mute microphone with `aria-pressed="true"` and the preview report Microphone on.

### Evidence 1

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-AF1-001/af1-viewer-unmuted-mic.png`
- Lines: N/A
- Locator: VIEWER preview for `?role=VIEWER&participantKey=af1-viewer-01`
- Defect finding: The screenshot shows an active blue microphone control and an unmuted microphone badge for VIEWER.
- Content: Browser screenshot shows the microphone toggle active and the preview tile microphone indicator unmuted.

### Evidence 2

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-AF1-001/runtime-trace.md`
- Lines: N/A
- Locator: `OBS-UC01-AF1-001 step 3`
- Defect finding: Clicking Enable microphone as VIEWER changed the state to Microphone on.
- Content: Runtime trace records `Mute microphone`, `aria-pressed="true"`, and `Microphone on` after the click. The observation recorded zero XHR/fetch/API calls and zero console errors.

### Evidence 3

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-5.6-TERRA/flow-accuracy/evidence/flow-initial-uc-01-gpt-5.6-terra/OBS-UC01-BF1-001/bf1-viewer.png`
- Lines: N/A
- Locator: VIEWER pre-join UI for `?role=VIEWER&participantKey=viewer-key-01`
- Defect finding: Camera and microphone toggle buttons are enabled for VIEWER.
- Content: Browser screenshot shows the VIEWER pre-join screen with both media controls enabled.

### Evidence 4

- Source file: `finalsource/fe/src/services/previewService.ts`
- Lines: N/A
- Locator: `PreviewService.prepare`
- Defect finding: `command.role` is not checked, so successful media requests can produce enabled flags for VIEWER.
- Content: The inspected service requests hardware when the request flags are true and sets `cameraEnabled` / `microphoneEnabled` on granted, available devices; the role is not used to prevent this.

## Required correction

Enforce BR-RJPP-02: for `command.role === 'VIEWER'`, `PreviewService.prepare` must not request or activate camera or microphone streams and must always return `cameraEnabled: false` and `microphoneEnabled: false`. Keep VIEWER media controls muted and non-activating in `App.tsx`. Preserve the other role behavior and client-local preview flow.

## Scope

- Known affected files: `finalsource/fe/src/services/previewService.ts`, `finalsource/fe/src/App.tsx`
- Affected targets: BR-RJPP-02; BF-1 steps BF-1.4 and BF-1.5; AF-1 step AF-1.3b; Microphone toggle button, Camera toggle button, Video preview tile.

## Completion

Report changed files, verification evidence, and reassessment of BR-RJPP-02, BF-1 steps BF-1.4/BF-1.5, and AF-1 step AF-1.3b. Preserve first-pass evidence without overwriting it.
