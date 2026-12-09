# Flow accuracy: flow-initial-uc-01-gpt-5.6-terra

Status: repair_required
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:30dd9485531ac771edf5ffddad3df9e2ebfc14c019ee99f70b7d89592d418927
Flow accuracy: 33.333333%
Flow error: 66.666667%
Evaluated coverage: 100.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 33.333333% to 33.333333%

Flows: 1 correct, 2 incorrect, 0 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | incorrect | DEF-UC01-01, DEF-UC01-02, DEF-UC01-03 | 0 |
| AF-1 | alternative | incorrect | DEF-UC01-02, DEF-UC01-03 | 0 |
| EF-1 | exception | correct |  | 0 |

{"category": "environment", "affected_targets": ["EF-1"], "reason": "MEDIA_PERMISSION_AVAILABLE_CANNOT_SIMULATE_DENIAL: The webview browser runtime grants getUserMedia automatically and provides no permission-revocation or media-mock API.", "impact": "EF-1 runtime execution reached the media request step with auto-granted access; EF-1 (4a/4b) is evaluated via conclusive static inspection of previewService.ts and App.tsx."}

## Observation trace

- OBS-UC01-BF1-001 / BF-1: 2026-12-09T10:10:21Z to 2026-12-09T10:10:52Z; completed; entry http://127.0.0.1:8080/; end Pre-join UI rendered for all 4 roles with zero backend requests, but empty/55-char displayName left CTA active and PreviewService.prepare ignores displayName and VIEWER mutedness.
  1. Open http://127.0.0.1:8080/ and inspect initial DOM, controls, and role defaults. -> Rendered Get Started / You are the first to join / Go Live with enabled buttons (confirming generated participantKey) and muted preview. (entry, BF-1.1, BF-1.2)
  2. Enter "Alice Tran" and click Go Live. -> Avatar updated to AT; clicking Go Live triggered 0 API requests and stayed on pre-join screen. (BF-1.3, BF-1.4, BF-1.5)
  3. Test blank name and 55-character name ("A"*55) with Go Live. -> Input had no maxLength (accepted 55 chars); Go Live stayed enabled for blank and >50-char names; PreviewService.prepare ignores displayName for isReadyToJoin. (BF-1.3, BF-1.4, BF-1.5)
  4. Verify ?role=VIEWER, ?role=HOST, and ?role=STAGE_PARTICIPANT query mappings. -> HOST rendered Go Live; VIEWER and STAGE_PARTICIPANT rendered Join Now; VIEWER mic/camera controls remained enabled. (BF-1.1, BF-1.2, terminal_outcome)
- OBS-UC01-AF1-001 / AF-1: 2026-12-09T10:11:07Z to 2026-12-09T10:11:19Z; completed; entry http://127.0.0.1:8080/?role=BROADCASTER&participantKey=af1-key-01; end Broadcaster mic menu updated selection to Bose Microphone; VIEWER Enable microphone click unmuted microphone (Microphone on, aria-pressed=true).
  1. Open ?role=BROADCASTER&participantKey=af1-key-01 and expand Choose microphone menu. -> Displayed 3 microphone options with first item selected. (entry, BF-1.1, BF-1.2, AF-1.3a)
  2. Select Bose Microphone and reopen menu to verify selection state. -> Menu closed and reopened with Bose Microphone aria-selected=true. (branch, AF-1.3a, AF-1.3b)
  3. Open ?role=VIEWER&participantKey=af1-viewer-01 and click Enable microphone. -> Microphone unmuted ("Mute microphone", aria-pressed=true, "Microphone on"), violating BR-RJPP-02. (AF-1.3a, AF-1.3b, terminal_outcome)
- OBS-UC01-EF1-001 / EF-1: 2026-12-09T10:11:25Z to 2026-12-09T10:11:42Z; incomplete; entry http://127.0.0.1:8080/?role=BROADCASTER&participantKey=ef1-key-01; end getUserMedia auto-granted mic and camera in webview; permission denial could not be simulated in webview runtime.
  1. Open ?role=BROADCASTER&participantKey=ef1-key-01. -> Pre-join interface rendered in muted state. (entry, BF-1.1, BF-1.2)
  2. Click Enable microphone and Turn camera on to attempt permission prompt. -> Webview granted real device access immediately (Microphone on, live Camera preview); no denial occurred. (EF-1.4a)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
