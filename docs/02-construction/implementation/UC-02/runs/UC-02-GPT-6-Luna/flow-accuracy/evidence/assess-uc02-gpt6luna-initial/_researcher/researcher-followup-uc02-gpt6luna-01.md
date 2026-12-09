# Researcher Follow-up Statement (UC-02-GPT-6-Luna)

- **Follow-up ID:** flow-followup-uc02-gpt6luna-01
- **Turn ID:** c744707e-1a24-44b1-ad04-ee9decdaefaa
- **Recorded At:** 2026-12-09T09:34:00+07:00
- **Source Revision:** sha256:38b27f8f743e9ec3576cb9976d6011dbd8a9557ee0fa85d59b69d609786de3f8

## Researcher Observations & Verdicts

- **BF-1 (`incorrect`):** Turned on camera in pre-join preview and clicked Go Live; backend joined the session, but the `Session joined` participant tile only rendered the initials avatar and muted microphone indicator without displaying the camera video or `cameraEnabled` state. Evidence: `bf1-joined-camera-off.png`.
- **AF-1 (`incorrect`):** Same `JoinedSession` participant tile defect when toggling/changing preview camera selection before joining.
- **EF-1 (`correct`):** Joining an `ENDED` session returned `409 (Conflict)` (`The session cannot be joined`) and preserved the pre-join preview context.
