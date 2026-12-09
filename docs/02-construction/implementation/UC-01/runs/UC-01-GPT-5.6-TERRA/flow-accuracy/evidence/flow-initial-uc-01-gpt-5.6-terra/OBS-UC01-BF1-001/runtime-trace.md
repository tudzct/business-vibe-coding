# Runtime Trace: OBS-UC01-BF1-001 (Flow BF-1)

- **Observation ID:** `OBS-UC01-BF1-001`
- **Subagent:** `dbbf236f-2864-4755-aef7-1bc935c5391e` (origin `http://127.0.0.1:8080`)
- **Planned / Started / Ended (UTC):** `2026-12-09T10:10:15Z` -> `2026-12-09T10:10:21Z` -> `2026-12-09T10:10:52Z`
- **Network summary:** 21 `GET` requests across navigations (`/` and `/assets/index-C6X8eT-g.js`, `/assets/index-9ryFfgdd.css`, all HTTP `200`). **0** XHR/fetch/API calls during `Go Live`, name entry, or role rendering (`BR-RJPP-07` verified). Console errors: `0`.

## Chronological Actions

1. **`2026-12-09T10:10:21Z` (`entry`, `BF-1.1`, `BF-1.2`):** Opened `http://127.0.0.1:8080/` without query params.
   - Observed `"Get Started"`, `"Setup your audio and video before joining"`, `"You are the first to join"`, muted preview, `"Go Live"` CTA (`isDisabled: false` confirms generated `participantKey`), `"Enter name"` input (`maxlength=null`). Screenshot: `bf1-initial.png`.
2. **`2026-12-09T10:10:32Z` (`BF-1.3`, `BF-1.4`, `BF-1.5`):** Entered `"Alice Tran"` -> avatar updated to `"AT"` (`bf1-alice-tran.png`). Clicked `"Go Live"` -> 0 API requests, URL remained `http://127.0.0.1:8080/`, no readiness transition (`bf1-after-go-live.png`).
3. **`2026-12-09T10:10:43Z` (`BF-1.3`, `BF-1.4`, `BF-1.5`):** Cleared name (`""`) and clicked `"Go Live"` (`bf1-empty-name.png`), then entered 55 `"A"` characters (`bf1-55chars.png`). `"Go Live"` stayed enabled (`isDisabled: false`) in both cases; input accepted 55 chars with no truncation/validation, and `PreviewService.prepare` calculates `isReadyToJoin` without `displayName` (`DEF-UC01-01` / `BR-RJPP-03`).
4. **`2026-12-09T10:10:44Z` – `2026-12-09T10:10:51Z` (`BF-1.1`, `BF-1.2`, `terminal_outcome`):**
   - Opened `?role=VIEWER&participantKey=viewer-key-01` -> `"Join Now"`, mic/camera toggle controls enabled (`bf1-viewer.png`).
   - Opened `?role=HOST&participantKey=host-key-01` -> `"Go Live"` (`bf1-host.png`).
   - Opened `?role=STAGE_PARTICIPANT&participantKey=stage-key-01` -> `"Join Now"` (`bf1-stage.png`).
