---
artifact_type: use-case-specification
status: Frozen
uc_id: UC-17
uc_name: "Leave a Session"
---

# UC-17: Leave a Session

## Functional Use-Case Specification

### Use Case ID

UC-17

### Use Case Name

Leave a Session

### Description

As a participant, I want to leave the session so that my participation ends while the session remains available to others.

### Actor(s)

Participant; Session Service.

### Priority

High

### Trigger

The participant chooses Leave from the session controls.

### Pre-Condition(s)

PRE-1: The participant is viewing the joined-session interface.

### Post-Condition(s)

POST-1: The client displays the returned post-leave state.
POST-2: The interface no longer presents the participant as joined.

### Basic Flow

Flow ID: BF-1

BF-1.1: The participant opens the leave control.
BF-1.2: The client presents the confirmation shown by the design.
BF-1.3: The participant confirms Leave.
BF-1.4: The client submits the departure request.
BF-1.5: The system returns the departure representation.
BF-1.6: The client displays the post-leave message.

### Alternative Flow

AF-1: Cancel leave confirmation

3a : The participant cancels the confirmation.
3b : The client closes the dialog and restores the session interface.

### Exception Flow

EF-1: Session departure fails

5a : The session service cannot complete the action.
5b : The client displays the returned failure state and keeps the session interface available.

### Related UI

- Video Conferencing Desktop Features (`6007:58149` Leave Session Dialog, `6007:58163` Left `"You left the meeting"`) — used for video conference sessions.
- Live Streaming Desktop Features (`6007:87165` Leave Session Dialog, `6007:87163` Left `"You left the stream"`) — used for live stream sessions.

### Related API IDs

API-SESSION-DEPARTURE.
API-SESSION-STATE.

### Notes

Desktop-only viewport scope; mobile UI is out of scope. Dialog and post-leave copy follow session kind (`"You left the meeting"` for video conferencing vs `"You left the stream"` for live streaming); the `"Rejoin"` button shown on `6007:58163`/`6007:87163` is design-only outside UC-17 departure scope. The shared model defines trusted context, persistence mapping, and query helpers. Server mutation execution uses MutationGateway. API command dispatch selects the named operation. Read operations have no domain writes.

## UML Model

~~~plantuml
@startuml
hide empty members
enum SessionStatus {
  LOBBY
  LIVE
  ENDED
}
enum ParticipantRole {
  HOST
  BROADCASTER
  VIEWER
  STAGE_PARTICIPANT
}
enum ParticipantStatus {
  JOINED
  LEFT
}
enum StageRequestStatus {
  PENDING
  ACCEPTED
  REJECTED
  CANCELLED
}
enum ShareStatus {
  ACTIVE
  STOPPED
}
enum DepartureKind {
  LEAVE
  END
}
class DateTime <<datatype>> {
}
note right of DateTime: Used only as a type.
class RequestContext {
  {static} principalId: String
  {static} participantId: String
  {static} sessionId: String
  {static} authenticated: Boolean
}
class Session {
  id: String
  status: SessionStatus
  version: Integer
}
class Participant {
  id: String
  sessionId: String
  principalId: String
  role: ParticipantRole
  status: ParticipantStatus
  leftAt: DateTime
  microphoneEnabled: Boolean
  cameraEnabled: Boolean
  version: Integer
}
class StageRequest {
  sessionId: String
  participantId: String
  status: StageRequestStatus
  decidedAt: DateTime
  version: Integer
}
class ContentShare {
  sessionId: String
  ownerParticipantId: String
  status: ShareStatus
  version: Integer
  stoppedAt: DateTime
}
class Departure {
  id: String
  sessionId: String
  participantId: String
  kind: DepartureKind
  createdAt: DateTime
}
class DepartureCommand {
  sessionId: String
  actorParticipantId: String
  kind: DepartureKind
  expectedVersion: Integer
  idempotencyKey: String
}
class SessionService {
  leave(command: DepartureCommand, session: Session): Departure
}
note right of RequestContext
Request-local trusted adapter data; not a process-global singleton.
Principal and session are decoded from the authenticated session access token.
participantId resolves the principal's membership.
end note
@enduml
~~~
