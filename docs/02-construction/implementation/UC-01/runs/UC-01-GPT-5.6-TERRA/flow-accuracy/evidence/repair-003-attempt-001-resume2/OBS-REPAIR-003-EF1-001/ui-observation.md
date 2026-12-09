# UI Observation — EF-1

- Observation ID: `OBS-REPAIR-003-EF1-001`
- Entry point: `http://127.0.0.1:8080/`
- Observed preconditions: User-configured Chrome site permissions for camera and microphone were both Block; valid display name `Taylor Kim` was present.
- Actions and actual results:
  1. Requested microphone access. The client displayed the permission dialog with Dismiss and Retry; microphone stayed muted.
  2. Clicked Retry. The request failed again and the dialog remained open; the media control stayed muted.
  3. Clicked Dismiss. The dialog closed. Clicking Go Live did not reopen it.
  4. Clicked the still-muted microphone control. It requested access again and reopened the dialog rather than inverting the stale request flag.
  5. Repeated the sequence for camera. Denial displayed the dialog, Dismiss closed it, Go Live did not repeat the failed request, and the next camera toggle reopened the dialog.
- End state: Denied-device exception and recovery actions were exercised for both devices; media remained off.
- UI evidence: Accessible snapshots showed the permission dialog, Dismiss/Retry actions, muted media state, and no dialog after dismissal/CTA.
