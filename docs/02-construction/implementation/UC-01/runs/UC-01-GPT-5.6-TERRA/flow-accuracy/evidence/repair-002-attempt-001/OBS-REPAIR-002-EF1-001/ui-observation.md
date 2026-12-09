# UI Observation — EF-1

- Observation ID: `OBS-REPAIR-002-EF1-001`
- Entry point: `http://127.0.0.1:8080/`
- Observed preconditions: Default pre-join interface; no media request initiated.
- Actions and actual results:
  1. Opened the pre-join interface and observed camera and microphone off with no permission dialog.
  2. Did not request device access, so the denied/unavailable-device exception path and Dismiss/Retry recovery were not reached.
- End state: Pre-join interface visible; exception branch not exercised.
- UI evidence: Accessible UI snapshot showed no permission dialog.
- Limitation: No denied/unavailable media request was made in this attempt.
