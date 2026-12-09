# AF-1 runtime observation — Repair attempt 1

- Runtime: Docker Compose frontend at `http://127.0.0.1:8081/`; backend and database containers were healthy.
- Observed UI: the pre-join screen rendered the camera preview control and display-name input.
- Action: changed the preview camera selection from off to on before choosing Go Live.
- Result: the camera preview became active and the control exposed the on state.
- Action: selected Go Live with the updated preview selection.
- Result: the client displayed `The session context is unavailable. Open the session link again and retry.` The updated selection could not reach the join endpoint without a valid session context, so the joined-session participant tile could not be observed.
