---
artifact_type: bug-fixing-sub-prompt
uc_id: "UC-01"
run_id: "UC-01-GPT-6-Luna"
repair_index: 1
defect_id: "DEF-UC01-UI-01"
defect_fingerprint: "sha256:1316ea85b81dd6b2677fceb46ded862be7ecfe641de3db8ef1998486dd603edb"
source_revision: "sha256:1885c3ca74ec6a97b1740cb51303bf9b6b3b719046f01df3fd1cf8bfcf3ab982"
---

# Repair 1 — Restore the camera-off preview fallback

## Evidence

### Defect Summary

- Category: `ui`
- Description: After camera access has been enabled and the participant turns the camera off, the video tracks stop but the video element remains attached to its stream and visible over the entire preview tile. The stopped video renders black and hides both the tile background and the avatar fallback. The camera-off state therefore does not restore the preview interface as required by the media-state flow.
- Reproduction steps:
  1. Open the pre-join screen at `http://localhost:8081/` and enter the display name `Alice`.
  2. Turn the camera on and allow browser camera access until the live preview appears.
  3. Turn the camera off.

### Evidence 1

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-6-Luna/flow-accuracy/evidence/assess-uc01-gpt6luna-initial/obs-af1-media-toggle/camera-off-black-tile.png`
- Lines: N/A
- Locator: Runtime screenshot, 1280×800
- Defect finding: After camera and microphone are turned off, the controls show their off states and “Go Live” remains enabled, but a solid black video rectangle covers the complete preview tile and hides the background and avatar fallback.
- Content: The top-right muted microphone badge remains visible. The otherwise black tile obscures the purple avatar fallback displaying `A`.

### Evidence 2

- Source file: `docs/02-construction/implementation/UC-01/runs/UC-01-GPT-6-Luna/flow-accuracy/evidence/assess-uc01-gpt6luna-initial/obs-af1-media-toggle/af1-runtime-trace.json`
- Lines: N/A
- Locator: `toggle_off.dom_video_tile`
- Defect finding: With the camera-off button reporting `aria-pressed="false"`, the video element is still present and visible at 480×337.5 above the avatar fallback; the trace records the visual result as a solid black rectangle.
- Content: After toggling camera off, the trace still reports the 480×337.5 video bounding box and avatar fallback `A` in the DOM, while the video visually obscures the fallback.

### Evidence 3

- Source file: `finalsource/fe/src/App.tsx` and `finalsource/fe/src/index.css`
- Lines: N/A
- Locator: `toggleDevice` camera-off branch; `.video-tile video` rule
- Defect finding: The camera-off branch stops video tracks but does not clear `videoRef.current.srcObject` or hide the video element. The CSS positions the video absolutely across the full tile, above the avatar fallback.
- Content: The runtime finding matches the source behavior: the inactive video remains visible as a full-tile layer after its tracks stop, covering the fallback.

## Required correction

When the camera is turned off, update the preview so the inactive video cannot obscure the camera-off presentation. Clear or detach the inactive video stream, hide the video element while the camera is off, or use another compatible implementation that guarantees the fallback is visibly restored. The `.video-tile` background and `.avatar-fallback` must be visible again, showing the participant initials or person icon. Preserve the existing camera-on live preview and unrelated microphone state. Keep the camera control’s off state consistent with the displayed preview.

## Scope

- Known affected files: `finalsource/fe/src/App.tsx`, `finalsource/fe/src/index.css`
- Affected targets: Flow `AF-1`; step `AF-1.3b`; UI targets `.video-tile`, `video[aria-label='Camera preview']`, and `.avatar-fallback`; no affected business-rule or API IDs are listed.

## Completion

Report changed files and verification evidence. Reassess Flow `AF-1` and step `AF-1.3b` against the required camera-off behavior. Preserve first-pass evidence without overwriting it.
