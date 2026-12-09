## Observed workflow metrics

Status: finalized

| Scope | Input | Cached input | Output | Reasoning output | Total | Duration seconds | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 2428661 | 2297984 | 28954 | 6325 | 2457615 | 521.79 | 566.326 | 1 | 26 |
| source_generation | 5700478 | 5554304 | 51499 | 18525 | 5751977 | 530.568 | 1122.788 | 1 | 41 |
| sub_prompt_generation | 1015264 | 923776 | 4557 | 1824 | 1019821 | 46.808 | 135.237 | 1 | 11 |
| repair | 9485984 | 9232768 | 48132 | 19799 | 9534116 | 821.807 | 1054.407 | 2 | 55 |
| workflow | 18630387 | 18008832 | 133142 | 46473 | 18763529 | 1920.973 | 2878.758 | 5 | 133 |

Cached input is included in input; reasoning output is included in output.
Duration seconds sum captured work intervals. Wall-clock seconds sum rollout durations of the same turns as tokens. Waiting between turns and measurement/report/export turns are excluded; Allow/Deny waits within selected turns are included.
Model call count: unavailable (token usage updates are not model call evidence).

Tokens and turn/tool counts cover each whole turn by semantic phase label. Wall-clock seconds use that same label; duration seconds cover captured intervals under timing_phase.

### Token attribution by label

| Label | Input | Cached input | Output | Reasoning output | Total | Wall-clock seconds | Turns | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| prompt_generation | 2428661 | 2297984 | 28954 | 6325 | 2457615 | 566.326 | 1 | 26 |
| repair | 9485984 | 9232768 | 48132 | 19799 | 9534116 | 1054.407 | 2 | 55 |
| source_generation | 5700478 | 5554304 | 51499 | 18525 | 5751977 | 1122.788 | 1 | 41 |
| sub_prompt_generation | 1015264 | 923776 | 4557 | 1824 | 1019821 | 135.237 | 1 | 11 |

| Turn | Token label | Timing bucket | Duration seconds | Wall-clock seconds | Reason |
|---|---|---|---:|---:|---|
| 01a2561b-98dc-7681-965e-ece212c50748 | prompt_generation | prompt_generation | 521.79 | 566.326 | Generate and persist the UC-02 coding prompt Draft |
| 01a25630-3c92-7ca3-bf92-71198384e9c7 | source_generation | source_generation | 530.568 | 1122.788 | Implemented the approved UC-02 source prompt and preserved source evidence |
| 01a258aa-2cd1-7012-b3bf-a9b86a0be32d | sub_prompt_generation | sub_prompt_generation | 46.808 | 135.237 | Generated and validated the complete UC-02 bug-fixing sub-prompt set |
| 01a258b0-d123-7790-95f6-4a2935287c6e | repair | repair | 698.423 | 775.556 | Execute the first UC-02 source-correction invocation, including its integrated verification and resumable repair evidence |
| 01a258c1-b4df-7323-b2c0-cc63c6ddebda | repair | repair | 123.384 | 278.851 | Resume the UC-02 source correction with operator-supplied audit follow-up, complete verification, and persist final repair evidence |

Timing protocol: `generation_execution_with_separate_sub_prompt_and_repair_v3`.

Sub-prompt Generation seconds cover the complete fixed prompt set. Repair seconds cover source correction, integrated BR/flow/runtime verification and final evidence persistence. A turn with core execution must retain that core token label.

Workflow duration seconds = Prompt execution + first-pass Source execution + Sub-prompt Generation + Repair. Configuration, approvals, dataset resolution, separate audit/runtime and reporting are excluded from duration seconds. Eligible auxiliary turns contribute tokens and wall-clock time to workflow. Pending/missing duration seconds are N/A, not zero. Workflow wall-clock covers selected completed turns to date; it is final only when workflow status is finalized.
