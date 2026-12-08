# UC phase ledger

UC: `UC-01`; run: `UC-01-GPT-6-Luna`

Machine authority: phase-ledger.json. Each turn belongs to one phase.

| Phase | Status | First turn | Measurement boundary (excluded) |
|---|---|---|---|
| prompt_generation | closed | 01a254b8-d457-7160-8fac-fd58655b1d11 | 01a254bd-1520-7273-9eef-d340652e6532 |
| source_generation | closed | 01a254c7-d133-74f3-8a2c-9fca3cf64b6e | 01a254d2-c52e-7c93-8dbf-adc0d3c32f1d |
| sub_prompt_generation | closed | 01a25504-31b3-7670-97ed-938da06670ee | 01a25506-b90a-78a3-b411-9f679e25c829 |
| repair | closed | 01a25509-82e2-7ea1-8276-e80c73747121 | 01a2553d-1e43-77f3-9f26-09988e906c1b |

Workflow: finalized

## Measurements

All measurement turns are excluded from phase and workflow metrics.

- `01a254bd-1520-7273-9eef-d340652e6532`: close-phase:prompt_generation; last selected turn `01a254b8-d457-7160-8fac-fd58655b1d11`; evidence `sha256:7252a7bd618515d04e7de305dde6f202b765ed0910d4ac57b51a067b1109decb`
- `01a254d2-c52e-7c93-8dbf-adc0d3c32f1d`: close-phase:source_generation; last selected turn `01a254c7-d133-74f3-8a2c-9fca3cf64b6e`; evidence `sha256:98fddff9dc9f4b993f2f059f1fde3e522bf293ca05bdcaed540d41de0ee09971`
- `01a25506-b90a-78a3-b411-9f679e25c829`: close-phase:sub_prompt_generation; last selected turn `01a25504-31b3-7670-97ed-938da06670ee`; evidence `sha256:b526f674eafe24a8cd3b269b63aa7de8c999ae4aac3ce4924644f6c3db0da93b`
- `01a2553d-1e43-77f3-9f26-09988e906c1b`: finalize-workflow; last selected turn `01a25532-f232-7dc0-82b7-d519cb8f38a1`; evidence `sha256:e8d91ff5e101896c703504f19308c40d41fb457be158901448dccf975c3c053a`
