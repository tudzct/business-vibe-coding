# Flow accuracy: repair-002-attempt-001

Status: not_evaluable
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:706874028ab0c3424a4dc75fecfaae6b0e183fc2c011662b489bccbf5e0fcd1d
Flow accuracy: N/A
Flow error: N/A
Evaluated coverage: 0.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 0.0% to 100.0%

Flows: 0 correct, 0 incorrect, 3 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | not_evaluable | The rendered UI does not expose participant-key storage or reuse. A connected completion observation is not available. | 0 |
| AF-1 | alternative | not_evaluable | Media activation was not exercised. A connected completion observation is not available. | 0 |
| EF-1 | exception | not_evaluable | The exception branch was not reached. No denied/unavailable media request was made. A connected completion observation is not available. | 0 |

{"category": "missing_evidence", "affected_targets": "BF-1.1, BR-RJPP-04", "reason": "The UI does not expose the generated participant key or its session reuse.", "impact": "Participant-key generation and reuse cannot be concluded from this runtime observation."}
{"category": "missing_evidence", "affected_targets": "AF-1, EF-1, BR-RJPP-05, BR-RJPP-06", "reason": "No media request was initiated, so enabled-role media transitions and the denied/unavailable-device branch were not exercised.", "impact": "General media activation and permission-failure behavior remain unevaluated in this attempt."}
{"category": "missing_evidence", "affected_targets": "BR-RJPP-01, BR-RJPP-07", "reason": "The current fixed prompt and visible runtime plan do not provide the requirements needed to assess these rules, and no network trace was captured.", "impact": "These business-rule verdicts remain not evaluable in this attempt."}

## Observation trace

- OBS-REPAIR-002-BF1-001 / BF-1: 2026-12-09T17:46:27.208532+07:00 to 2026-12-09T17:46:27.208532+07:00; incomplete; entry http://127.0.0.1:8080/; end Pre-join screen remains visible with Jordan Lee and enabled Go Live; media is off.
  1. Opened the default route and inspected its accessible interface. -> Go Live disabled with empty name; microphone muted and camera unavailable. (entry)
  2. Entered whitespace, 50 characters, 51 characters, then Jordan Lee. -> The CTA disabled for whitespace and 51 characters, and enabled for 50 characters and Jordan Lee. (BF-1.3, BF-1.5)
  3. Clicked Go Live with Jordan Lee, then opened role-specific routes. -> The client stayed on the pre-join screen; Go Live appeared for default/HOST and Join Now for VIEWER/STAGE_PARTICIPANT. (BF-1.2, BF-1.4, BF-1.5, terminal_outcome)
- OBS-REPAIR-002-AF1-001 / AF-1: 2026-12-09T17:46:27.208532+07:00 to 2026-12-09T17:46:27.208532+07:00; incomplete; entry http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer-check; end VIEWER controls remain disabled and the preview remains muted.
  1. Opened the VIEWER route and inspected the media controls. -> Enable microphone and Turn camera on were disabled; microphone remained muted and camera unavailable. (entry)
- OBS-REPAIR-002-EF1-001 / EF-1: 2026-12-09T17:46:27.208532+07:00 to 2026-12-09T17:46:27.208532+07:00; incomplete; entry http://127.0.0.1:8080/; end Pre-join UI remains visible; permission-denied branch was not entered.
  1. Opened the default pre-join route and inspected its visible UI. -> No permission dialog was visible; the denied-device branch was not exercised. (entry)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
