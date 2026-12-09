# Runtime Trace: OBS-UC01-EF1-001 (Flow EF-1 Attempted Runtime Observation)

- **Observation ID:** `OBS-UC01-EF1-001`
- **Subagent:** `dbbf236f-2864-4755-aef7-1bc935c5391e` (origin `http://127.0.0.1:8080`)
- **Planned / Started / Ended (UTC):** `2026-12-09T10:11:20Z` -> `2026-12-09T10:11:25Z` -> `2026-12-09T10:11:42Z`
- **Outcome State:** `incomplete` (`MEDIA_PERMISSION_AVAILABLE_CANNOT_SIMULATE_DENIAL`: webview browser grants `getUserMedia` automatically and exposes no permission-revocation control).

## Chronological Actions

1. **`2026-12-09T10:11:25Z` (`entry`, `BF-1.1`, `BF-1.2`):** Opened `http://127.0.0.1:8080/?role=BROADCASTER&participantKey=ef1-key-01`.
2. **`2026-12-09T10:11:26Z` – `2026-12-09T10:11:28Z` (`BF-1.3`):** Clicked `"Enable microphone"` and `"Turn camera on"`. Both `getUserMedia` calls succeeded in the webview browser (`"Mute microphone"`, `"Microphone on"`, live `"Camera preview"`, `ef1-broadcaster-media-granted.png`), then toggled back off at `10:11:41Z`.
3. **Runtime Limitation:** Permission denial (`4a`) could not be triggered in `webview_browser`; `EF-1` steps `4a` and `4b` were verified via conclusive static inspection in `_source/static-findings.md`.
