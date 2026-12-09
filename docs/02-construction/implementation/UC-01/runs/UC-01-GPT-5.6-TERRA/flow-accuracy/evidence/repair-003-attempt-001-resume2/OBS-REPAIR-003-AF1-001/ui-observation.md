# UI Observation — AF-1

- Observation ID: `OBS-REPAIR-003-AF1-001`
- Entry point: `http://127.0.0.1:8080/?role=VIEWER&participantKey=repair-viewer-final`
- Actions and actual results:
  1. Opened the VIEWER route and entered `Quinn Park`. Join Now enabled; microphone remained muted, camera preview unavailable, and both media controls were disabled.
  2. On the default broadcaster route with camera and microphone site permissions blocked, requested microphone access. The app showed its permission dialog while the preview stayed muted.
  3. Dismissed the dialog, entered a valid name, and clicked Go Live. The dialog did not reopen from stale request state.
  4. Clicked Enable microphone again. The denied request reopened the dialog; after Retry the dialog remained visible and the preview remained muted. Dismiss closed it; the next microphone toggle reopened it.
  5. Repeated the denied, Dismiss, CTA, and next-toggle sequence for the camera. The preview remained unavailable, Go Live did not repeat the dismissed request, and the next camera toggle reopened the denied dialog.
- End state: Viewer controls remain non-activating; denied broadcaster media controls remain off and can be retried after dismissal.
- UI evidence: Accessible snapshots showed disabled Viewer controls, muted/unavailable media states, dialog, Dismiss and Retry actions, and post-dismiss CTA/toggle states.
