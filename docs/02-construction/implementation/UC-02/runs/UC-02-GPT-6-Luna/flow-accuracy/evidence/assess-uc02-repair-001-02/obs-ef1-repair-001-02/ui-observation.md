# EF-1 runtime observation — Repair attempt 2

- Runtime: Docker Compose frontend at `http://127.0.0.1:8081/`; backend and database containers were healthy.
- Action: selected Go Live without a session link context.
- Result: the preview context was preserved and the client displayed `The session context is unavailable. Open the session link again and retry.` This did not exercise the frozen ended-session 409 branch.
