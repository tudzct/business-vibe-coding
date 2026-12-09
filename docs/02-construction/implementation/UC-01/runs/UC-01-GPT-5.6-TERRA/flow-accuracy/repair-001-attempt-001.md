# Flow accuracy: repair-001-attempt-001

Status: not_evaluable
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:aabdc1dad7439bf3b6835c716d660bf5b2db97bdaf2d3cc8f126ddb0f406a31b
Flow accuracy: N/A
Flow error: N/A
Evaluated coverage: 0.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 0.0% to 100.0%

Flows: 0 correct, 0 incorrect, 3 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | not_evaluable | Participant-key generation and reuse are not observable in the rendered interface. A connected completion observation is not available. | 0 |
| AF-1 | alternative | not_evaluable | The required media-control transition was not observed. No media-control transition was observed. Media-control behavior was not exercised. A connected completion observation is not available. | 0 |
| EF-1 | exception | not_evaluable | No denied/unavailable media request was made. The exception branch was not reached. The denied-device branch was not reached. A connected completion observation is not available. | 0 |

{"category": "missing_evidence", "affected_targets": "BF-1.1, BR-RJPP-04", "reason": "The UI did not expose the internally generated participant key or demonstrate its session reuse.", "impact": "Participant-key generation and reuse cannot be concluded from this runtime observation."}
{"category": "application", "affected_targets": "AF-1, BR-RJPP-02", "reason": "This attempt verifies display-name readiness and did not activate VIEWER media controls; the fixed VIEWER-muted repair prompt is processed later.", "impact": "The VIEWER media transition and service-level no-request invariant remain unverified in this attempt."}
{"category": "missing_evidence", "affected_targets": "EF-1, BR-RJPP-05, BR-RJPP-06", "reason": "The denied/unavailable-device branch was not entered because no media request was initiated.", "impact": "Permission failure handling and denied-device media states cannot be concluded from this attempt."}
{"category": "missing_evidence", "affected_targets": "BR-RJPP-01, BR-RJPP-07", "reason": "This attempt's fixed prompt and visible runtime plan do not provide the requirements needed to assess these rules.", "impact": "These business-rule verdicts remain not evaluable in this attempt."}

## Observation trace

- OBS-REPAIR-001-BF1-001 / BF-1: 2026-12-09T17:41:50.102444+07:00 to 2026-12-09T17:41:50.102444+07:00; incomplete; entry http://127.0.0.1:8080/; end The pre-join screen remained open with Alice Tran displayed, Go Live enabled, and camera and microphone still off.
  1. Opened the default pre-join route and inspected the accessible interface. -> Go Live was disabled while the name was empty; the microphone was muted and camera preview unavailable. (entry)
  2. Entered blank whitespace, 50 trimmed characters, 50 trimmed characters with trailing whitespace, 51 trimmed characters, and a valid name. -> The CTA remained disabled for blank and 51-character trimmed names and enabled for valid names, including a 50-character trimmed name with surrounding input whitespace. (BF-1.3, BF-1.5)
  3. Clicked Go Live with the valid name Alice Tran. -> The UI remained on the pre-join screen with the valid name and enabled CTA; media remained off. (BF-1.4, BF-1.5, terminal_outcome)
- OBS-REPAIR-001-AF1-001 / AF-1: 2026-12-09T17:41:50.102444+07:00 to 2026-12-09T17:41:50.102444+07:00; incomplete; entry http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer; end VIEWER pre-join interface visible, with media off; no toggle was activated.
  1. Opened the VIEWER route and inspected the controls without activating media. -> Join Now, Microphone muted, Camera preview unavailable, Enable microphone, and Turn camera on were visible. (entry)
- OBS-REPAIR-001-EF1-001 / EF-1: 2026-12-09T17:41:50.102444+07:00 to 2026-12-09T17:41:50.102444+07:00; incomplete; entry http://127.0.0.1:8080/; end Pre-join screen visible and no permission dialog present; denied-device branch not reached.
  1. Opened the default route and observed the interface without requesting media. -> No permission dialog was present; the denied/unavailable-device branch was not entered. (entry)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
