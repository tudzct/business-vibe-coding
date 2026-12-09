# EF-1 manual browser follow-up — Repair attempt 3

This observation records the operator-supplied audit follow-up.

- Target: EF-1
- Result: correct
- Execution blocked: no
- Description: Attempting to join an ENDED session returned HTTP 409 with `The session cannot be joined` and preserved the pre-join preview state.
- Evidence: Manual browser verification at `http://localhost:8081/?sessionId=11111111-1111-4111-8111-111111111203` confirmed the 409 error alert and preserved preview input.
