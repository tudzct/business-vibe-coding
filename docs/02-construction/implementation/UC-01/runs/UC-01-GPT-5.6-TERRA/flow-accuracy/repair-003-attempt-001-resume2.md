# Flow accuracy: repair-003-attempt-001-resume2

Status: scored
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:775d2c2274f9c0b97faa7d6d469659575ca92d210a53e7f1d60d371788980d0a
Flow accuracy: 100.0%
Flow error: 0.0%
Evaluated coverage: 100.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 100.0% to 100.0%

Flows: 3 correct, 0 incorrect, 0 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | correct |  | 0 |
| AF-1 | alternative | correct |  | 0 |
| EF-1 | exception | correct |  | 0 |


## Observation trace

- OBS-REPAIR-003-BF1-001 / BF-1: 2026-12-09T18:28:11.399493+07:00 to 2026-12-09T18:28:11.399493+07:00; completed; entry http://127.0.0.1:8080/; end Valid names show the appropriate primary CTA; invalid trimmed names leave it disabled; client stays in pre-join.
  1. Opened the default route and inspected the initial accessible UI. -> Go Live appeared disabled with an empty name; media was off. (entry)
  2. Entered blank whitespace, one character, a 50-character trimmed name, and a 51-character trimmed name. -> The CTA was disabled for blank and enabled for lengths 1 and 50, then disabled for length 51. (BF-1.3, BF-1.5)
  3. Entered Taylor Kim and clicked Go Live; then opened unrecognized, VIEWER, STAGE_PARTICIPANT, and HOST routes. -> The app stayed on pre-join; observed CTA variants were Go Live for default/unrecognized/HOST and Join Now for VIEWER/STAGE_PARTICIPANT. (BF-1.2, BF-1.4, BF-1.5, terminal_outcome)
  4. Compared Session Storage key uc01.participantKey before and after reload in DevTools, and observed the Network panel while interacting and clicking Go Live. -> The key remained identical across reload; the Network panel showed zero API/backend requests. (BF-1.1, BR-RJPP-04, BR-RJPP-07)
- OBS-REPAIR-003-AF1-001 / AF-1: 2026-12-09T18:28:11.399493+07:00 to 2026-12-09T18:28:11.399493+07:00; completed; entry http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer-final; end Viewer controls remained disabled and muted; denied broadcaster requests remained off with accessible recovery.
  1. Opened VIEWER route and entered Quinn Park. -> Join Now enabled; microphone muted, camera unavailable, and both media controls disabled. (entry)
  2. Requested microphone and camera access on the default role route while both permissions were blocked. -> Each request displayed the permission dialog and left media disabled; Dismiss cleared the failed state and the next toggle requested access again. (AF-1.3a, AF-1.3b, branch, terminal_outcome)
- OBS-REPAIR-003-EF1-001 / EF-1: 2026-12-09T18:28:11.399493+07:00 to 2026-12-09T18:28:11.399493+07:00; completed; entry http://127.0.0.1:8080/; end Permission dialog was shown on denial; Dismiss and Retry worked; media stayed off.
  1. Opened the pre-join UI and observed its initial state. -> Pre-join interface and media controls were visible. (entry)
  2. Requested microphone access with the site permission blocked. -> The denied request opened the permission dialog while the microphone remained muted. (branch, EF-1.4a, EF-1.4b)
  3. Retried, dismissed, clicked Go Live, then requested media again; repeated the sequence for camera. -> Retry repeated the denied request; Dismiss closed the dialog; Go Live did not reopen it; the next corresponding toggle reopened it. The same result occurred for camera. (branch, EF-1.4a, EF-1.4b, terminal_outcome)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
