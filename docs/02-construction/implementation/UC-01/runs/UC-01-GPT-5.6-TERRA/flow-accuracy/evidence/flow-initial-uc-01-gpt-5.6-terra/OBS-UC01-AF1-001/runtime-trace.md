# Runtime Trace: OBS-UC01-AF1-001 (Flow AF-1)

- **Observation ID:** `OBS-UC01-AF1-001`
- **Subagent:** `dbbf236f-2864-4755-aef7-1bc935c5391e` (origin `http://127.0.0.1:8080`)
- **Planned / Started / Ended (UTC):** `2026-12-09T10:11:00Z` -> `2026-12-09T10:11:07Z` -> `2026-12-09T10:11:19Z`
- **Network / Console:** 0 XHR/fetch/API calls; 0 console errors.

## Chronological Actions

1. **`2026-12-09T10:11:07Z` (`entry`, `BF-1.1`, `BF-1.2`):** Opened `http://127.0.0.1:8080/?role=BROADCASTER&participantKey=af1-key-01`.
2. **`2026-12-09T10:11:08Z` (`3a`, `3b`):** Clicked `"Choose microphone"` (`aria-expanded="true"`), observed 3 options (`Default - MacBook Pro Microphone (Built-in)` selected, `MacBook Pro Microphone (Built-in)`, `Bose Microphone`) in `af1-mic-menu-open.png`; clicked `"Bose Microphone"` -> menu closed, reopened menu showed `"Bose Microphone"` selected (`aria-selected="true"`, `af1-mic-menu-bose-selected.png`).
3. **`2026-12-09T10:11:16Z` – `2026-12-09T10:11:18Z` (`branch`, `3a`, `3b`, `terminal_outcome`):** Opened `http://127.0.0.1:8080/?role=VIEWER&participantKey=af1-viewer-01` and clicked `"Enable microphone"`. Microphone unmuted (`"Mute microphone"`, `aria-pressed="true"`, `"Microphone on"`, `af1-viewer-unmuted-mic.png`), violating `BR-RJPP-02` (`DEF-UC01-02`).
