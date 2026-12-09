# UC phase ledger

UC: `UC-01`; run: `UC-01-GPT-5.6-TERRA`

Machine authority: phase-ledger.json. Each turn belongs to one phase.

| Phase | Status | First turn | Measurement boundary (excluded) |
|---|---|---|---|
| prompt_generation | closed | 01a25a30-57f8-77c2-ba92-a02cefebf78d | 01a25a35-3c5e-7ae2-9960-360ab78cbbd8 |
| source_generation | closed | 01a25a37-8cb8-7f91-88d8-0ce901a76d21 | 01a25a43-bbd7-7212-9845-b274c5f30e28 |
| sub_prompt_generation | closed | 01a25a50-7c23-70e2-ae28-96db815f9ae3 | 01a25a59-8761-7642-8f18-5e441b127539 |
| repair | open | 01a25a5c-adf5-7680-9502-9f1a043c47d6 |  |

Workflow: open

## Measurements

All measurement turns are excluded from phase and workflow metrics.

- `01a25a35-3c5e-7ae2-9960-360ab78cbbd8`: close-phase:prompt_generation; last selected turn `01a25a30-57f8-77c2-ba92-a02cefebf78d`; evidence `sha256:706ee1e6be5799bf73496317065c2933a6928ac330477a830753b6d63c5837db`
- `01a25a43-bbd7-7212-9845-b274c5f30e28`: close-phase:source_generation; last selected turn `01a25a37-8cb8-7f91-88d8-0ce901a76d21`; evidence `sha256:6131b950ed6feafe17f3e2970351017b32db1b57aebfd45662bcd6238e2a3b30`
- `01a25a59-8761-7642-8f18-5e441b127539`: close-phase:sub_prompt_generation; last selected turn `01a25a56-8507-70e0-addb-916a882cd665`; evidence `sha256:151ab7917f457408b9b114dc15d07f20b9aea7ea500991cb456692517fe0af7a`
