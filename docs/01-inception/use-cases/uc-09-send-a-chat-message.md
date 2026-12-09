---
artifact_type: use-case-specification
status: Frozen
uc_id: UC-09
uc_name: "Send a Chat Message"
---

# UC-09: Send a Chat Message

## Functional Use-Case Specification

### Use Case ID

UC-09

### Use Case Name

Send a Chat Message

### Description

As a participant, I want to send a chat message so that I can communicate with people in the session.

### Actor(s)

Participant; Collaboration Service.

### Priority

High

### Trigger

The participant opens chat, enters text, and chooses Send.

### Pre-Condition(s)

PRE-1: The client displays the session chat panel.

### Post-Condition(s)

POST-1: The client displays the message returned by the system.

### Basic Flow

Flow ID: BF-1

BF-1.1: The participant opens the chat panel.
BF-1.2: The client displays the returned message history.
BF-1.3: The participant enters a message and chooses Send.
BF-1.4: The client submits the message.
BF-1.5: The system returns the created message.
BF-1.6: The client appends it to the visible conversation.

### Alternative Flow

AF-1: Close chat without sending

3a : The participant closes chat without sending.
3b : The client restores the session layout.

### Exception Flow

EF-1: Message creation fails

5a : The collaboration service cannot create the message.
5b : The client displays a failure notice and preserves the entered text.

### Related UI

- Video Conferencing Desktop Features (`6007:58181` Messages & Pinned, `6007:58174` Empty Chat, `6007:58188` New Messages).

### Related API IDs

API-CHAT-MESSAGE-CREATE.
API-CHAT-MESSAGE-LIST.

### Notes

Desktop-only viewport scope; mobile UI is out of scope. Message pinning/moderation options outside sending and viewing messages remain design-only within UC-09. The shared model defines trusted context, persistence mapping, and query helpers. Server mutation execution uses MutationGateway. API command dispatch selects the named operation. Read operations have no domain writes.

## UML Model

~~~plantuml
@startuml
hide empty members
enum SessionStatus {
  LOBBY
  LIVE
  ENDED
}
enum ParticipantStatus {
  JOINED
  LEFT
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
  status: ParticipantStatus
}
class ChatMessage {
  id: String
  sessionId: String
  senderParticipantId: String
  body: String
  sentAt: DateTime
  sequence: Integer
}
class ChatCommand {
  sessionId: String
  senderParticipantId: String
  body: String
  idempotencyKey: String
}
class MessageQuery {
  sessionId: String
  requesterParticipantId: String
  pageSize: Integer
  cursor: String
}
class MessagePage {
  items: Sequence(ChatMessage)
  nextCursor: String
}
class CollaborationService {
  sendMessage(command: ChatCommand, session: Session): ChatMessage
  listMessages(query: MessageQuery, session: Session): MessagePage
}
note right of RequestContext
Request-local trusted adapter data; not a process-global singleton.
Principal and session are decoded from the authenticated session access token.
participantId resolves the principal's membership.
end note
@enduml
~~~
