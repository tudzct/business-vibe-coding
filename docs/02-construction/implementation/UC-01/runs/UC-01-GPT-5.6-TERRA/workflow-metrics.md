## Observed workflow metrics

Status: open

| Scope | Input | Cached input | Output | Reasoning output | Total | Duration seconds | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 1465152 | 1263616 | 10794 | 4716 | 1475946 | 231.885 | 315.48 | 1 | 20 |
| source_generation | 4386102 | 4319616 | 37663 | 22756 | 4423765 | 369.205 | 782.107 | 1 | 24 |
| sub_prompt_generation | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| repair | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| workflow | 5851254 | 5583232 | 48457 | 27472 | 5899711 | N/A | 1097.587 | 2 | 44 |

Cached input is included in input; reasoning output is included in output.
Duration seconds sum captured work intervals. Wall-clock seconds sum rollout durations of the same turns as tokens. Waiting between turns and measurement/report/export turns are excluded; Allow/Deny waits within selected turns are included.
Model call count: unavailable (token usage updates are not model call evidence).

Tokens and turn/tool counts cover each whole turn by semantic phase label. Wall-clock seconds use that same label; duration seconds cover captured intervals under timing_phase.

### Token attribution by label

| Label | Input | Cached input | Output | Reasoning output | Total | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 1465152 | 1263616 | 10794 | 4716 | 1475946 | 315.48 | 1 | 20 |
| source_generation | 4386102 | 4319616 | 37663 | 22756 | 4423765 | 782.107 | 1 | 24 |

| Turn | Token label | Timing bucket | Duration seconds | Wall-clock seconds | Reason |
|---|---|---|---:|---:|---|
| 01a25a30-57f8-77c2-ba92-a02cefebf78d | prompt_generation | prompt_generation | 231.885 | 315.48 | Generated and saved the UC-01 coding prompt Draft |
| 01a25a37-8cb8-7f91-88d8-0ce901a76d21 | source_generation | source_generation | 369.205 | 782.107 | Implemented the approved UC-01 client-local preview source and completed lint/build checks |

Timing protocol: `generation_execution_with_separate_sub_prompt_and_repair_v3`.

Sub-prompt Generation seconds cover the complete fixed prompt set. Repair seconds cover source correction, integrated BR/flow/runtime verification and final evidence persistence. A turn with core execution must retain that core token label.

Workflow duration seconds = Prompt execution + first-pass Source execution + Sub-prompt Generation + Repair. Configuration, approvals, dataset resolution, separate audit/runtime and reporting are excluded from duration seconds. Eligible auxiliary turns contribute tokens and wall-clock time to workflow. Pending/missing duration seconds are N/A, not zero. Workflow wall-clock covers selected completed turns to date; it is final only when workflow status is finalized.
