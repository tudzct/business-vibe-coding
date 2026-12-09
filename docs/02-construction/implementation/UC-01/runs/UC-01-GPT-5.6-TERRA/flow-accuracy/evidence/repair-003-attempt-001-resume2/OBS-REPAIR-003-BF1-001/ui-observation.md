# UI Observation — BF-1

- Observation ID: `OBS-REPAIR-003-BF1-001`
- Entry point: `http://127.0.0.1:8080/`
- Actions and actual results:
  1. Opened the default route with no `role` or `participantKey` query. The page rendered the broadcaster-style Go Live CTA, initially disabled because the name was empty.
  2. Entered whitespace; the CTA stayed disabled.
  3. Entered a one-character name; the CTA enabled.
  4. Entered 50 trimmed characters with trailing whitespace; the CTA enabled.
  5. Entered 51 trimmed characters; the CTA disabled.
  6. Entered `Taylor Kim` and clicked Go Live; the pre-join view remained open, showed initials `TK`, and kept media off.
  7. Opened an unrecognized role route; the page showed Go Live. Opened VIEWER, STAGE_PARTICIPANT, and HOST routes; the CTAs were Join Now, Join Now, and Go Live respectively. With `Quinn Park` on VIEWER, Join Now enabled while the media controls stayed disabled.
- End state: The client remained on the role-specific pre-join interface and readiness followed the trimmed name bounds.
- UI evidence: Accessible snapshots exposed the input, CTA, role-specific labels, media states, and Viewer control disabled state.
- Limitation: The browser observation surface did not expose the generated session key for equality comparison across reloads.
