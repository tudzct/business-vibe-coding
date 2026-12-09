# EF-1 runtime observation — Repair attempt 1

- Runtime: Docker Compose frontend at `http://127.0.0.1:8081/`; backend and database containers were healthy.
- Action: entered a display name and selected Go Live from the pre-join screen without a session link context.
- Result: the client preserved the pre-join controls and displayed `The session context is unavailable. Open the session link again and retry.`
- Limitation: this was not the frozen ended-session exception branch; a valid session identifier and access token were unavailable in the runtime page, so the API 409 recovery state could not be exercised.
