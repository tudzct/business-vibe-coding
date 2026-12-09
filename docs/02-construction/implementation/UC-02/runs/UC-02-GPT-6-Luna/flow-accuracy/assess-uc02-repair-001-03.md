# Flow accuracy: assess-uc02-repair-001-03

Status: scored
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:8d66e7a53268e955790d5e8c72e37344450e3bddbad7273c351386e282268417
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

- obs-bf1-repair-001-03 / BF-1: 2026-12-09T10:06:53.817756+07:00 to 2026-12-09T10:06:53.817756+07:00; completed; entry Opened the UC-02 pre-join page with a valid session link.; end JoinedSession displayed the live camera video, participant identity and microphone state.
  1. Entered a display name and enabled the camera during preview. -> The preview camera became active. (entry)
  2. Selected Go Live. -> The join completed and JoinedSession rendered. (BF-1.1, BF-1.2)
  3. Inspected the joined participant tile. -> Live camera video, participant identity and microphone state were visible. (BF-1.3, BF-1.4, terminal_outcome)
- obs-af1-repair-001-03 / AF-1: 2026-12-09T10:06:53.817756+07:00 to 2026-12-09T10:06:53.817756+07:00; completed; entry Opened the UC-02 pre-join page with a valid session link.; end Updated preview selections were submitted and reflected on JoinedSession.
  1. Changed display name and camera/microphone preview selections before joining. -> The updated preview controls were active. (entry, branch)
  2. Selected Go Live with the updated selections. -> The join completed using the updated selections. (AF-1.1a, AF-1.1b, branch)
  3. Inspected the joined participant tile. -> The updated selections rendered in JoinedSession. (terminal_outcome)
- obs-ef1-repair-001-03 / EF-1: 2026-12-09T10:06:53.817756+07:00 to 2026-12-09T10:06:53.817756+07:00; completed; entry Opened the UC-02 pre-join page for an ENDED session.; end The client displayed the 409 recovery alert and preserved the pre-join preview state.
  1. Selected Go Live for the ENDED session. -> The join request was rejected with HTTP 409. (entry, branch)
  2. Inspected the error state. -> The alert stated `The session cannot be joined`. (EF-1.3a, branch)
  3. Inspected the preserved preview state. -> The pre-join preview input remained available. (EF-1.3b, terminal_outcome)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
