# UI Observation — AF-1

- Observation ID: `OBS-REPAIR-001-AF1-001`
- Entry point: `http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer`
- Observed preconditions: VIEWER role with explicit participant key; camera and microphone initially off.
- Actions and observed results:
  1. Opened the VIEWER preview route and observed `Join Now`, a muted microphone indicator, an unavailable camera preview, and visible microphone/camera controls.
  2. Did not activate a media control; no media-permission prompt was requested in this observation.
- End state: VIEWER pre-join interface remains visible with media off. Media toggle transition was not exercised in this attempt.
- UI accessibility evidence: The accessible UI snapshot exposed `Join Now`, `Microphone muted`, `Camera preview unavailable`, and the `Enable microphone` / `Turn camera on` controls.
