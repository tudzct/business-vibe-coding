# AF-1 runtime observation — Repair attempt 2

- Runtime: Docker Compose frontend at `http://127.0.0.1:8081/`; backend and database containers were healthy.
- Action: changed the camera preview control before selecting Go Live.
- Result: the camera preview became active, but the updated selection could not reach the join endpoint because the runtime page had no valid session context. The joined-session participant tile was not reachable.
