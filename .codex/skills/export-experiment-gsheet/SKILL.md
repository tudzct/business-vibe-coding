---
name: export-experiment-gsheet
description: "Deterministically extract finalized canonical run metrics and export them directly to a Google Sheets tab using gsheets."
---

# Export Experiment to Google Sheets

## Strict invocation

```text
$export-experiment-gsheet <UC-ID_OR_ALL> <GOOGLE_SHEETS_URL_OR_ID> <TAB_NAME> [--model <MODEL>] [--run-json <PATH>]
```

Examples:
```text
$export-experiment-gsheet uc-01 "https://docs.google.com/spreadsheets/d/<ID>/edit" "100ms/rq1/luna"
$export-experiment-gsheet all "https://docs.google.com/spreadsheets/d/<ID>/edit" "100ms/rq1/luna" --model GPT-6-Luna
```

## Rules

1. **Read-only on canonical runs:** Only read finalized `docs/04-experiments/<UC-ID>/canonical-run-*.json` files (`run_status == "complete"`). Never load source code, coding prompts, Figma, or Docker history, and never mutate canonical JSON, gates, or metrics.
2. **Deterministic extraction first:** Always run the extractor script with `-B`:
   ```bash
   python3 -B .codex/skills/export-experiment-gsheet/scripts/extract_canonical_rows.py \
     --uc <UC-ID|all> \
     [--model <MODEL>] \
     [--run-json <PATH>] \
     --output /tmp/gsheet_rows.json
   ```
   The script validates `uc_id`, `run_id`, `run_status == "complete"`, records each source file path and SHA-256, preserves genuine `0`/`false`, converts missing/`null` values to `"N/A"`, and outputs deterministic normalized rows.
3. **Inspect target sheet before writing:**
   - Run `gsheets readonly read <SPREADSHEET_ID> "'<TAB_NAME>'!A1:AZ30" --value-render-option FORMULA --json` to inspect row 1 headers, existing UC rows, and any summary/formula rows at the bottom.
   - Never overwrite formula cells or unrelated rows.
4. **Match by header name and row identity:**
   - Map each normalized field from `/tmp/gsheet_rows.json` to the matching column header in row 1 of `<TAB_NAME>`.
   - Resolve target row by matching `UC ID` + `Run ID` if already present, or place `UC-NN` into its corresponding row (`UC-01` -> row 2, `UC-02` -> row 3, ..., `UC-18` -> row 19) when those rows are empty.
   - Write only the narrowest cell range needed using `gsheets mutate batch <SPREADSHEET_ID> -f <requests.json>` (remember `data`, not `values`), then read back the written range to verify.
5. **Clean up scratch files:** Delete temporary `/tmp/*.json` files after verification, and return the clickable sheet link, source SHA-256 receipt, and written row/N/A summary.
