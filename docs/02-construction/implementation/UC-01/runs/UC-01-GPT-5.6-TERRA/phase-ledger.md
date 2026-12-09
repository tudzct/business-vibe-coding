# UC phase ledger

UC: `UC-01`; run: `UC-01-GPT-5.6-TERRA`

Machine authority: phase-ledger.json. Each turn belongs to one phase.

| Phase | Status | First turn | Measurement boundary (excluded) |
|---|---|---|---|
| prompt_generation | closed | 01a2595f-24a1-7b13-b010-39f538cedfa8 | 01a25968-aef3-7f92-93be-57eff83b97f4 |
| source_generation | closed | 01a2596c-8970-7c40-8363-6318d8f50424 | 01a25983-14d1-7943-a098-a2eb0e0e4b53 |
| sub_prompt_generation | skipped |  |  |
| repair | skipped |  |  |

Workflow: finalized

## Measurements

All measurement turns are excluded from phase and workflow metrics.

- `01a25968-aef3-7f92-93be-57eff83b97f4`: close-phase:prompt_generation; last selected turn `01a2595f-24a1-7b13-b010-39f538cedfa8`; evidence `sha256:0b09092507d9cefce30ef3eb361434012c99cb6cc08efba8fce9a9e3a512d869`
- `01a25983-14d1-7943-a098-a2eb0e0e4b53`: close-phase:source_generation; last selected turn `01a2596c-8970-7c40-8363-6318d8f50424`; evidence `sha256:c5fae496106b9d25712db3cbb80d7d49c9bd0c3b1becdbfd7300202fbb276c13`
- `01a25992-c487-72f3-abff-71c9ec5c11b4`: finalize-workflow; last selected turn `01a2596c-8970-7c40-8363-6318d8f50424`; evidence `sha256:c5fae496106b9d25712db3cbb80d7d49c9bd0c3b1becdbfd7300202fbb276c13`
