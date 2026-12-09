# UI Observation — BF-1

- Observation ID: `OBS-REPAIR-001-BF1-001`
- Entry point: `http://127.0.0.1:8080/`
- Observed preconditions: Default role route; display name initially empty; camera and microphone controls off.
- Actions and observed results:
  1. Observed the pre-join screen. Accessible UI exposed the `Enter name` field, muted microphone, unavailable camera preview, and disabled `Go Live` button while the name was empty.
  2. Entered three spaces; `Go Live` remained disabled.
  3. Entered 50 `A` characters; `Go Live` became enabled.
  4. Entered 50 `A` characters followed by one space; `Go Live` remained enabled, matching a trimmed length of 50.
  5. Entered 51 `A` characters; `Go Live` became disabled.
  6. Entered `Alice Tran`; `Go Live` became enabled, then clicked it. The page remained on the pre-join screen, with name initials `AT` and media controls off.
- End state: Valid trimmed display name remains ready to join; invalid blank and over-50 trimmed names disable the CTA.
- UI accessibility evidence: Initial and final accessible UI snapshots showed `Display name` and `Go Live`; final snapshot showed `Alice Tran`, `AT`, microphone muted, camera preview unavailable, and enabled `Go Live`.
