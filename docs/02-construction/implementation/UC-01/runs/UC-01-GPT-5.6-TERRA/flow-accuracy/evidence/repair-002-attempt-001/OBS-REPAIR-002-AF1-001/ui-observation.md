# UI Observation — AF-1

- Observation ID: `OBS-REPAIR-002-AF1-001`
- Entry point: `http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer-check`
- Observed preconditions: VIEWER preview; camera and microphone off.
- Actions and actual results:
  1. Opened the VIEWER route and observed Join Now, Microphone muted and Camera preview unavailable.
  2. Read the microphone and camera controls' enabled state. Both were disabled. No media request was initiated.
  3. The controls could not be activated through the UI; the displayed preview remained muted.
- End state: VIEWER preview remains muted and both media controls are disabled.
- UI evidence: Accessible UI snapshot displayed disabled `Enable microphone` and `Turn camera on` controls, `Microphone muted`, and `Camera preview unavailable`.
