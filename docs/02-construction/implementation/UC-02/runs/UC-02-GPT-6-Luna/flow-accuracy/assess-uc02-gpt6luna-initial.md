# Flow accuracy: assess-uc02-gpt6luna-initial

Status: not_evaluable
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:38b27f8f743e9ec3576cb9976d6011dbd8a9557ee0fa85d59b69d609786de3f8
Flow accuracy: N/A
Flow error: N/A
Evaluated coverage: 0.0%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 0.0% to 100.0%

Flows: 0 correct, 0 incorrect, 3 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | not_evaluable | webview_browser cannot execute page.evaluate to set sessionStorage.sessionAccessToken, and the frontend resolveSessionJoinContext() only reads sessionStorage.getItem("sessionAccessToken") with no UI login/token form. A connected completion observation is not available. | 0 |
| AF-1 | alternative | not_evaluable | webview_browser cannot execute page.evaluate to set sessionStorage.sessionAccessToken, and the frontend resolveSessionJoinContext() only reads sessionStorage.getItem("sessionAccessToken") with no UI login/token form. A connected completion observation is not available. | 0 |
| EF-1 | exception | not_evaluable | webview_browser cannot execute page.evaluate to set sessionStorage.sessionAccessToken, and the frontend resolveSessionJoinContext() only reads sessionStorage.getItem("sessionAccessToken") with no UI login/token form. A connected completion observation is not available. | 0 |

{"category": "environment", "affected_targets": "BF-1, AF-1, EF-1", "reason": "webview_browser cannot execute page.evaluate to set sessionStorage.sessionAccessToken, and the frontend resolveSessionJoinContext() only reads sessionStorage.getItem(\"sessionAccessToken\") with no UI login/token form.", "impact": "UI-entry flows cannot submit authenticated join requests through the browser UI; pre-join UI entry and supplemental backend API + MySQL persistence were verified, leaving end-to-end UI flow completion not_evaluable."}

## Observation trace

- obs-bf1-ui / BF-1: 2026-12-08T22:50:40+07:00 to 2026-12-08T22:51:37+07:00; incomplete; entry http://localhost:8081/?sessionId=11111111-1111-4111-8111-111111111101; end Pre-join UI rendered and name entered, but Go Live stopped at missing session context alert because sessionStorage.sessionAccessToken could not be set.
  1. Open pre-join page, enter Alex Morgan, click Go Live -> Pre-join UI rendered; Go Live displayed client alert: The session context is unavailable. Open the session link again and retry. (entry, BF-1.1)
- obs-af1-ui / AF-1: 2026-12-08T22:50:40+07:00 to 2026-12-08T22:51:37+07:00; incomplete; entry http://localhost:8081/?sessionId=11111111-1111-4111-8111-111111111102; end Blocked before authenticated join submission in UI; supplemental API verified BROADCASTER join.
  1. Attempt AF-1 in webview_browser and verify supplemental backend API -> UI blocked by sessionStorage limitation; supplemental API returned HTTP 201 for BROADCASTER join. (entry, AF-1.1a, AF-1.1b)
- obs-ef1-ui / EF-1: 2026-12-08T22:50:40+07:00 to 2026-12-08T22:51:37+07:00; incomplete; entry http://localhost:8081/?sessionId=11111111-1111-4111-8111-111111111103; end Blocked before authenticated join submission in UI; supplemental API verified HTTP 409 The session cannot be joined.
  1. Attempt EF-1 in webview_browser and verify supplemental backend API -> UI blocked by sessionStorage limitation; supplemental API returned HTTP 409 The session cannot be joined. (entry, EF-1.3a, EF-1.3b)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
