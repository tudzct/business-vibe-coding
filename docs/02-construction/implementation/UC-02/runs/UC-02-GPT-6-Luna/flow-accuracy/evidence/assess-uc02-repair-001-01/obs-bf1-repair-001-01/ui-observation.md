# BF-1 runtime observation — Repair attempt 1

- Runtime: Docker Compose frontend at `http://127.0.0.1:8081/`; backend and database containers were healthy.
- Observed UI: the pre-join screen rendered `Get Started`, display-name input, camera control, and `Go Live`.
- Action: entered display name `Repair User` and enabled the camera control.
- Result: camera preview became active, the camera control changed to `Turn camera off`, one `<video>` element was present, and `Go Live` became enabled.
- Action: selected `Go Live`.
- Result: the client remained on the pre-join screen and displayed `The session context is unavailable. Open the session link again and retry.` No joined participant tile or backend join response could be observed because this runtime page had no valid `sessionId` and `sessionAccessToken` context.
