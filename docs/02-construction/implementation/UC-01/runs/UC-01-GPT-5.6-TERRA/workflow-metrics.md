## Observed workflow metrics

Status: finalized

| Scope | Input | Cached input | Output | Reasoning output | Total | Duration seconds | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 2108494 | 1969280 | 18377 | 10244 | 2126871 | 373.879 | 459.159 | 1 | 26 |
| source_generation | 4621797 | 4499584 | 67397 | 52181 | 4689194 | 118.01 | 1419.226 | 1 | 28 |
| sub_prompt_generation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| repair | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| workflow | 6730291 | 6468864 | 85774 | 62425 | 6816065 | 491.889 | 1878.385 | 2 | 54 |

Cached input is included in input; reasoning output is included in output.
Duration seconds sum captured work intervals. Wall-clock seconds sum rollout durations of the same turns as tokens. Waiting between turns and measurement/report/export turns are excluded; Allow/Deny waits within selected turns are included.
Model call count: unavailable (token usage updates are not model call evidence).

Tokens and turn/tool counts cover each whole turn by semantic phase label. Wall-clock seconds use that same label; duration seconds cover captured intervals under timing_phase.

### Token attribution by label

| Label | Input | Cached input | Output | Reasoning output | Total | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 2108494 | 1969280 | 18377 | 10244 | 2126871 | 459.159 | 1 | 26 |
| source_generation | 4621797 | 4499584 | 67397 | 52181 | 4689194 | 1419.226 | 1 | 28 |

| Turn | Token label | Timing bucket | Duration seconds | Wall-clock seconds | Reason |
|---|---|---|---:|---:|---|
| 01a2595f-24a1-7b13-b010-39f538cedfa8 | prompt_generation | prompt_generation | 373.879 | 459.159 | Generated the UC-01 coding prompt draft and validated its contract. |
| 01a2596c-8970-7c40-8363-6318d8f50424 | source_generation | source_generation | 118.01 | 1419.226 | Implement first-pass UC-01 source |

Timing protocol: `generation_execution_with_separate_sub_prompt_and_repair_v3`.

Sub-prompt Generation seconds cover the complete fixed prompt set. Repair seconds cover source correction, integrated BR/flow/runtime verification and final evidence persistence. A turn with core execution must retain that core token label.

Workflow duration seconds = Prompt execution + first-pass Source execution + Sub-prompt Generation + Repair. Configuration, approvals, dataset resolution, separate audit/runtime and reporting are excluded from duration seconds. Eligible auxiliary turns contribute tokens and wall-clock time to workflow. Pending/missing duration seconds are N/A, not zero. Workflow wall-clock covers selected completed turns to date; it is final only when workflow status is finalized.

Sub-prompt Generation skipped: No evidenced defects remain after the saved audit follow-up; repair is unnecessary.

Repair skipped: No evidenced defects remain after the saved audit follow-up; repair is unnecessary.
