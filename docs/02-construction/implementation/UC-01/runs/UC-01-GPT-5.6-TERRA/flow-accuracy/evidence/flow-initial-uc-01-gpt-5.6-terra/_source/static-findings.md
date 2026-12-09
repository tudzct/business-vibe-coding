# Static Source Inspection Findings (UC-01 Initial Audit)

- Audited source revision: `sha256:30dd9485531ac771edf5ffddad3df9e2ebfc14c019ee99f70b7d89592d418927`
- Runtime limitation affecting permission-denied paths (`EF-1`, `BR-RJPP-05`, `BR-RJPP-06`): The webview browser runtime (`dbbf236f-2864-4755-aef7-1bc935c5391e`) automatically grants camera and microphone `getUserMedia` requests and exposes no permission-revocation or `getUserMedia`-mocking control (`MEDIA_PERMISSION_AVAILABLE_CANNOT_SIMULATE_DENIAL`).

## 1. Defect DEF-UC01-01 (`BR-RJPP-03`, `BF-1`) — Incorrect `isReadyToJoin` readiness logic

File: `finalsource/fe/src/services/previewService.ts` (lines 139-143):
```ts
const isReadyToJoin =
  (!command.requestCamera || (cameraPermission === 'GRANTED' && cameraAvailable)) &&
  (!command.requestMicrophone ||
    (microphonePermission === 'GRANTED' && microphoneAvailable));
```

File: `finalsource/fe/src/App.tsx` (lines 296-318):
- Input `<input>` has no `maxLength` and `App.tsx` never reads `previewState?.isReadyToJoin` or enforces `displayName.trim().length` in `1..50` when rendering/enabling `"Go Live"` / `"Join Now"`.
- Consequence: `PreviewService.prepare` returns `isReadyToJoin: true` when `displayName` is blank or exceeds 50 trimmed characters, and returns `false` with a valid name when a device fails — violating `BR-RJPP-03` (`result.isReadyToJoin = (command.displayName <> null and command.displayName.trim().size() > 0 and command.displayName.trim().size() <= 50)`) and breaking `BF-1.4` / `BF-1.5`.

## 2. Defect DEF-UC01-02 (`BR-RJPP-02`, `BF-1`, `AF-1`) — `VIEWER` role is not kept muted

File: `finalsource/fe/src/services/previewService.ts` (lines 104-156):
- `PreviewService.prepare(command)` never checks `command.role === 'VIEWER'`. When `requestCamera` or `requestMicrophone` is `true`, it requests hardware media and sets `cameraEnabled = true` / `microphoneEnabled = true` if granted.

File: `finalsource/fe/src/App.tsx` (lines 146-155, 206-223, 261-278):
- Microphone and camera toggle buttons use `disabled={pending || !command.participantKey}` with no check for `command.role === 'VIEWER'`. Confirmed live at `?role=VIEWER&participantKey=af1-viewer-01` where clicking `"Enable microphone"` unmuted the viewer preview (`"Microphone on"`, `aria-pressed="true"`).

## 3. Defect DEF-UC01-03 (`BF-1`, `AF-1`) — Stale `requestCamera` / `requestMicrophone` after Permission Denied `Dismiss`

File: `finalsource/fe/src/App.tsx` (lines 127-155, 305-359):
- `preparePreview(nextCommand)` sets `setCommand(nextCommand)` (line 130) before awaiting `PreviewService.prepare(nextCommand)`.
- When device access fails (`cameraFailed || microphoneFailed`), `permissionDialogOpen` becomes `true` while `cameraEnabled` / `microphoneEnabled` remain `false`, yet `command.requestCamera` / `command.requestMicrophone` remain `true`.
- Clicking `"Dismiss"` (line 342: `onClick={() => setPermissionDialogOpen(false)}`) closes the dialog without clearing failed `requestCamera` / `requestMicrophone` flags.
- Subsequent click on `"Go Live"` / `"Join Now"` (line 308: `preparePreview(command)`) re-submits the stale `requestCamera: true` / `requestMicrophone: true` and unexpectedly re-opens the dialog; subsequent click on the still-muted media button (lines 146-154: `!command.requestMicrophone`) flips `requestMicrophone` to `false` instead of re-requesting access.

## 4. Conclusive Static Evidence for Permission-Denied Paths (`EF-1`, `BR-RJPP-05`, `BR-RJPP-06`)

- `finalsource/fe/src/services/previewService.ts`:
  - Lines 40-45, 51-101: `NotAllowedError` / `SecurityError` maps to `permission: 'DENIED', available: false`; other failures or missing `navigator.mediaDevices?.getUserMedia` map to `permission: 'UNKNOWN', available: false`.
  - Lines 108-137: `cameraEnabled` is initialized `false` and only set `true` when `command.requestCamera && result.permission === 'GRANTED' && result.available`; `microphoneEnabled` follows the exact same invariant (`BR-RJPP-05`, `BR-RJPP-06`).
- `finalsource/fe/src/App.tsx`:
  - Lines 134-140: `cameraFailed || microphoneFailed` opens `permissionDialogOpen` whenever a requested device does not reach `GRANTED && available`.
  - Lines 323-359: Renders accessible `role="dialog"` with heading `"Allow to use your microphone and camera"`, body text `"Access to Microphone and Camera is required. Enable permissions for Microphone and Camera by clicking “Allow” on the pop-up."`, `"Dismiss"` action, and `"Retry"` action calling `preparePreview(command)` (`EF-1` steps `4a` and `4b`).

## 5. Client-Local Confirmation (`BR-RJPP-04`, `BR-RJPP-07`)

- `finalsource/fe/src/App.tsx` lines 69-104 & `previewService.ts` line 145: Resolves `participantKey` from `?participantKey=` or generates `crypto.randomUUID()` into `sessionStorage['uc01.participantKey']`, returning `command.participantKey` unchanged.
- `finalsource/be/src/app.module.ts`: Imports only `DatabaseModule` and `HealthController`; zero preview endpoints or database writes exist.
