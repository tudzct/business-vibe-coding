# Flow accuracy: assess-uc01-gpt6luna-initial

Status: not_evaluable
Rubric: completion-critical-flow-runtime-v2
Source revision: sha256:1885c3ca74ec6a97b1740cb51303bf9b6b3b719046f01df3fd1cf8bfcf3ab982
Flow accuracy: N/A
Flow error: N/A
Evaluated coverage: 66.666667%
Execution blocked: no
Execution blocker defects: none
Accuracy bounds: 33.333333% to 66.666667%

Flows: 1 correct, 1 incorrect, 1 not evaluable, 3 total

| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |
|---|---|---|---|---:|
| BF-1 | main | correct |  | 0 |
| AF-1 | alternative | incorrect | DEF-UC01-UI-01 | 0 |
| EF-1 | exception | not_evaluable | Native browser permission denial could not be triggered in the webview browser session without installing JS mocks. Unreached at runtime due to inability to revoke native browser media permissions. Native browser permission denial could not be triggered in the webview browser session. A connected completion observation is not available. | 0 |

{"category": "environment", "affected_targets": "EF-1", "reason": "Native browser camera and microphone permissions were granted in the webview browser session and native permission denial/revocation is not controllable without injecting JavaScript mocks (prohibited by the audit rubric).", "impact": "EF-1 (Device access unavailable) could not be triggered at runtime and remains not_evaluable; whole-baseline flow_accuracy_percent and flow_error_percent remain null until resolved."}

## Observation trace

- obs-bf1-initial / BF-1: 2026-12-08T16:10:36+07:00 to 2026-12-08T16:11:32+07:00; completed; entry http://localhost:8081/; end Pre-join interface updated with displayName 'Alice', Go Live enabled, camera and microphone enabled, and zero /api/* requests.
  1. Navigate to http://localhost:8081/ at 1280x800 viewport and inspect initial render. -> Rendered 'Get Started', 'Setup your audio and video before joining', 'You are the first to join', video tile with person avatar and muted-mic badge, camera/mic buttons (aria-pressed=false), name input, and disabled 'Go Live' button. (entry, BF-1.1, BF-1.2)
  2. Test display name readiness with whitespace, 'Alice', 51 chars, and 50 chars, then click 'Turn camera on' and 'Turn microphone on'. -> Go Live remained disabled for '   ' and 51 chars, enabled for 'Alice' and 50 chars; camera and microphone transitioned to aria-pressed='true' with live video preview and active-mic indicator; 0 /api/* requests observed. (BF-1.3, BF-1.4, BF-1.5, terminal_outcome)
- obs-af1-media-toggle / AF-1: 2026-12-08T16:14:13+07:00 to 2026-12-08T16:14:41+07:00; completed; entry http://localhost:8081/; end Buttons updated to aria-pressed='false' and mic badge muted, but <video> remained visible as a solid black rectangle obscuring .avatar-fallback 'A'.
  1. Click 'Turn camera off' and 'Turn microphone off' on the pre-join interface. -> Camera and mic buttons reverted to aria-pressed='false' and .tile-mic-indicator reverted to muted-mic, but the preview tile displayed a solid black <video> box covering .avatar-fallback 'A'. (entry, BF-1.1, BF-1.2, branch, AF-1.3a, AF-1.3b, terminal_outcome)
- obs-ef1-unavailable / EF-1: 2026-12-08T16:14:42+07:00 to 2026-12-08T16:15:22+07:00; blocked; entry http://localhost:8081/; end Blocked from triggering permission denial because native browser permission revocation is not controllable in this webview session.
  1. Check whether native browser permission denial can be triggered in the webview session. -> Native permission revocation is not controllable in the webview browser session without mocking. (entry, BF-1.1, BF-1.2, BF-1.3)

Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input.
