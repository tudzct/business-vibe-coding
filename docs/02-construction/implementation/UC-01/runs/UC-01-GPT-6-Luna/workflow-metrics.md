## Observed workflow metrics

Status: finalized

| Scope | Input | Cached input | Output | Reasoning output | Total | Duration seconds | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 874863 | 789504 | 8933 | 3788 | 883796 | 146.913 | 188.093 | 1 | 13 |
| source_generation | 2835083 | 2803328 | 26938 | 9166 | 2862021 | 287.308 | 520.517 | 1 | 17 |
| sub_prompt_generation | 2312559 | 2107904 | 7325 | 4535 | 2319884 | 102.934 | 150.213 | 1 | 10 |
| repair | 18851421 | 18542208 | 63107 | 45767 | 18914528 | 1279.943 | 1500.459 | 2 | 164 |
| workflow | 26009569 | 25346304 | 111162 | 66986 | 26120731 | 1817.098 | 2460.005 | 6 | 212 |

Cached input is included in input; reasoning output is included in output.
Duration seconds sum captured work intervals. Wall-clock seconds sum rollout durations of the same turns as tokens. Waiting between turns and measurement/report/export turns are excluded; Allow/Deny waits within selected turns are included.
Model call count: unavailable (token usage updates are not model call evidence).

Tokens and turn/tool counts cover each whole turn by semantic phase label. Wall-clock seconds use that same label; duration seconds cover captured intervals under timing_phase.

### Token attribution by label

| Label | Input | Cached input | Output | Reasoning output | Total | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| configuration_and_approval | 1135643 | 1103360 | 4859 | 3730 | 1140502 | 100.723 | 1 | 8 |
| prompt_generation | 874863 | 789504 | 8933 | 3788 | 883796 | 188.093 | 1 | 13 |
| repair | 18851421 | 18542208 | 63107 | 45767 | 18914528 | 1500.459 | 2 | 164 |
| source_generation | 2835083 | 2803328 | 26938 | 9166 | 2862021 | 520.517 | 1 | 17 |
| sub_prompt_generation | 2312559 | 2107904 | 7325 | 4535 | 2319884 | 150.213 | 1 | 10 |

| Turn | Token label | Timing bucket | Duration seconds | Wall-clock seconds | Reason |
|---|---|---|---:|---:|---|
| 01a254b8-d457-7160-8fac-fd58655b1d11 | prompt_generation | prompt_generation | 146.913 | 188.093 | Generated and validated the UC-01 coding prompt Draft |
| 01a254c3-e630-7822-b5b1-b7f989f18ce7 | configuration_and_approval | configuration_and_approval | 0 | 100.723 | Validated source readiness but paused before source mutation for the missing menu specification; no source-generation interval was captured |
| 01a254c7-d133-74f3-8a2c-9fca3cf64b6e | source_generation | source_generation | 287.308 | 520.517 | Implemented the UC-01 local preview, media permissions, recovery dialog and name readiness from the approved prompt |
| 01a25504-31b3-7670-97ed-938da06670ee | sub_prompt_generation | sub_prompt_generation | 102.934 | 150.213 | Generated and validated the complete repair prompt set for the one defect in the UC-01 handoff |
| 01a25509-82e2-7ea1-8276-e80c73747121 | repair | repair | 737.277 | 905.835 | Started the authorized source correction and paused after the browser blocked microphone permission; captured the first Repair segment |
| 01a25532-f232-7dc0-82b7-d519cb8f38a1 | repair | repair | 542.666 | 594.624 | Resumed source correction after microphone permission was allowed, completed verification and persisted final Repair evidence |

Timing protocol: `generation_execution_with_separate_sub_prompt_and_repair_v3`.

Sub-prompt Generation seconds cover the complete fixed prompt set. Repair seconds cover source correction, integrated BR/flow/runtime verification and final evidence persistence. A turn with core execution must retain that core token label.

Workflow duration seconds = Prompt execution + first-pass Source execution + Sub-prompt Generation + Repair. Configuration, approvals, dataset resolution, separate audit/runtime and reporting are excluded from duration seconds. Eligible auxiliary turns contribute tokens and wall-clock time to workflow. Pending/missing duration seconds are N/A, not zero. Workflow wall-clock covers selected completed turns to date; it is final only when workflow status is finalized.
