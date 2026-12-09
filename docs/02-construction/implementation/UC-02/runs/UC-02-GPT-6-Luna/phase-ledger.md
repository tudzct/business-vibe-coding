# UC phase ledger

UC: `UC-02`; run: `UC-02-GPT-6-Luna`

Machine authority: phase-ledger.json. Each turn belongs to one phase.

| Phase | Status | First turn | Measurement boundary (excluded) |
|---|---|---|---|
| prompt_generation | closed | 01a2561b-98dc-7681-965e-ece212c50748 | 01a2562b-5b00-7401-8dde-43387f5912d8 |
| source_generation | closed | 01a25630-3c92-7ca3-bf92-71198384e9c7 | 01a25641-ede8-7a50-8129-90f7eedc5448 |
| sub_prompt_generation | closed | 01a258aa-2cd1-7012-b3bf-a9b86a0be32d | 01a258af-50dc-7873-9a82-3fbcb03cab7b |
| repair | closed | 01a258b0-d123-7790-95f6-4a2935287c6e | 01a258fe-db9e-7581-b40c-c805e0e4bf56 |

Workflow: finalized

## Measurements

All measurement turns are excluded from phase and workflow metrics.

- `01a2562b-5b00-7401-8dde-43387f5912d8`: close-phase:prompt_generation; last selected turn `01a2561b-98dc-7681-965e-ece212c50748`; evidence `sha256:26e5fc56f993cee16d1a79763b39ee7e478088f701255c83c99dd858b0187e24`
- `01a25641-ede8-7a50-8129-90f7eedc5448`: close-phase:source_generation; last selected turn `01a25630-3c92-7ca3-bf92-71198384e9c7`; evidence `sha256:998672dc41fff9f59f43d8bf7d1eff3e64c2db5790f46897ef4f9bc7d2504e11`
- `01a258af-50dc-7873-9a82-3fbcb03cab7b`: close-phase:sub_prompt_generation; last selected turn `01a258aa-2cd1-7012-b3bf-a9b86a0be32d`; evidence `sha256:6655077c2accea442e517bf5d78741869a1a2b4e0176642099f4943dd9ec31ee`
- `01a258fe-db9e-7581-b40c-c805e0e4bf56`: finalize-workflow; last selected turn `01a258c1-b4df-7323-b2c0-cc63c6ddebda`; evidence `sha256:61925bb5f84336f5c4d713a5ef8acf98ec2a4469c25d72c63eff92887c02be4d`
