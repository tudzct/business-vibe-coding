---
artifact_type: bug-fixing-sub-prompt
uc_id: "UC-01"
run_id: "UC-01-GPT-5.6-TERRA"
repair_index: 3
defect_id: "DEF-UC01-03"
defect_fingerprint: "sha256:08fcdee8a61e7b948a91ca7550e8d098c083157adab409b20be9ada7de45fe5c"
source_revision: "sha256:30dd9485531ac771edf5ffddad3df9e2ebfc14c019ee99f70b7d89592d418927"
---

# Repair 3 — Clear failed media requests on dismissal

## Evidence

Evidence items for `DEF-UC01-03`:

### Defect Summary

- Category: `ui`
- Description: `App.tsx` sets `requestCamera` / `requestMicrophone` true before media preparation. If access fails, Dismiss only closes the permission dialog, leaving the failed flags true. A later Go Live / Join Now repeats the denied request and reopens the dialog; a click on a still-muted toggle can invert its request flag instead of requesting access.
- Reproduction steps:
  1. Click Enable microphone or Turn camera on when permission is denied or the device is unavailable.
  2. Click Dismiss after the permission dialog opens.
  3. Click Go Live / Join Now, or click the still-muted Enable microphone toggle once.

### Evidence 1

- Source file: `finalsource/fe/src/App.tsx`
- Lines: N/A
- Locator: `preparePreview` / `toggleDevice` / Dismiss button `onClick`
- Defect finding: Failed request flags remain true and Dismiss only calls `setPermissionDialogOpen(false)`.
- Content: The inspected flow writes `nextCommand` into state before awaiting `PreviewService.prepare`. On failure, the enabled flags remain false while request flags remain true; Dismiss closes the dialog without clearing those flags. The later CTA resubmits the stale command, and the next muted toggle may switch the request flag off rather than requesting access.

## Required correction

When camera or microphone access fails, or when Dismiss is clicked, reset each failed/denied `requestCamera` or `requestMicrophone` flag in React command state to match the corresponding disabled media state. After dismissal, Go Live / Join Now must not repeat a failed request, and the next media toggle must cleanly request access. Preserve the existing Retry action and ensure it retries the intended request without stale or inverted flags.

## Scope

- Known affected files: `finalsource/fe/src/App.tsx`
- Affected targets: BF-1 step BF-1.5; AF-1 step AF-1.3b; Permission dialog Dismiss button, Microphone/Camera toggles, Go Live / Join Now CTA.

## Completion

Report changed files, verification evidence, and reassessment of BF-1 step BF-1.5 and AF-1 step AF-1.3b. Preserve first-pass evidence without overwriting it.
