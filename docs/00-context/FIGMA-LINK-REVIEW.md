# Figma Link Review

## Purpose and usage

This file is the sole downstream mapping authority for the frozen offline Figma dataset. Do not edit the immutable use-case files under `docs/01-inception/use-cases/` or the API contracts under `docs/01-inception/api-contracts/` to refresh design evidence.

On 2026-09-28, the researcher supplied this canonical file:

- File: `100ms UI Kit - Video Conferencing and Live Streaming UI Kit (Community)`
- File key: `lCvn1rB7IdRchqAuEatJJp`
- Researcher-supplied entry URL: `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=4732-52930&p=f&t=j36NZHD1FHTtsjeD-0`

The entry URL opens the `Hello World` page, but browser inspection of the same confirmed file exposed twelve child pages under `Live Streaming` and `Video Conferencing`. Each UC below is mapped to its **scoped frame node IDs** inside those verified pages rather than capturing full-page root nodes.

## Use-case and API coverage

| UC | Use case | Source UC | Primary page | Additional approved pages | Related APIs | Replacement URL |
|---|---|---|---|---|---|---|
| UC-001 | Review Join Preview and Permissions | `docs/01-inception/use-cases/uc-01-review-join-preview-and-permissions.md` | `6007:51246` | `6007:51266`, `6007:51296`, `6007:51317`, `6066:89729`, `6066:89749`, `6066:89779` | `NOT_APPLICABLE` (client-local) | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-51246` |
| UC-002 | Join a Session | `docs/01-inception/use-cases/uc-02-join-a-session.md` | `6066:89824` | `6007:51341`, `6007:51391`, `6007:51418` | `API-SESSION-JOIN`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6066-89824` |
| UC-003 | Start a Live Stream | `docs/01-inception/use-cases/uc-03-start-a-live-stream.md` | `6007:87452` | `6007:51102`, `6007:87457`, `6007:87462`, `6007:87294` | `API-LIVE-STREAM-CONTROL`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-87452` |
| UC-004 | Stop a Live Stream | `docs/01-inception/use-cases/uc-04-stop-a-live-stream.md` | `6007:87446` | `6007:87130` | `API-LIVE-STREAM-CONTROL`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-87446` |
| UC-005 | Watch a Live Stream | `docs/01-inception/use-cases/uc-05-watch-a-live-stream.md` | `6007:87420` | `6007:51398`, `6007:87410`, `6007:87425` | `API-LIVE-STREAM-VIEW`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-87420` |
| UC-006 | Request Stage Access | `docs/01-inception/use-cases/uc-06-request-stage-access.md` | `6007:87266` | `6007:87261`, `6007:87286` | `API-STAGE-REQUEST-CREATE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-87266` |
| UC-007 | Respond to a Stage Request | `docs/01-inception/use-cases/uc-07-respond-to-a-stage-request.md` | `6007:87235` | `6007:87241`, `6007:87247`, `6007:87253` | `API-STAGE-REQUEST-CREATE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-87235` |
| UC-008 | View Session Participants | `docs/01-inception/use-cases/uc-08-view-session-participants.md` | `6007:58204` | `6007:58211`, `6007:58218` | `API-PARTICIPANT-LIST`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58204` |
| UC-009 | Send a Chat Message | `docs/01-inception/use-cases/uc-09-send-a-chat-message.md` | `6007:58181` | `6007:58174`, `6007:58188` | `API-CHAT-MESSAGE-CREATE`, `API-CHAT-MESSAGE-LIST` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58181` |
| UC-010 | Send an Emoji Reaction | `docs/01-inception/use-cases/uc-10-send-an-emoji-reaction.md` | `6007:58047` | `6045:42131` | `API-REACTION-CREATE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58047` |
| UC-011 | Share Presentation Content | `docs/01-inception/use-cases/uc-11-share-presentation-content.md` | `6007:58057` | `6007:58063`, `6007:58070`, `6007:87336`, `6007:87343`, `6007:77993` | `API-CONTENT-SHARE-CONTROL`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58057` |
| UC-012 | Configure Audio and Video Devices | `docs/01-inception/use-cases/uc-12-configure-audio-and-video-devices.md` | `6007:51133` | `6007:51161`, `6066:89800` | `API-PREFERENCES-UPDATE`, `API-SESSION-JOIN`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-51133` |
| UC-013 | Select a Virtual Background | `docs/01-inception/use-cases/uc-13-select-a-virtual-background.md` | `6026:1184330` | `6026:1184356` | `API-PREFERENCES-UPDATE`, `API-SESSION-JOIN`, `API-BACKGROUND-LIST`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6026-1184330` |
| UC-014 | Change Session Layout | `docs/01-inception/use-cases/uc-14-change-session-layout.md` | `6007:96237` | `6007:96344`, `6007:96540`, `6007:96324`, `6007:87353`, `6007:87359`, `6007:77668`, `6007:77774`, `6007:77874`, `6007:78001`, `6007:58080` | `API-PREFERENCES-UPDATE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-96237` |
| UC-015 | Pin or Spotlight a Participant | `docs/01-inception/use-cases/uc-15-pin-or-spotlight-a-participant.md` | `6007:57911` | `6007:57904`, `6007:58234`, `6073:21769` | `API-PREFERENCES-UPDATE`, `API-SPOTLIGHT-UPDATE`, `API-PARTICIPANT-LIST`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-57911` |
| UC-016 | Control Session Recording | `docs/01-inception/use-cases/uc-16-control-session-recording.md` | `6007:57969` | `6007:57964`, `6007:57974`, `6007:57979` | `API-RECORDING-CONTROL`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-57969` |
| UC-017 | Leave a Session | `docs/01-inception/use-cases/uc-17-leave-a-session.md` | `6007:58149` | `6007:58163`, `6007:87165`, `6007:87163` | `API-SESSION-DEPARTURE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58149` |
| UC-018 | End a Session for Everyone | `docs/01-inception/use-cases/uc-18-end-a-session-for-everyone.md` | `6007:58165` | `6007:58147`, `6007:87132`, `6007:87130` | `API-SESSION-DEPARTURE`, `API-SESSION-STATE` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-58165` |

## Unique approved capture pages

Parent page provenance for the scoped frame/section IDs above. Capture tools should use the scoped frame node IDs in `Use-case and API coverage` rather than capturing entire pages.

| Product | Page | Node ID | Replacement URL |
|---|---|---|---|
| Live Streaming | Desktop / Preview | `6007:49584` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-49584` |
| Live Streaming | Desktop / Features | `6007:86770` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-86770` |
| Live Streaming | Desktop / Layouts | `6007:96234` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-96234` |
| Live Streaming | Mobile / Preview | `6012:44409` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6012-44409` |
| Live Streaming | Mobile / Features | `6012:90506` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6012-90506` |
| Live Streaming | Mobile / Layouts | `6012:102740` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6012-102740` |
| Video Conferencing | Desktop / Preview | `6066:89727` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6066-89727` |
| Video Conferencing | Desktop / Features | `6007:55138` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-55138` |
| Video Conferencing | Desktop / Layouts | `6007:77656` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-77656` |
| Video Conferencing | Mobile / Preview | `6066:89005` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6066-89005` |
| Video Conferencing | Mobile / Features | `6012:52233` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6012-52233` |
| Video Conferencing | Mobile / Layouts | `6012:78022` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6012-78022` |

## UC-001 approved capture sections

These section IDs were verified from plugin metadata inside the approved Preview pages. Reference provenance only; actual UC-001 capture nodes use the seven desktop frame IDs listed in `Use-case and API coverage`.

| Product | Section | Parent page | Node ID | Replacement URL |
|---|---|---|---|---|
| Live Streaming | Preview Flow - Broadcaster | Desktop / Preview `6007:49584` | `6007:51245` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6007-51245` |
| Video Conferencing | Preview Flow | Desktop / Preview `6066:89727` | `6066:89728` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6066-89728` |
| Video Conferencing | Preview Flow | Mobile / Preview `6066:89005` | `6066:89006` | `https://www.figma.com/design/lCvn1rB7IdRchqAuEatJJp/100ms-UI-Kit---Video-Conferencing-and-Live-Streaming-UI-Kit--Community-?node-id=6066-89006` |

## Dataset capture conditions

- All 18 current frozen UC files have one exact primary replacement mapping scoped to its bounded frame node IDs (matching the desktop-only capture set).
- The 15 API contracts are covered through the `Related APIs` mappings; UC-001 remains explicitly client-local.
- All approved pages were verified in the researcher-confirmed file through the visible Figma Pages sidebar.
- Capture must deduplicate exact file-key/node-ID pairs using the scoped frame nodes in `Use-case and API coverage` (without capturing full pages or excluded mobile nodes).
- A node is complete only when every artifact in `resource/figma-design-dataset/CAPTURE-SPEC.md` exists and all checksums pass.
- Do not store cookies, OAuth tokens, credentials, or short-lived Figma asset URLs.
