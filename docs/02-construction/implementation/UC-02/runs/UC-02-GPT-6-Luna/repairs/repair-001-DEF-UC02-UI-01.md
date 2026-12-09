---
artifact_type: bug-fixing-sub-prompt
uc_id: "UC-02"
run_id: "UC-02-GPT-6-Luna"
repair_index: 1
defect_id: "DEF-UC02-UI-01"
defect_fingerprint: "sha256:6eee89dedfa530f869169bb961df38e30ce176fc3db4c31b1a5fb3ecaf17546d"
source_revision: "sha256:38b27f8f743e9ec3576cb9976d6011dbd8a9557ee0fa85d59b69d609786de3f8"
---

# Repair 1 — Joined participant tile does not show enabled camera state

## Evidence

### Defect Summary

- Category: UI
- Description: When a participant enables the camera during pre-join preview and selects Go Live, the join response persists and returns `cameraEnabled: true`, but `JoinedSession` in `finalsource/fe/src/App.tsx` renders only the initials avatar and microphone indicator. The joined participant tile therefore omits the live camera video and does not reflect the returned camera-on state.
- Reproduction steps:
  1. Open the UC-02 pre-join page with a valid `sessionId` and `sessionAccessToken`.
  2. Enter a display name and enable the camera control during preview.
  3. Select Go Live to submit `POST /api/v1/sessions/{sessionId}/participants`.
  4. Observe the rendered `JoinedSession` participant tile.

### Evidence 1

- Source file: `docs/02-construction/implementation/UC-02/runs/UC-02-GPT-6-Luna/flow-accuracy/evidence/assess-uc02-gpt6luna-initial/_researcher/researcher-followup-uc02-gpt6luna-01.md`
- Lines: N/A
- Locator: Researcher follow-up statement referencing `JoinedSession` in `finalsource/fe/src/App.tsx`
- Defect finding: The joined tile renders only the avatar fallback and microphone indicator; it does not receive the preview `MediaStream`, render video, or reflect `participant.cameraEnabled`. The defect was observed in both BF-1 and AF-1.
- Content: The joined state showed a successful live-session entry, but the participant tile remained an initials avatar with a muted microphone indicator even after the camera was enabled in preview.

### Evidence 2

- Source file: `docs/02-construction/implementation/UC-02/runs/UC-02-GPT-6-Luna/flow-accuracy/evidence/assess-uc02-gpt6luna-initial/_researcher/bf1-joined-camera-off.png`
- Lines: N/A
- Locator: Runtime screenshot of the Chrome/Edge BF-1 joined state
- Defect finding: The screenshot shows `Session joined`, `LIVE`, and `1 in session`, while `.joined-video-tile` contains the participant initials and muted microphone icon but no video element or camera-enabled state.
- Content: The participant tile displays initials `1` and display name `123`; the camera video/state is absent despite camera being enabled before joining.

## Required correction

Repair the affected `JoinedSession` flow while preserving the existing join contract and unrelated behavior.

The affected flows are BF-1 and AF-1, with steps BF-1.4 and AF-1.1b. The client must submit the updated preview selections through `POST /api/v1/sessions/{sessionId}/participants` and then render the active session and participant tile from the returned participant/media state.

Pass the active `MediaStream` into `JoinedSession` when the camera is enabled. Render a live `<video>` element inside `.joined-video-tile` when `participant.cameraEnabled` is true and a live video track is available. Fall back to the initials avatar only when the camera is off or no live video track is available. The joined participant tile must accurately reflect the returned identity and media state.

## Scope

- Known affected files: `finalsource/fe/src/App.tsx`, `finalsource/fe/src/index.css`
- Affected targets: BF-1, AF-1, BF-1.4, AF-1.1b, API-SESSION-JOIN, `JoinedSession (.joined-video-tile)`

## Completion

Report changed files, verification evidence, and the reassessment of BF-1, AF-1, BF-1.4, and AF-1.1b. Preserve first-pass evidence without overwriting it.
