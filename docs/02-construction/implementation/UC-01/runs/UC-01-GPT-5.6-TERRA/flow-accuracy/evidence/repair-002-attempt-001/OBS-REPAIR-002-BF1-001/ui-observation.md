# UI Observation — BF-1

- Observation ID: `OBS-REPAIR-002-BF1-001`
- Entry point: `http://127.0.0.1:8080/`
- Actions and actual results:
  1. Opened the default route; Go Live was disabled with an empty name, microphone muted and camera unavailable.
  2. Entered whitespace; Go Live remained disabled.
  3. Entered 50 `B` characters; Go Live enabled.
  4. Entered 51 `B` characters; Go Live disabled.
  5. Entered `Jordan Lee`, observed Go Live enabled, and clicked it. The pre-join screen remained visible with initials `JL` and media off.
  6. Opened VIEWER, STAGE_PARTICIPANT and HOST routes. The observed primary actions were Join Now, Join Now and Go Live respectively.
- End state: Valid name remains ready on the default role route; role variants render their corresponding primary action.
- UI evidence: Accessible interface snapshots showed the above labels and states.
