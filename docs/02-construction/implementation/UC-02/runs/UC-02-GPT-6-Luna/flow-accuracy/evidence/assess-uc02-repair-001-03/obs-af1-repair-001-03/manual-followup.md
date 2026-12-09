# AF-1 manual browser follow-up — Repair attempt 3

This observation records the operator-supplied audit follow-up and attached browser evidence.

- Target: AF-1
- Result: correct
- Execution blocked: no
- Description: Changing display name and camera/microphone preview selections before selecting Go Live submitted the updated selections and reflected them on the JoinedSession participant tile.
- Evidence: Manual browser verification at `http://localhost:8081/?sessionId=11111111-1111-4111-8111-111111111202` confirmed the updated selections rendered in JoinedSession. The attached browser screenshot shows the joined participant tile with the rendered camera stream and participant identity.
