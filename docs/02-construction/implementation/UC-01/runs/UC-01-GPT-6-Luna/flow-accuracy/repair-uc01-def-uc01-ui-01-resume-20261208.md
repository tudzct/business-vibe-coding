# Flow accuracy: repair-uc01-def-uc01-ui-01-resume-20261208

Status: scored
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:5e80abfe904c71e5ce05807d0f52f8a84a4d3eb64345517e27a97b6cfab99194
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

- obs-bf-1 / BF-1: 2026-12-08T17:38:18.088197+07:00 to 2026-12-08T17:38:18.088197+07:00; completed; entry http://localhost:8081/ pre-join interface; end Display name validated at 50 characters; camera and microphone access were granted and both media controls were enabled.
  1. Opened the pre-join page; observed the controls, tile, display-name input, and Go Live button. -> Opened the pre-join page; observed the controls, tile, display-name input, and Go Live button. (entry)
  2. Checked empty and whitespace-only names, then 50 and 51 characters; Go Live was disabled for empty/whitespace and 51 characters, enabled for Alice and 50 characters. -> Checked empty and whitespace-only names, then 50 and 51 characters; Go Live was disabled for empty/whitespace and 51 characters, enabled for Alice and 50 characters. (BF-1.1, BF-1.2, BF-1.3, BF-1.4)
  3. Granted microphone and camera access; enabled each control and observed both enabled states and live camera preview. -> Granted microphone and camera access; enabled each control and observed both enabled states and live camera preview. (BF-1.4, BF-1.5, terminal_outcome)
- obs-af-1 / AF-1: 2026-12-08T17:38:18.088197+07:00 to 2026-12-08T17:38:18.088197+07:00; completed; entry http://localhost:8081/ pre-join interface; end Camera off restored the tile background and initials; microphone state remained independent and could also be turned off.
  1. Started with live camera and microphone access. -> Started with live camera and microphone access. (entry)
  2. Turned camera off; the camera toggle reported off while the microphone remained on. -> Turned camera off; the camera toggle reported off while the microphone remained on. (AF-1.3a, branch)
  3. Observed the tile background and initials; then turned microphone off and observed its muted state while the camera remained off. -> Observed the tile background and initials; then turned microphone off and observed its muted state while the camera remained off. (AF-1.3b, terminal_outcome)
- obs-ef-1 / EF-1: 2026-12-08T17:38:18.088197+07:00 to 2026-12-08T17:38:18.088197+07:00; completed; entry http://localhost:8081/ pre-join interface; end Denied requests left the respective media control off and displayed a dialog with Retry and Dismiss; retry repeated the request and dismiss closed the dialog.
  1. Opened the pre-join page with media controls off. -> Opened the pre-join page with media controls off. (entry)
  2. Requested blocked microphone access; observed permission-denied dialog, retried, and dismissed it. Requested blocked camera access and observed the same denial dialog. -> Requested blocked microphone access; observed permission-denied dialog, retried, and dismissed it. Requested blocked camera access and observed the same denial dialog. (EF-1.4a, EF-1.4b, branch)
  3. Observed denied camera state remained off and returned to the pre-join screen after dismissal. -> Observed denied camera state remained off and returned to the pre-join screen after dismissal. (terminal_outcome)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
