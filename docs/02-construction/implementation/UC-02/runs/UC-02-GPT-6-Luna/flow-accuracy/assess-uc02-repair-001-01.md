# Flow accuracy: assess-uc02-repair-001-01

Status: not_evaluable
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:c234f60e4c50891994fe4312212db62071a503a86d16827a01820c21bc0f53bb
Flow accuracy: N/A
Flow error: N/A
Evaluated coverage: 0.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 0.0% to 100.0%

Flows: 0 correct, 0 incorrect, 3 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | not_evaluable | Missing valid sessionId/sessionAccessToken runtime context. A connected completion observation is not available. | 0 |
| AF-1 | alternative | not_evaluable | Missing valid sessionId/sessionAccessToken runtime context. A connected completion observation is not available. | 0 |
| EF-1 | exception | not_evaluable | Missing valid sessionId/sessionAccessToken runtime context. A connected completion observation is not available. | 0 |

{"category": "environment", "affected_targets": "BF-1, AF-1, EF-1, BR-JS-01..BR-JS-19, DEF-UC02-UI-01", "reason": "The runtime page had no valid sessionId and sessionAccessToken context, so the client stopped before issuing the session join request. The joined-session tile and the ended-session 409 branch were unreachable.", "impact": "Pre-join camera behavior and recovery messaging were observed, but joined-session media rendering and the complete API-backed Flow/BR outcomes could not be concluded in this attempt."}

## Observation trace

- obs-bf1-repair-001-01 / BF-1: 2026-12-09T09:55:09.709451+07:00 to 2026-12-09T09:55:09.709451+07:00; blocked; entry Opened the local UC-02 pre-join page.; end The pre-join context-recovery message was displayed and the preview remained available.
  1. Entered a display name and enabled the camera preview. -> The camera preview became active and Go Live became enabled. (entry)
  2. Selected Go Live. -> The client displayed the missing-session-context recovery message without reaching the join request. (BF-1.1, BF-1.2, branch)
  3. Checked the joined-session outcome. -> No joined session or participant tile was reachable because the page had no valid session context. (BF-1.3, BF-1.4, terminal_outcome)
- obs-af1-repair-001-01 / AF-1: 2026-12-09T09:55:09.709451+07:00 to 2026-12-09T09:55:09.709451+07:00; blocked; entry Opened the local UC-02 pre-join page.; end The updated preview selection remained visible and the client displayed the missing-session-context recovery message.
  1. Changed the camera preview control before choosing Go Live. -> The camera preview became active and the control exposed the on state. (entry, branch)
  2. Selected Go Live with the updated preview selection. -> The client stopped at the missing-session-context recovery message. (AF-1.1a, AF-1.1b, branch)
  3. Checked the joined-session outcome. -> The joined-session participant tile was unreachable. (terminal_outcome)
- obs-ef1-repair-001-01 / EF-1: 2026-12-09T09:55:09.709451+07:00 to 2026-12-09T09:55:09.709451+07:00; blocked; entry Opened the local UC-02 pre-join page.; end The client preserved the preview context and displayed its missing-session-context recovery message.
  1. Selected Go Live from the pre-join page. -> The client displayed a recovery alert while preserving the preview controls. (entry)
  2. Checked the exception branch. -> The missing-session-context recovery message was displayed; the frozen ended-session 409 branch was not reached. (branch)
  3. Checked the terminal recovery state. -> The preview context remained visible. (terminal_outcome)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
