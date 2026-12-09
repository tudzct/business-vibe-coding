---
artifact_type: business-coding-prompt
status: Approved
uc_id: UC-02
uc_name: "Join a Session"
generated_at: 2026-12-08T21:43:25.333+07:00
---

# UC-02 Business Coding Prompt - Join a Session

## Prompt A: Backend API

### Objective: Build the API endpoint, business logic, validation, and server-side error handling.

Create `POST /api/v1/sessions/{sessionId}/participants` in a session-participants controller under `finalsource/be/src/`, using NestJS 11, TypeScript, TypeORM and the existing MySQL configuration. The endpoint is protected and requires the Bearer session access token described by `API-SESSION-JOIN`. Use the existing registered-or-guest session-token authentication boundary and map its trusted principal and session values into request-local context; do not invent a different token format or claim contract.

### Request Format

Required headers are `Authorization: Bearer session access token`, `Content-Type: application/json`, and a non-empty opaque `Idempotency-Key`. The path parameter `sessionId` is a UUID string. The JSON body is:

```json
{
  "displayName": "Alex Morgan",
  "microphoneEnabled": false,
  "cameraEnabled": false,
  "microphoneDeviceId": null,
  "cameraDeviceId": null,
  "speakerDeviceId": null,
  "virtualBackgroundId": null
}
```

`displayName`, `microphoneEnabled`, and `cameraEnabled` are required. Each device ID and `virtualBackgroundId` is optional and may be null. Reject non-JSON-string, non-JSON-boolean, or otherwise undeclared wire values through the existing Nest validation pipeline.

Implement the main flow in a session join service behind the controller, using the existing database module and entities/repositories for `sessions`, `participants`, `media_preferences`, `view_preferences`, `principals`, `virtual_backgrounds`, `idempotency_records`, and `idempotency_responses`. Do not change `schema.dbml`, migrations, migration history, database pins, or live schema.

### Logic

Implement `API-SESSION-JOIN` for UC-02 and preserve the trusted-context, persistence, and query-helper boundaries described by the use case.

1. Require an authenticated request. The trusted request context must have `principalId` and `sessionId`; the path `sessionId`, command `sessionId`, and trusted context `sessionId` must agree. The principal must exist and its `userId` must match the authenticated command context.
2. Load the target session and reject an ended session. Trim `displayName`; require a trimmed length from 1 through 50, persist the trimmed value, and retain internal whitespace.
3. Require a trimmed, non-empty `Idempotency-Key`. Compute the command payload hash from the normalized command representation. A replay is scoped by principal, session, operation, and idempotency key.
4. Execute the mutation in one atomic `SERIALIZABLE` transaction while locking the target session. Enforce no existing `JOINED` participant for the same principal.
5. Enforce capacity: fewer than 100 joined participants for `VIDEO_CONFERENCE`; fewer than 1000 for `LIVE_STREAM`. For a live stream, no more than 10 joined participants may have a role other than `VIEWER`.
6. Accept `virtualBackgroundId` only when null or an active `virtual_backgrounds` row. Assign `HOST` when the principal is the designated host; otherwise assign `VIEWER` for a live stream and `BROADCASTER` for a video conference.
7. Create a new participant with a new ID, the trimmed name, `JOINED` status, `joinedAt` from the transaction clock, null `leftAt`, version 1, and effective media flags. A `VIEWER` always has microphone and camera disabled; other roles use the requested boolean values.
8. Create exactly one media preference row from the optional device IDs and virtual background, with an updated timestamp. Create exactly one view preference row with `EQUAL_PROMINENCE`, null focused participant and side panel, `pictureInPicture` false, and an updated timestamp.
9. If the new participant is `HOST`, set the session host participant to the new ID and change the session status to `LIVE`; otherwise preserve the session host and status. Increment the session version only for a newly dispatched completed mutation.
10. Store the normalized response in the existing immutable response and idempotency-record structures. Set `expiresAt` to 24 elapsed hours after `completedAt`.
11. On a valid replay with the same payload hash, return the stored response with dispatch count 0 and make no domain changes. On a replay with a different payload hash, reject it with no domain changes. Domain state must be unchanged for every replay or rejected command.

### Success Response

Return HTTP 201 with the existing normalized success wrapper:

```json
{
  "success": true,
  "message": "the API-defined success message",
  "data": {
    "participant": "Participant representation",
    "session": "SessionSummary representation",
    "stream": null,
    "media": "MediaPreference representation",
    "view": "ViewPreference representation"
  }
}
```

Preserve the source-defined fields and message semantics. Do not add undocumented response fields. The client must receive the returned identity, effective media state, session summary, stream, media preference, and view preference.

Also expose `GET /api/v1/sessions/{sessionId}/state` for the related `API-SESSION-STATE` read path if the existing session view needs a refresh after joining. It requires the Bearer session access token and `Accept: application/json`, performs no domain writes, and returns `session`, `selfParticipant`, nullable `stream`, nullable `recording`, nullable `share`, `media`, `view`, `stageRequests`, `reactions`, and `nextReactionCursor` inside the normalized success data object. Support the optional opaque `reactionCursor` query parameter.

### Error Handling

Use the status conditions from `API-SESSION-JOIN`: 400 for an undecodable or undeclared request, 401 for a rejected authentication context, 403 for an unauthorized access context, 404 for an unavailable session or referenced resource, 409 for duplicate membership, capacity, or idempotency conflict, 422 for a command rejected by a business rule, and 503 when a required service is unavailable. Preserve the source message through the existing error filter and return:

```json
{
  "success": false,
  "statusCode": 422,
  "message": "the API-defined error message",
  "timestamp": "2026-12-08T21:43:25.333Z",
  "path": "/api/v1/sessions/{sessionId}/participants"
}
```

Do not expose bearer tokens, passwords, device secrets, or raw sensitive payloads. Preserve transaction atomicity, idempotency, request-local context, UTC/instant semantics, and the existing TypeORM configuration (`synchronize: false`, `migrationsRun: false`). Do not introduce a new dependency or architectural layer.

## Prompt B: Frontend UI

### Objective: Build the desktop pre-join and join-state interface according to the frozen Figma design.

Continue the existing React 18/Vite/Tailwind-compatible implementation in `finalsource/fe/src/App.tsx` and `finalsource/fe/src/index.css`. Keep browser media permission and preview behavior functional. The component is the desktop `Pre-join Control/Desktop` view for UC-02 and must display the brand mark, get-started copy, session-status chip(s), video/avatar preview, microphone and camera controls with overflow controls, an additional visual control, settings control, display-name field, and the UC-backed join action.

**Target Frames & Design Provenance:**

- `6066:89824` — `Details Filled`, 1512x982, native-design `sha256:9b1e597d2c41a1155ae0ed89a1052f7f946e8549f0c1a8ac23f7403a17f00a63`; first-to-join participant view with `Join Now`.
- `6007:51341` — `Details Filled`, 1512x982, native-design `sha256:4b346f33bf2e1f1a5f7e972126964b447a7714bf1c2ed05491214e1c2ed70d27`; first-to-join broadcaster view with `Go Live`.
- `6007:51391` — `Starting`, 1512x982, native-design `sha256:8a9343d7742bdf75f3e100faedebdd2b46b58b4235c8d32b612c15480a6e79a0`; live-start loading state with `Going live...`.
- `6007:51418` — `Details Filled`, 1512x982, native-design `sha256:95cd3ef9e302a2b4e01fbc35c8292a387300bddca7471a81b0540aec050c0e2b`; active live session with `LIVE`, `23 others in session`, `Join Now`.

The dataset is desktop-only. The mobile-related UI references in the UC are outside this dataset scope; do not implement a mobile design from them in this prompt.

**Layout & Dimensions:** Use a black `#000000` 1512x982 desktop canvas. For `6066:89824` and `6007:51341`, center a 480px-wide pre-join card with the captured 40px vertical rhythm: 32px brand mark, 335px by 72px intro block, 40px status chip, 480px by 504px preview block, 480px by 48px controls row, and 480px by 48px name/action row. The preview video tile is 480px by 360px with a 16px radius; its controls are 24px below it. The filled first-join card is 480px by 768px at the captured desktop placement. For `6007:51418`, use the 480px-wide, 376px-high populated-session card: a 246px-wide intro block, a centered 258px status-chip row with 8px gap, and a 480px by 112px name/action block with a 16px gap between its input row and the centered `Join Now` button. The populated session input is 420px wide and the adjacent action control is 48px wide.

For `6007:51391`, render a 1216px by 912px video tile at the captured desktop placement with a 16px radius, a full 1512px by 982px `rgba(0, 0, 0, 0.64)` scrim, and a centered 136px by 117px loading unit. The circular progress indicator is 56px by 56px; its title is 136px by 32px and separated by a 29px vertical gap. Keep the avatar centered at 88px by 88px with 80px radius and preserve the captured 1216:912 aspect ratio.

**Design Tokens (Colors, Typography, Radii, Borders, Scrims):** Use Inter. The captured type styles are: 34px/40px Semi Bold, 24px/32px Semi Bold, 16px/24px Regular, 16px/24px Semi Bold, and 14px/20px Semi Bold, with the captured 0px, 0.25px, or 0.5px letter spacing and the captured left/center alignment. Use the frozen colors `#000000`, `#11131A`, `#191B23`, `#1D1F27`, `#2572ED`, `#272A31`, `#538DFF`, `#7E47EB`, `#BB86FC`, `#C5C6D0`, `#C74E5B`, `#EFF0FA`, `#FFEDEC`, and `#FFFFFF`, plus `rgba(0, 0, 0, 0.64)` for the loading scrim. Use the captured 8px, 16px, 20px, 40px, and 80px radii; control borders are 1px `#272A31` or the frame-specific chip border, and filled buttons use 8px radius.

**Component & State Specifications:**

- First-to-join copy is exactly `Get Started`, `Setup your audio and video before joining`, and `You are the first to join`. The filled design sample is `Karen A` with avatar initials `KA`; derive production initials from the entered trimmed name rather than hardcoding the sample.
- Broadcaster copy is exactly `Get Started`, `Setup your audio and video before joining`, and `Go Live`. The action includes the captured left icon and is 133px by 48px with `#2572ED` fill and white text.
- Participant join copy is exactly `Join Now`; the participant action is 123px by 48px with `#2572ED` fill and white text.
- Populated-session copy is exactly `Get Started`, `Enter your name before joining`, `LIVE`, and `23 others in session` for the captured sample state. Render the live count from the returned session summary when available; the sample text is design content, not a hardcoded production count.
- The name field is 48px high, 8px radius, `#191B23` fill, 12px vertical and 16px horizontal padding, and 16px/24px Inter text. Its production value is the user input; the Figma `Karen A` value is the captured filled-state sample.
- The preview tile uses the browser camera stream when enabled, otherwise an 88px purple `#7E47EB` avatar with white initials or the captured person fallback. The microphone status indicator and camera/microphone controls must reflect the effective preview state.
- The camera and microphone controls use 48px height, 8px radius, `#272A31` borders/dividers, and the captured 90px combined control width. Overflow menus and settings are visual/design-only unless the existing source defines behavior; the existing browser permission flow remains functional.
- The loading state uses the captured `Starting` frame: dark preview, 64% black scrim, 56px circular progress indicator using `#2572ED` and `#BB86FC`, and exact `Going live...` copy. Permission-denied recovery preserves the preview context and may use the existing permission dialog treatment because no dedicated server/device failure frame is asserted.

**Embedded Inline SVG Assets:** Do not read or copy files from the Figma dataset at runtime. Embed the following exact native SVGs inline, keyed by asset hash and mapped to the listed controls/frames. The shared raster asset `sha256:62565362e5c77cd20444b0726229aa71dce391f7d9a52cd83755052b64e4c368` is the image/png fill used by `6066:89824`, `6007:51341`, and `6007:51391`; represent it with the existing video element and a CSS `#11131A` fallback surface, without a dataset file path.

### `sha256:170626d0c608e7ba6b1bc79b60c54f425ce52c14b60712a415ebd688d8cb5383` — microphone icon; `6066:89824` and `6007:51341`

```xml
<svg width="18" height="27" viewBox="0 0 18 27" fill="none" xmlns="http://www.w3.org/2000/svg">
<path fill-rule="evenodd" clip-rule="evenodd" d="M5.74617 1.30175C6.57967 0.468252 7.71013 0 8.88887 0C10.0676 0 11.1981 0.468252 12.0316 1.30175C12.8651 2.13524 13.3333 3.2657 13.3333 4.44444V13.3333C13.3333 14.5121 12.8651 15.6425 12.0316 16.476C11.1981 17.3095 10.0676 17.7778 8.88887 17.7778C7.71013 17.7778 6.57967 17.3095 5.74617 16.476C4.91268 15.6425 4.44443 14.5121 4.44443 13.3333V4.44444C4.44443 3.2657 4.91268 2.13524 5.74617 1.30175ZM8.88887 2.22222C8.2995 2.22222 7.73427 2.45635 7.31752 2.8731C6.90077 3.28984 6.66665 3.85507 6.66665 4.44444V13.3333C6.66665 13.9227 6.90077 14.4879 7.31752 14.9047C7.73427 15.3214 8.2995 15.5556 8.88887 15.5556C9.47824 15.5556 10.0435 15.3214 10.4602 14.9047C10.877 14.4879 11.1111 13.9227 11.1111 13.3333V4.44444C11.1111 3.85507 10.877 3.28984 10.4602 2.8731C10.0435 2.45635 9.47824 2.22222 8.88887 2.22222Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M1.11111 10C1.72476 10 2.22222 10.4975 2.22222 11.1111V13.3333C2.22222 15.1014 2.9246 16.7971 4.17484 18.0474C5.42509 19.2976 7.12078 20 8.88889 20C10.657 20 12.3527 19.2976 13.6029 18.0474C14.8532 16.7971 15.5556 15.1014 15.5556 13.3333V11.1111C15.5556 10.4975 16.053 10 16.6667 10C17.2803 10 17.7778 10.4975 17.7778 11.1111V13.3333C17.7778 15.6908 16.8413 17.9517 15.1743 19.6187C13.5073 21.2857 11.2464 22.2222 8.88889 22.2222C6.53141 22.2222 4.27048 21.2857 2.60349 19.6187C0.936505 17.9517 0 15.6908 0 13.3333V11.1111C0 10.4975 0.497461 10 1.11111 10Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M8.88889 20C9.50254 20 9.99998 20.4975 9.99998 21.1111V25.5556C9.99998 26.1692 9.50252 26.6667 8.88887 26.6667C8.27522 26.6667 7.77776 26.1692 7.77776 25.5556V21.1111C7.77776 20.4975 8.27524 20 8.88889 20Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M3.33333 25.5555C3.33333 24.9418 3.83079 24.4444 4.44444 24.4444H13.3333C13.947 24.4444 14.4444 24.9418 14.4444 25.5555C14.4444 26.1691 13.947 26.6666 13.3333 26.6666H4.44444C3.83079 26.6666 3.33333 26.1691 3.33333 25.5555Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
</svg>
```

### `sha256:8665ddd45f10290cdac79cd2082249e52aff148a1c94b028b77958f8e3927a55` — 1px control divider; both desktop details frames

```xml
<svg width="1" height="48" viewBox="0 0 1 48" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M0.5 0V48" stroke="#272A31" style="stroke:#272A31;stroke:color(display-p3 0.1529 0.1647 0.1922);stroke-opacity:1;"/>
</svg>
```

### `sha256:e259dcc54fdbbbf8a01d9d95fb9ea16ba5f256d1471e85a4b6f27ef3a82e9976` — vertical overflow dots; both desktop details frames

```xml
<svg width="4" height="18" viewBox="0 0 4 18" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M2 4.00313C3.12264 4.00313 4 3.12188 4 1.99688C4 0.890625 3.10377 4.82475e-08 2 0C0.905661 -4.78351e-08 6.60588e-07 0.890625 6.12233e-07 1.99687C5.64287e-07 3.09375 0.905661 4.00313 2 4.00313ZM2 10.9781C3.12264 10.9781 4 10.1063 4 9C4 7.90313 3.10377 7.0125 2 7.0125C0.905661 7.0125 3.54062e-07 7.90313 3.06116e-07 9C2.5858e-07 10.0875 0.905661 10.9781 2 10.9781ZM2 18C3.12264 18 4 17.1188 4 16.0031C4 14.8875 3.10377 13.9969 2 13.9969C0.90566 13.9969 4.87655e-08 14.8875 0 16.0031C-4.75361e-08 17.0906 0.90566 18 2 18Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
</svg>
```

### `sha256:753ed54d3a72771e822cbc34b89a2c8915091d85266fd17a551706133277c555` — camera icon; `6007:51341`

```xml
<svg width="26" height="17" viewBox="0 0 26 17" fill="none" xmlns="http://www.w3.org/2000/svg">
<path fill-rule="evenodd" clip-rule="evenodd" d="M17.9444 6.39341V3.16667C17.9444 1.41776 16.5267 0 14.7778 0H3.16667C1.41777 0 0 1.41776 0 3.16667V13.7222C0 15.4711 1.41777 16.8889 3.16667 16.8889H14.7778C16.5267 16.8889 17.9444 15.4711 17.9444 13.7222V10.4957L23.6642 14.5813C23.986 14.8111 24.4092 14.8418 24.7608 14.6609C25.1124 14.48 25.3333 14.1177 25.3333 13.7223V3.16677C25.3333 2.77138 25.1124 2.40913 24.7608 2.22821C24.4092 2.04728 23.986 2.07801 23.6642 2.30783L17.9444 6.39341ZM2.11111 3.16667C2.11111 2.5837 2.5837 2.11111 3.16667 2.11111H14.7778C15.3607 2.11111 15.8333 2.5837 15.8333 3.16667V13.7222C15.8333 14.3052 15.3607 14.7778 14.7778 14.7778H3.16667C2.5837 14.3052 2.11111 14.3052 2.11111 13.7222V3.16667ZM23.2222 11.6712L18.7049 8.44455L23.2222 5.21792V11.6712Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
</svg>
```

### `sha256:49d4cbc2b504055a16d55e100e8d0ac9ffbf8b2d9ad02921df02ded2a7da5911` — decorative control icon; `6007:51341`

```xml
<svg width="25" height="21" viewBox="0 0 25 21" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M17.0867 3.32947C16.8747 3.11739 16.8747 2.77355 17.0867 2.56148L19.4892 0.159056C19.7012 -0.0530186 20.0451 -0.0530187 20.2571 0.159056C20.4692 0.371131 20.4692 0.714972 20.2571 0.927047L17.8547 3.32947C17.6427 3.54154 17.2988 3.54154 17.0867 3.32947Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M0.172439 6.57356C-0.0396362 6.78563 -0.0396362 7.12947 0.172439 7.34155C0.384513 7.55362 0.728355 7.55362 0.940429 7.34155L7.32016 0.961813C7.53224 0.749738 7.53224 0.405897 7.32017 0.193822C7.10809 -0.018253 6.76425 -0.0182526 6.55217 0.193822L0.172439 6.57356Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M0.222811 2.22248C0.0107365 2.43456 0.0107365 2.7784 0.222811 2.99047C0.434886 3.20255 0.778727 3.20255 0.990802 2.99047L3.01245 0.968823C3.22453 0.756749 3.22453 0.412907 3.01245 0.200833C2.80038 -0.0112422 2.45653 -0.0112421 2.24446 0.200833L0.222811 2.22248Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M0.159056 11.6556C-0.0530187 11.4435 -0.0530187 11.0997 0.159056 10.8876L10.8179 0.228704C11.03 0.0166296 11.3738 0.0166297 11.5859 0.228704C11.798 0.440779 11.798 0.78462 11.5859 0.996695L0.927047 11.6556C0.714972 11.8676 0.371131 11.8676 0.159056 11.6556Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M13.849 1.49865C13.6369 1.71073 13.6369 2.05457 13.849 2.26664C14.0611 2.47872 14.4049 2.47872 14.617 2.26664L15.9169 0.966693C16.129 0.754618 16.129 0.410777 15.9169 0.198703C15.7048 -0.0133722 15.361 -0.0133723 15.1489 0.198703L13.849 1.49865Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M0.176004 15.9396C-0.036071 15.7275 -0.036071 15.3837 0.176004 15.1716L5.43458 9.913C5.64666 9.70093 5.9905 9.70093 6.20257 9.913C6.41465 10.1251 6.41465 10.4689 6.20257 10.681L0.943994 15.9396C0.73192 16.1516 0.388079 16.1516 0.176004 15.9396Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M0.163081 19.4852C-0.0489935 19.6973 -0.0489935 20.0411 0.163081 20.2532C0.375156 20.4653 0.718997 20.4653 0.931072 20.2532L7.03813 14.1461C7.25021 13.934 7.25021 13.5902 7.03813 13.3781C6.82606 13.166 6.48222 13.166 6.27014 13.3781L0.163081 19.4852Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M18.4764 5.47251C18.2643 5.68459 18.2643 6.02843 18.4764 6.2405C18.6884 6.45258 19.0323 6.45258 19.2443 6.2405L24.4063 1.07855C24.6184 0.866477 24.6184 0.522636 24.4063 0.310561C24.1942 0.098486 23.8504 0.0984859 23.6383 0.310561L18.4764 5.47251Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M18.4511 10.5667C18.2391 10.3546 18.2391 10.0107 18.4511 9.79866L23.6572 4.5926C23.8693 4.38052 24.2131 4.38052 24.4252 4.5926C24.6373 4.80467 24.6373 5.14851 24.4252 5.36059L19.2191 10.5667C19.007 10.7787 18.6632 10.7787 18.4511 10.5667Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M18.8586 13.692C18.6465 13.904 18.6465 14.2479 18.8586 14.46C19.0706 14.672 19.4145 14.672 19.6266 14.46L24.4353 9.65125C24.6473 9.43917 24.6473 9.09533 24.4353 8.88326C24.2232 8.67118 23.8793 8.67118 23.6673 8.88326L18.8586 13.692Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M20.2119 17.4075C19.9998 17.1954 19.9998 16.8515 20.2119 16.6395L23.7396 13.1117C23.9517 12.8996 24.2955 12.8996 24.5076 13.1117C24.7197 13.3238 24.7197 13.6676 24.5076 13.8797L20.9799 17.4075C20.7678 17.6195 20.4239 17.6195 20.2119 17.4075Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M9.15259 5.08607C10.0064 4.23227 11.1644 3.75261 12.3719 3.75261C13.5793 3.75261 14.7373 4.23227 15.5911 5.08607C16.4449 5.93987 16.9246 7.09788 16.9246 8.30534C16.9246 9.5128 16.4449 10.6708 15.5911 11.5246C14.7373 12.3784 13.5793 12.8581 12.3719 12.8581C11.1644 12.8581 10.0064 12.3784 9.15259 11.5246C8.29879 10.6708 7.81913 9.5128 7.81913 8.30534C7.81913 7.09788 8.29879 5.93987 9.15259 5.08607ZM12.3719 5.38176C11.5965 5.38176 10.8529 5.68978 10.3046 6.23806C9.7563 6.78633 9.44828 7.52996 9.44828 8.30534C9.44828 9.08072 9.7563 9.82435 10.3046 10.3726C10.8529 10.9209 11.5965 11.2289 12.3719 11.2289C13.1472 11.2289 13.8909 10.9209 14.4391 10.3726C14.9874 9.82435 15.2954 9.08072 15.2954 8.30534C15.2954 7.52996 14.9874 6.78633 14.4391 6.23806C13.8909 5.68978 13.1472 5.38176 12.3719 5.38176Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path d="M8.70746 16.8232C9.67932 15.8513 10.9975 15.3053 12.3719 15.3053C13.7463 15.3053 15.0644 15.8513 16.0363 16.8232C16.8991 17.686 17.4263 18.8217 17.5337 20.0274C17.5736 20.4755 17.9693 20.8064 18.4174 20.7665C18.8655 20.7265 19.1964 20.3309 19.1564 19.8828C19.0152 18.298 18.3223 16.8052 17.1883 15.6712C15.9109 14.3938 14.1784 13.6762 12.3719 13.6762C10.5654 13.6762 8.83286 14.3938 7.55547 15.6712C6.42141 16.8052 5.72856 18.298 5.58734 19.8828C5.5474 20.3309 5.87829 20.7265 6.32639 20.7665C6.7745 20.8064 7.17013 20.4755 7.21006 20.0274C7.3175 18.8217 7.84467 17.686 8.70746 16.8232Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
</svg>
```

### `sha256:40e5dd91ff850a7e8bd1c4bcaa4e8e516b316964475bf9284b5577d825fd133c` — settings icon; `6066:89824`, `6007:51341`, and `6007:51418`

```xml
<svg width="22" height="24" viewBox="0 0 22 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path fill-rule="evenodd" clip-rule="evenodd" d="M6.57218 12C6.57218 14.4109 8.5249 16.3637 10.9358 16.3637C13.3358 16.3637 15.2994 14.4109 15.2994 12C15.2994 9.58911 13.3467 7.63638 10.9358 7.63638C8.5249 7.63638 6.57218 9.58911 6.57218 12ZM8.75399 12C8.75399 10.8 9.73581 9.8182 10.9358 9.8182C12.1358 9.8182 13.1176 10.8 13.1176 12C13.1176 13.2 12.1358 14.1818 10.9358 14.1818C9.73581 14.1818 8.75399 13.2 8.75399 12Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M10.6958 24H11.1758C12.0485 24 12.8667 23.6618 13.4994 23.04C14.1212 22.4182 14.4594 21.6 14.4594 20.7273V20.52C14.4594 20.3236 14.503 20.1382 14.6012 19.9745C14.6994 19.8109 14.8303 19.6691 15.0048 19.5709L15.4739 19.2982C15.8121 19.1127 16.2048 19.0909 16.5976 19.32L16.7285 19.3855C17.4703 19.8109 18.3758 19.9309 19.2048 19.7127C20.0558 19.4945 20.7539 18.9491 21.2012 18.1855L21.4303 17.7709C21.8667 17.0182 21.9867 16.1345 21.7576 15.2945C21.5285 14.4545 20.983 13.7455 20.1976 13.2873L20.0667 13.2218C19.8921 13.1236 19.7612 12.9818 19.663 12.8182C19.5758 12.6436 19.5212 12.4582 19.5212 12.2618V11.7164C19.5103 11.5309 19.5648 11.3345 19.663 11.1709C19.7612 11.0073 19.8921 10.8764 20.0776 10.7673L20.2412 10.6582C20.9939 10.2218 21.5285 9.51273 21.7576 8.67273C21.9867 7.83273 21.8667 6.94909 21.4303 6.19636L21.1903 5.78182C20.7539 5.02909 20.0448 4.49455 19.2048 4.26545C18.3648 4.03636 17.4703 4.15636 16.7503 4.57091L16.5539 4.68C16.2158 4.86545 15.7903 4.86545 15.463 4.68L14.9939 4.40727C14.8194 4.32 14.6885 4.17818 14.5903 4.01455C14.503 3.85091 14.4485 3.65455 14.4485 3.46909V3.27273C14.4485 2.4 14.1103 1.58182 13.4885 0.96C12.8667 0.338182 12.0485 0 11.1758 0H10.6958C9.82303 0 8.99394 0.338182 8.38303 0.96C7.76121 1.58182 7.42303 2.4 7.42303 3.27273V3.46909C7.42303 3.65455 7.36848 3.85091 7.28121 4.01455C7.18303 4.17818 7.04121 4.32 6.87758 4.41818L6.40848 4.68C6.0703 4.87636 5.67758 4.89818 5.27394 4.66909L5.14303 4.60364C4.3903 4.16727 3.50667 4.04727 2.66667 4.27636C1.83758 4.49455 1.10667 5.05091 0.681212 5.79273L0.441212 6.20727C0.00484848 6.96 -0.104242 7.84364 0.113939 8.68364C0.34303 9.53455 0.877576 10.2327 1.58667 10.6473L1.80485 10.7891C1.96848 10.8764 2.1103 11.0182 2.18667 11.1709C2.27394 11.3345 2.32848 11.52 2.32848 11.7055V12.2727C2.32848 12.4582 2.28485 12.6545 2.18667 12.8182C2.08848 12.9927 1.95758 13.1236 1.77212 13.2327L1.6303 13.32C0.877576 13.7564 0.34303 14.4655 0.113939 15.3055C-0.115152 16.1564 0.00484848 17.0291 0.441212 17.7927L0.692121 18.1964C1.11758 18.9491 1.84848 19.4945 2.67758 19.7236C3.51758 19.9527 4.40121 19.8327 5.12121 19.4182L5.31758 19.3091C5.65576 19.1236 6.08121 19.1236 6.40848 19.3091L6.87758 19.5818C7.05212 19.68 7.18303 19.8218 7.28121 19.9855C7.36848 20.1491 7.42303 20.3455 7.42303 20.5309V20.7273C7.42303 21.6 7.76121 22.4182 8.38303 23.04C9.00485 23.6618 9.82303 24 10.6958 24ZM7.49939 17.4218C6.99758 17.1382 6.44121 16.9855 5.86303 16.9855C5.28485 16.9855 4.71758 17.1382 4.2703 17.4109L4.07394 17.52C3.82303 17.6618 3.52848 17.7055 3.24485 17.6291C2.96121 17.5527 2.72121 17.3673 2.57939 17.1164L2.33939 16.7018C2.19758 16.4509 2.15394 16.1564 2.2303 15.8727C2.30667 15.5891 2.48121 15.3491 2.75394 15.1964L2.89576 15.1091C3.39758 14.8255 3.81212 14.4109 4.09576 13.9091C4.3903 13.4073 4.53212 12.84 4.53212 12.2727V11.7055C4.53212 11.1382 4.36848 10.5818 4.08485 10.08C3.80121 9.57818 3.38667 9.17455 2.9503 8.92364L2.73212 8.78182C2.48121 8.64 2.29576 8.41091 2.21939 8.12727C2.15394 7.84364 2.18667 7.54909 2.32848 7.29818L2.57939 6.88364C2.72121 6.63273 2.96121 6.44727 3.23394 6.38182C3.51758 6.30545 3.81212 6.33818 4.09576 6.50182L4.22667 6.56727C5.20848 7.14545 6.49576 7.14545 7.49939 6.56727L7.96848 6.30546C8.4703 6.01091 8.88485 5.59636 9.16848 5.10545C9.45212 4.60364 9.60485 4.04727 9.60485 3.46909V3.27273C9.60485 2.98909 9.72485 2.70545 9.92121 2.49818C10.1285 2.30182 10.4121 2.18182 10.6958 2.18182H11.1758C11.4594 2.18182 11.743 2.30182 11.9503 2.49818C12.1467 2.70545 12.2667 2.98909 12.2667 3.27273V3.48C12.2667 4.04727 12.4194 4.61455 12.703 5.11636C12.9867 5.60727 13.4012 6.02182 13.8921 6.30546L14.3612 6.57818C15.3539 7.15636 16.6739 7.14545 17.6012 6.6L17.7976 6.49091C18.0485 6.34909 18.3539 6.30545 18.6267 6.38182C18.9103 6.45818 19.1503 6.63273 19.2921 6.88364L19.5321 7.29818C19.6739 7.54909 19.7176 7.85455 19.6412 8.12727C19.5648 8.4 19.3903 8.64 19.1285 8.79273L18.9758 8.88C18.4739 9.16364 18.0594 9.57818 17.7758 10.08C17.4921 10.5709 17.3394 11.1491 17.3394 11.7164V12.2618C17.3394 12.8291 17.4921 13.3964 17.7758 13.8982C18.0594 14.4 18.4739 14.8145 19.0085 15.12L19.1394 15.1855C19.3903 15.3273 19.5758 15.5782 19.6521 15.8509C19.7176 16.1345 19.6848 16.4291 19.5321 16.6909L19.303 17.1055C19.1503 17.3564 18.9212 17.5309 18.6376 17.6073C18.3539 17.6836 18.0485 17.6509 17.7758 17.4873L17.6448 17.4218C16.6521 16.8436 15.3648 16.8436 14.3721 17.4218L13.903 17.6945C13.4012 17.9891 12.9867 18.3927 12.703 18.8945C12.4194 19.3964 12.2667 19.9636 12.2667 20.5309V20.7273C12.2667 21.0218 12.1576 21.2945 11.9503 21.5018C11.743 21.7091 11.4703 21.8182 11.1758 21.8182H10.6958C10.4012 21.8182 10.1285 21.7091 9.9103 21.5018C9.70303 21.2945 9.59394 21.0218 9.59394 20.7273V20.52C9.59394 19.9418 9.44121 19.3855 9.15758 18.8836C8.87394 18.3927 8.45939 17.9782 7.96848 17.6945L7.49939 17.4218Z" fill="#EFF0FA" style="fill:#EFF0FA;fill:color(display-p3 0.9373 0.9412 0.9804);fill-opacity:1;"/>
</svg>
```

### `sha256:8a6134ef4b1bcddd64caf905753940cec322185733d8dbcaf4633e18871470f1` — circular progress stroke; `6007:51391`

```xml
<svg width="56" height="56" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">
<path fill-rule="evenodd" clip-rule="evenodd" d="M28 56C43.464 56 56 43.464 56 28C56 12.536 43.464 0 28 0L28 5.09091C40.6523 5.09091 50.9091 15.3477 50.9091 28C50.9091 40.6523 40.6523 50.9091 28 50.9091C15.3477 50.9091 5.09091 40.6523 5.09091 28L0 28C0 43.464 12.536 56 28 56Z" fill="#2572ED" style="fill:#2572ED;fill:color(display-p3 0.1451 0.4471 0.9294);fill-opacity:1;"/>
</svg>
```

### `sha256:af1aa7538688cdddfc6f090328ec8b145118cd05fe8949dbfda7bf95116ff5cf` — Go Live leading icon; `6007:51341`

```xml
<svg width="18" height="14" viewBox="0 0 18 14" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M3.79307 1.39691C4.11261 1.07728 4.11253 0.559133 3.7929 0.239599C3.47327 -0.0799346 2.95512 -0.0798564 2.63559 0.239774C0.948022 1.92785 0 4.21707 0 6.60401C0 8.99095 0.948022 11.2802 2.63559 12.9682C2.95512 13.2879 3.47327 13.288 3.7929 12.9684C4.11253 12.6489 4.11261 12.1307 3.79307 11.8111C2.41234 10.43 1.63668 8.55696 1.63668 6.60401C1.63668 4.65106 2.41234 2.77806 3.79307 1.39691Z" fill="white" style="fill:white;fill-opacity:1;"/>
<path d="M15.3644 0.239774C15.0449 -0.0798564 14.5267 -0.0799346 14.2071 0.239599C13.8875 0.559133 13.8874 1.07728 14.2069 1.39691C15.5877 2.77806 16.3633 4.65106 16.3633 6.60401C16.3633 8.55696 15.5877 10.43 14.2069 11.8111C13.8874 12.1307 13.8875 12.6489 14.2071 12.9684C14.5267 13.288 15.0449 13.2879 15.3644 12.9682C17.052 11.2802 18 8.99095 18 6.60401C18 4.21707 17.052 1.92785 15.3644 0.239774Z" fill="white" style="fill:white;fill-opacity:1;"/>
<path d="M6.10857 3.70504C6.42833 3.38563 6.42862 2.86749 6.10921 2.54773C5.78981 2.22797 5.27166 2.22768 4.9519 2.54709C4.4193 3.0791 3.99678 3.71087 3.7085 4.40629C3.42023 5.1017 3.27184 5.84712 3.27184 6.59992C3.27184 7.35272 3.42023 8.09813 3.7085 8.79355C3.99678 9.48896 4.4193 10.1207 4.9519 10.6528C5.27166 10.9722 5.78981 10.9719 6.10921 10.6521C6.42862 10.3323 6.42833 9.8142 6.10857 9.4948C5.72814 9.11479 5.42634 8.66352 5.22042 8.1668C5.01451 7.67007 4.90853 7.13763 4.90853 6.59992C4.90853 6.06221 5.01451 5.52977 5.22042 5.03304C5.42634 4.53631 5.72814 4.08505 6.10857 3.70504Z" fill="white" style="fill:white;fill-opacity:1;"/>
<path d="M13.0481 2.55527C12.7283 2.23587 12.2102 2.23615 11.8908 2.55591C11.5714 2.87567 11.5717 3.39382 11.8914 3.71322C12.2719 4.09323 12.5737 4.5445 12.7796 5.04122C12.9855 5.53795 13.0915 6.07039 13.0915 6.6081C13.0915 7.14582 12.9855 7.67826 12.7796 8.17498C12.5737 8.6717 12.2719 9.12297 11.8914 9.50298C11.5717 9.82239 11.5714 10.3405 11.8908 10.6603C12.2102 10.98 12.7283 10.9803 13.0481 10.6609C13.5807 10.1289 14.0032 9.49715 14.2915 8.80173C14.5798 8.10632 14.7282 7.3609 14.7282 6.6081C14.7282 5.8553 14.5798 5.10989 14.2915 4.41447C14.0032 3.71906 13.5807 3.08728 13.0481 2.55527Z" fill="white" style="fill:white;fill-opacity:1;"/>
<path fill-rule="evenodd" clip-rule="evenodd" d="M8.99998 4.14902C7.64411 4.14902 6.54496 5.24817 6.54496 6.60404C6.54496 7.95991 7.64411 9.05906 8.99998 9.05906C10.3559 9.05906 11.455 7.95991 11.455 6.60404C11.455 5.24817 10.3559 4.14902 8.99998 4.14902ZM8.18164 6.60404C8.18164 6.15208 8.54803 5.7857 8.99998 5.7857C9.45194 5.7857 9.81832 6.15208 9.81832 6.60404C9.81832 7.05599 9.45194 7.42238 8.99998 7.42238C8.54803 7.42238 8.18164 7.05599 8.18164 6.60404Z" fill="white" style="fill:white;fill-opacity:1;"/>
</svg>
```

### `sha256:67f9017f6c5b20d75cb1de86f9e173ef71a1f7b9caa624b697e4ab2029bcf540` — `LIVE` status dot; `6007:51418`

```xml
<svg width="14" height="14" viewBox="0 0 14 14" fill="none" xmlns="http://www.w3.org/2000/svg">
<circle cx="6.66667" cy="6.66667" r="6.66667" fill="#FFEDEC" style="fill:#FFEDEC;fill:color(display-p3 1.0000 0.9294 0.9255);fill-opacity:1;"/>
</svg>
```

Use the project's existing styling conventions and keep UC-required controls functional. Design-only controls remain visual. If a server/device failure has no dedicated frozen frame, preserve the preview context and use the existing feedback/dialog styling rather than inventing a new page.

## Prompt C: Frontend Logic and API Integration

### Objective: Connect the pre-join component to the session join and state APIs and implement the successful flow.

Continue working on the pre-join component in `finalsource/fe/src/App.tsx`. Keep the existing local React state and browser `getUserMedia` integration, but replace the current no-op join button with the API-backed UC-02 flow. Use the project's existing Axios dependency or the established request approach; do not add a new HTTP library.

### Request Payload

For the current `sessionId` and authenticated session access token, send:

```json
{
  "displayName": "Alex Morgan",
  "microphoneEnabled": false,
  "cameraEnabled": false,
  "microphoneDeviceId": null,
  "cameraDeviceId": null,
  "speakerDeviceId": null,
  "virtualBackgroundId": null
}
```

Send `Authorization`, `Content-Type: application/json`, and one opaque `Idempotency-Key` to `POST /api/v1/sessions/{sessionId}/participants`. Generate the key with the existing browser-safe UUID convention once per logical join command, keep it stable while retrying that same command, and create a new key when the command payload changes. Device IDs and virtual background remain null unless an existing preview control supplies a value.

### Success Response

The 201 response is the normalized success wrapper from Prompt A. Read the participant, session, nullable stream, media, and view objects from `response.data.data`.

When successful:

1. Stop showing the preview submission state and retain the returned participant identity and effective microphone/camera state.
2. Hydrate the active-session representation from the returned session summary, stream, media preference, and view preference.
3. Render the joined session and participant tile, using the returned display name, role, and effective media flags rather than the requested flags.
4. Use the existing application shell/routing convention to transition to the active-session view. If the current source has no session view yet, add the smallest local view-state transition needed for the returned session; do not invent a different API path.
5. If the active-session view needs a fresh canonical representation, request `GET /api/v1/sessions/{sessionId}/state` with the same authenticated context and hydrate only its normalized response data; the read path performs no domain writes.

Preserve the preview context when a join fails. Do not expose authorization headers or raw request payloads in UI errors or logs.

## Prompt D: Validation and Error Handling

### Objective: Complete client-side validation, loading state, and error handling.

Refine the join function in the pre-join component and keep the browser media permission flow independent from the server join mutation.

### Loading State

When the join submission is pending:

- Disable the `Join Now` or `Go Live` action and prevent duplicate submissions.
- Keep the entered name, media selections, preview tile, and device controls visible; device controls may be disabled while their own permission request is pending.
- Show the captured `Going live...` scrim/progress treatment for the broadcaster flow. For the participant flow, use the existing button loading treatment without changing the frozen participant copy.
- Do not mutate the preview state or generate a second idempotency key until the request has completed.

### API Error

If the join API or the optional session-state read returns an error:

- Preserve the preview context and the current name/media selections.
- Display the API's returned `message` when present; otherwise use the existing generic error fallback. Do not invent a new server message.
- Display the recovery message in the existing inline/dialog feedback area associated with the pre-join view, and allow the participant to correct the name or retry.
- Treat 400, 401, 403, 404, 409, 422, and 503 according to the server status; a failed request must not render a joined participant or claim success.
- If browser media access fails, retain the existing permission dialog behavior and keep the preview context; this is separate from the server join response.

### Client-Side Validation

Before calling `POST /api/v1/sessions/{sessionId}/participants`, trim the display name and require a length from 1 through 50. Bind the validation message to the display-name field and do not send the request when validation fails. Use `maxLength=50` in the input while still validating the trimmed value. Send boolean media flags from the effective preview state, where an unavailable, denied, or viewer-controlled device is false. Backend validation remains authoritative for identity, session status, capacity, duplicate membership, virtual-background activity, authorization, and idempotency.
