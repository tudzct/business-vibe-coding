---
name: repair-source-code
description: Execute one validated complete bug-fixing prompt set against the active run, processing each fixed defect sequentially with at most ten verified attempts.
---

# Repair Source Code

Apply the [shared operational constitution](../../../AGENTS.md#shared-operational-constitution).

Accept exactly one repairs directory containing the complete validated `repair-<NNN>-<DEFECT-ID>.md` set and read the [repair contract](references/repair-contract.md). Read every completed sub-prompt in full. The completed sub-prompt set and the entire current application source under `finalsource/` are the exclusive implementation inputs for deciding what code to change and how to change it. Inspect any file under `finalsource/` as needed; do not restrict source discovery to named entry points or `affected_files`. The model chooses the concrete repair strategy and may revise it between attempts, but every strategy must remain grounded in the same fixed sub-prompts and current source.

Technical and control-plane material may constrain how Repair is executed but must not add product behavior, defects or correction requirements. Permitted technical material is `AGENTS.md`, the active-run contract, `docs/00-context/engineering/TECHNICAL-STACK-RULES.md`, [database policy](../../../docs/00-context/engineering/DATABASE-SCHEMA.md), this skill and its repair contract, and explicitly invoked build skills with their required technical references. Execute-only helpers and build/runtime/verifier output may validate state, diagnose execution and decide whether to stop or repeat; they are not additional implementation-input sources.

This operation adds the following explicit read prohibitions. Do not open or use these contents to decide a repair:

- any file under `docs/01-inception/`;
- `docs/00-context/FIGMA-LINK-REVIEW.md`, `docs/00-context/engineering/schema.dbml`, or any file under `resource/figma-design-dataset/`;
- any generated Coding Prompt under `docs/02-construction/coding-prompts/` or any `defects-handoff.json`;
- any `source-input.json` or `source-output.json` as an implementation-input source;
- the contents of `docs/04-experiments/configurations/*.json`, `docs/04-experiments/<UC-ID>/canonical-run-*.json`, `docs/02-construction/implementation/<UC-ID>/*-baseline.json`, or `docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/{run-activation,phase-ledger,workflow-metrics}.{json,md}`;
- any file under `docs/03-audit/`, any `flow-accuracy/assessment-*-initial.json`, raw researcher history and Audit evidence that existed before this Repair invocation. Evidence created by this Repair invocation may be used only for current-attempt verification and retry control; and
- direct access to a live database through SQL, ORM, application code or an exploratory database client. Repair may write static database-facing source, but it must not execute that source to read or query the database directly.

Passing already resolved paths to execute-only helpers remains permitted. Helpers may inspect exact configuration, Canonical Run, baseline, evidence and gate state internally without exposing those contents to the AI context. Reading `DATABASE-SCHEMA.md` does not authorize reading `schema.dbml` or querying the live database. Repair may fix entities, queries and services by writing static source compatible with the fixed sub-prompts and current code. Runtime verification may exercise the application and database internally, including ordinary application DML required by the verified behavior, but it may expose only bounded verification results and sanitized diagnostics to the agent; it must not expose database contents or become a new correction source. The agent cannot directly change DBML, database data, schema, indexes, constraints, grants or migrations, reset a volume or enable synchronization.

Before Repair START, run `<python-executable> .codex/scripts/validate_experiment_configuration.py <pinned-configuration.json>` and `<python-executable> .codex/scripts/database_baseline.py --configuration <pinned-configuration.json>` as execute-only checks. If and only if database validation exits with `DOCKER_ACCESS_REQUIRED`, rerun the identical read-only command once with host approval; denied approval or a failed retry blocks, and no other validation error is elevated or retried. Failure blocks correction without replacing inputs. Child verification rechecks the same pins while the Repair timer remains open.

Invoking `$repair-source-code <repair-prompt-directory>` authorizes correction of every immutable defect represented by that directory. Derive the UC/run identity from the validated prompt set, pass the derived Canonical Run path to execute-only helpers, and run `scripts/validate_repair_rounds.py --run-json <canonical.json> --prompt-dir <repair-prompt-directory>` before authorization. Require an exact one-to-one match between the recorded repair prompt set and its fixed defect targets. Run `advance-experiment-gate/scripts/record_command.py --run-json <canonical.json> --action repair --turn-id <actual-id>` (dry-run first), then begin the complete correction loop in this same work turn without another confirmation. Retain an existing recorded authorization if already recorded; never reopen terminal runs.

Saving either researcher or LLM follow-up results alone does not authorize repair. Acknowledge saved results and wait for this subsequent command. Normal `not_evaluable` BRs or flows block new repair authorization. An execution-blocking technical defect permits correction of that evidenced blocker without a researcher verdict; execution blocking remains an operational note rather than a fourth BR/Flow verdict. Accept attributed normal researcher verdicts without fabricating or requiring a second LLM proof. Activation is optional; concrete source/schema/runtime prerequisites remain.

## Autonomous Execution and Self-Correction Directives

To guarantee seamless, fully autonomous execution without human operator interruption:

1. **Autonomous Operation and No Interim Summary**:
   - **Never output any interim text message, progress report, or status update** (such as `"still in progress"`, `"deployment is healthy"`, `"rebuilt successfully"`, or partial status summaries) while `repair_status` is `in_progress` or any `verification-results.json` still contains `null` fields or pending verdicts.
   - **Technical consequence**: In this harness, **every assistant text response sent without a tool call immediately terminates the work turn and ends the session**, leaving `repair_status: in_progress` with an unclosed Repair timer and corrupting the experimental measurement. Every non-terminal step MUST immediately invoke the next tool call with no interim user-facing text.
   - Never halt, pause, stop mid-way, ask questions, or request confirmation from the operator during the repair loop. Process the complete fixed prompt set in one invocation until every fixed defect reaches a terminal state (`completed`, `unresolved`, or truly `blocked`) and Repair `END` is captured. For each defect, run consecutive correction-and-verification attempts until it is resolved or its tenth attempt is completed, then continue to the next defect.
2. **Phase Isolation**: Do NOT use `record_flow_followup.py` during Repair. That tool is exclusively for initial pre-repair challenge audits. During Repair, verification is performed strictly through direct runtime observation and the transactional `run_repair_cycle.py` helper, which assembles and scores the candidate without exposing a partial canonical update. Do NOT request or require `request_turn_id` from the operator.
3. **Runtime Observability**:
   - Choose runtime actions from the current fixed sub-prompt, current application and actual current-attempt runtime state. Do not infer an action, role, route, permission state or expected result from an ID prefix.
   - Before collecting evidence for each attempt, run `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py --run-json <canonical.json> --assessment-id <assessment-id> --defect-id <current-defect-id> --prepare`. The execute-only helper reads sealed control-plane state internally and creates `verification-plan.json` plus a full `verification-results.json` skeleton for the current attempt. These two bounded current-attempt artifacts may be read only to perform verification; they are not implementation requirements and expose no prior verdict or prior runtime evidence.
   - You are explicitly authorized and instructed to **write and run your own runtime audit script(s)** (saved under the active run directory, e.g., `docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/playwright/audit_runtime.cjs`) to interact with the live application (`frontend` UI and `backend` APIs), verify the current defect fix and every Flow and Business Rule in `verification-plan.json`, and save sanitized evidence files under `docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/flow-accuracy/evidence/<assessment-id>/<observation-id>/`.
   - **Pre-build audit script preparation**: Write or update your Playwright audit script **before or alongside your source edits in `finalsource/`** (before running `docker compose up -d --build --no-deps backend frontend`), using the Windows-safe template below so you do not have to search for `NODE_PATH` or scaffold Playwright boilerplate after `--capture-deployment`. Immediately after `--capture-deployment` succeeds, execute the already-prepared audit script in the next tool call. If any flow or business rule check fails or reports `false`, inspect the trace output immediately, fix the bug/regression in `finalsource/` (or update your audit script if an assertion was inaccurate), rebuild containers, and re-run—or record `unresolved` in `verification-results.json`, commit via `run_repair_cycle.py`, and immediately start the next attempt in the same turn.
   - Complete the prepared `verification-results.json` with the actual flow and BR snapshot plus the current immutable-defect verdict. To avoid manual JSON assembly errors, have `audit_runtime.cjs` emit `<assessment-evidence-dir>/_runtime/audit-summary.json` directly from `verification-plan.json` and run `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py --run-json <canonical.json> --assessment-id <assessment-id> --defect-id <current-defect-id> --populate` (which merges observed entries into `verification-results.json` preserving frozen inventory order and validates immediately without inventing passing verdicts). Preserve every prepared Flow and BR entry in its exact order even when the current defect concerns only one BR or one Flow. Use a unique observation ID for each Flow. A UI entry requires actual UI evidence on its first action; every Alternative or Exception Flow requires an observed branch action. Every verdict must carry its actual evidence path. Missing evidence remains unresolved or not evaluable and must never be synthesized as successful. Audit ALL Flows and Business Rules in `verification-plan.json` via your runtime script so `limitations` can remain `[]`; if any entry in `limitations` is genuinely required, every item MUST be an object with `category` (`application` | `environment` | `missing_evidence` | `ambiguous_cause`), `affected_targets`, `reason`, and `impact` (never a string or partial object).
4. **Automated Schema v2 Assembly**:
   - Do NOT hand-edit Schema v2 JSON files or invoke `assemble_repair_assessment.py --update-repairs` directly. Execute the transactional verification helper:
     `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py --run-json <canonical.json> --assessment-id <assessment-id> --verification-results <verification-results.json> --defect-id <current-defect-id>`
     This helper validates already-captured runtime evidence, assembles and scores the complete candidate, validates the Repair sequence, then commits the assessment, Repair/BR results and terminal status together. A validation failure leaves the Canonical Run unchanged so the same attempt package can be corrected and retried. It never invents runtime observations or verdicts.
5. **Self-Correction Retry Directive**:
   - If any command, build, self-written audit script, or verification script exits with an error, timeout, or validation failure—or reports any failing flow/check—do **NOT** stop mid-way or report to the operator while `repair_status` is `in_progress` or `verification-results.json` still has `null` statuses.
   - Read the traceback/error and trace output directly: update your audit script if needed, or correct the offending source code in `finalsource/` / recapture invalid evidence, rebuild, and retry up to 3 times within the current defect attempt (or commit the attempt as `unresolved` via `run_repair_cycle.py` and immediately advance to attempt `N+1` in the same turn). An inventory, identity, structure or evidence-package validation error is recoverable: restore the exact prepared structure from `verification-plan.json`, correct the package and retry. Never edit evidence to manufacture a passing result.
   - A recoverable validation failure or audit script adjustment must not close the Repair timing interval, leave Repair `in_progress`, set a premature terminal Repair status or return mid-way to the operator. Close timing only after every fixed defect is processed and Repair is `completed`, `unresolved`, or truly `blocked` by an external authority/input condition.
   - If the current defect remains unresolved after attempt N, use the verifier result only to decide that the same fixed target requires another attempt. Technical diagnostics may explain why the current implementation failed, but they must not add or rewrite requirements. Derive attempt N+1's strategy from the same fixed sub-prompt and then-current source and proceed without pausing.
6. **Hard Turn-Exit Gate & Pre-END Guard**:
   - **Pre-END Guard**: Never run `capture_timestamp.py --phase repair --event end` while `repair_status` is `in_progress`, while any defect in `repairs/` remains uncommitted, or before `validate_repair_rounds.py --final` exits `0` (`capture_timestamp.py` enforces final Repair validation before recording END). Any missing flow/step/BR/evidence reported by `--populate`, `--validate-only`, `run_repair_cycle.py`, or `validate_repair_rounds.py --final` is recoverable in this turn: expand `audit_runtime.cjs`, re-run it, re-populate, and continue processing all remaining defects sequentially with zero interim text. Committed `evidence/<assessment-id>/` directories are sealed read-only upon commit and `--populate` rejects committed `assessment_id`s—never re-run `audit_runtime.cjs` or `--populate` against an already-committed attempt.
   - You are **ONLY** permitted to output a final response to the operator after ALL four of the following terminal steps have been executed sequentially and verified passing in this turn:
     1. `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py` has committed terminal results (`completed`, `unresolved`, or `blocked`) for all defects in `repairs/`;
     2. `python -B .codex/skills/repair-source-code/scripts/validate_repair_rounds.py --run-json <canonical.json> --prompt-dir <repair-prompt-directory> --final` exits `0` (PASS);
     3. `python -B .codex/scripts/capture_timestamp.py --run-json <canonical.json> --phase repair --event end --segment-id <same-segment-id> --source-revision auto` has closed the Repair phase timer;
     4. `python -B .codex/skills/audit-generation-metrics/scripts/calculate_metrics.py <canonical.json>` has printed the final summary.
   - If any of these four conditions is not yet satisfied, **do not emit a final reply**—continue executing tool calls.

### Playwright Audit Script Template (Windows-Safe, Plan-Driven)

Create or update `docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/playwright/audit_runtime.cjs` **before** rebuilding Docker so you can run `node <path>/audit_runtime.cjs <assessment-evidence-dir>` immediately after `--capture-deployment` and feed `run_repair_cycle.py --populate` without manual JSON assembly:

```js
const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

function loadPlaywright() {
  try {
    return require("playwright");
  } catch {
    const npxBase = path.join(process.env.LOCALAPPDATA || "", "npm-cache", "_npx");
    if (fs.existsSync(npxBase)) {
      for (const dir of fs.readdirSync(npxBase)) {
        const candidate = path.join(npxBase, dir, "node_modules", "playwright");
        if (fs.existsSync(candidate)) return require(candidate);
      }
    }
    throw new Error("Playwright package not found in node_modules or %LOCALAPPDATA%/npm-cache/_npx");
  }
}

function resolveServiceUrl(service, containerPort) {
  const mapped = execSync(`docker compose -f finalsource/compose.yaml port ${service} ${containerPort}`, {
    encoding: "utf8",
  }).trim().split(/\r?\n/)[0];
  const hostPort = mapped.split(":").pop();
  return `http://127.0.0.1:${hostPort}`;
}

function toRepoRel(absPath) {
  return path.relative(process.cwd(), absPath).replace(/\\/g, "/");
}

async function main() {
  const { chromium } = loadPlaywright();
  const baseUrl = process.env.APP_URL || resolveServiceUrl("frontend", 8080);
  const evidenceRoot = process.argv[2]; // docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/flow-accuracy/evidence/<assessment-id>
  if (!evidenceRoot) throw new Error("Usage: node audit_runtime.cjs <assessment-evidence-dir>");
  for (const sealedFile of [path.join(evidenceRoot, "_runtime", "audit-summary.json"), path.join(evidenceRoot, "verification-results.json")]) {
    if (fs.existsSync(sealedFile)) {
      try { fs.accessSync(sealedFile, fs.constants.W_OK); }
      catch { throw new Error(`Refusing to overwrite sealed/committed evidence: ${sealedFile}`); }
    }
  }

  const plan = JSON.parse(fs.readFileSync(path.join(evidenceRoot, "verification-plan.json"), "utf8"));
  const summary = {
    captured_at: new Date().toISOString(),
    limitations: [],
    execution_blocker_defect_ids: [],
    flows: {},       // Key by flow_id: { observation_id, entry_point, entry_kind, actual_preconditions, end_state, state, actions, steps: { [step_id]: { status, rationale, evidence } }, terminal_outcome: { status, rationale, evidence } }
    business_rules: {}, // Key by br_id from plan.ordered_br_ids: { status, rationale, evidence, runtime_observation_ids }
    defect: { status: "unresolved", evidence: [] }, // Set status & evidence for plan.defect_id from actual checks
  };

  const browser = await chromium.launch({ headless: true });
  try {
    for (const flow of plan.flows) {
      const obsId = `obs-${flow.flow_id.toLowerCase()}`;
      const obsDir = path.join(evidenceRoot, obsId);
      fs.mkdirSync(obsDir, { recursive: true });
      // 1. Run live UI/API steps for flow.flow_id, capture screenshots (*.png) & trace JSON inside obsDir.
      // 2. Populate summary.flows[flow.flow_id] using toRepoRel(...) for every screenshot/trace path,
      //    covering "entry" on actions[0] (kind: "ui"), "branch" for AF/EF flows, and "terminal_outcome",
      //    plus every step in flow.steps and terminal_outcome.
    }
    // 3. Populate summary.business_rules[brId] for every brId in plan.ordered_br_ids,
    //    and set summary.defect = { status: "resolved" | "unresolved", evidence: [...] } for plan.defect_id.
  } finally {
    await browser.close();
  }

  const runtimeDir = path.join(evidenceRoot, "_runtime");
  fs.mkdirSync(runtimeDir, { recursive: true });
  const summaryPath = path.join(runtimeDir, "audit-summary.json");
  fs.writeFileSync(summaryPath, JSON.stringify(summary, null, 2) + "\n", "utf8");
  console.log(JSON.stringify({ baseUrl, audit_summary: toRepoRel(summaryPath), defect_id: plan.defect_id }, null, 2));
}

main().catch((err) => { console.error(err); process.exit(1); });
```

## Standard Execution Sequence

1. Freeze the initial inventory byte-for-byte. Across all attempts never add, remove, merge, split, recategorize or rewrite an initial defect, fingerprint, affected-ID set or prompt. `blocks_execution: true` is only a priority flag on one of the four canonical categories: `technical`, `business_rule`, `flow` or `ui`; it is not a separate category. Do not generate supplemental prompts or expand the inventory during Repair. A newly observed issue outside the fixed inventory may be reported at the end, but it must not be repaired, added to the loop or used to generate another prompt.
2. Process defects one at a time in fixed prompt order, executing **one single attempt at a time**. Never batch multiple `assessment_id`s or attempts in a shell loop (`for`/`foreach`) in one command, and never re-run or overwrite an already-committed `assessment_id`. At the start of every attempt, reopen and read the current defect's completed sub-prompt in full to clearly re-establish the defect, its required correction and its permitted scope before making further source changes. Then apply that same fixed sub-prompt to the current accumulated source. This does not require repeating the previous attempt's implementation. If verified `resolved`, move to the next defect. If `unresolved`, revise your fix strategy and retry the same defect one attempt at a time. After its tenth unresolved attempt, preserve that defect as terminally unresolved and continue to the next defect. Never reset the complete source between attempts, place several defects in one attempt, revisit a resolved defect or begin the next defect before the current one is resolved or has exhausted ten attempts. A prior correction may indirectly resolve a later fixed defect; when that defect becomes current, verify it and record it resolved without making a speculative change.
3. Require the independent `sub_prompt_generation` phase to be measured and closed before Repair authorization. Before the first source mutation of the first attempt, prepare that attempt's verification artifacts with `run_repair_cycle.py --prepare`; this atomically sets `repair_status: in_progress`. Then capture Repair START with `python -B .codex/scripts/capture_timestamp.py --run-json <canonical.json> --phase repair --event start --segment-id <unique-segment-id> --source-revision auto` (or pass the explicit `sha256:...` revision; omitting `--source-revision` or passing `auto` computes the current `finalsource/` SHA-256 deterministically). The helper resolves the active rollout and turn internally; never supply or guess either path or ID. Keep the segment open across attempts within the same turn; if an external permission/input interruption requires pausing for the researcher, close the current turn's segment with `--event end --pause --reason <reason>` before responding, and open a new `--segment-id` when resuming in the next turn (or across a new session/day) — all Repair segments and turns sum automatically while excluding inter-turn waiting time. Before each later attempt, run `--prepare` with its new assessment ID while Repair remains open. Append one canonical record per completed defect attempt, without opening per-defect or per-attempt timers. Increment `repair_rounds_completed` only after each attempt record is complete. Capture the final Repair END with the same helper only after terminal Repair state is persisted and `validate_repair_rounds.py --final` passes. Never finalize tokens in this turn.
4. Prepare or update the Playwright runtime audit script (`docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/playwright/audit_runtime.cjs`, using the Windows-safe plan-driven template above) **before or alongside your `finalsource/` edits** for each attempt. After applying the fix, rebuild and restart containers with `docker compose up -d --build --no-deps backend frontend` and capture deployment state with `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py --run-json <canonical.json> --assessment-id <assessment-id> --defect-id <current-defect-id> --capture-deployment`. **Multi-defect fast path:** if an earlier defect's fix in `finalsource/` already resolved the current defect and you made no new source edits in `finalsource/`, skip rebuilding Docker containers and proceed directly with `--prepare`, `--capture-deployment`, re-running `audit_runtime.cjs` against the new `<assessment-evidence-dir>`, `--populate`, and commit. Immediately in the next tool call—without emitting any interim status message—run your already-prepared audit script (`node docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/playwright/audit_runtime.cjs <assessment-evidence-dir>`) to test the live UI/API and save sanitized runtime evidence plus `_runtime/audit-summary.json` under `docs/02-construction/implementation/<UC-ID>/runs/<RUN-ID>/flow-accuracy/evidence/<assessment-id>/`; populate and pre-validate `verification-results.json` with `python -B .codex/skills/repair-source-code/scripts/run_repair_cycle.py --run-json <canonical.json> --assessment-id <assessment-id> --defect-id <current-defect-id> --populate`; then execute the transactional `run_repair_cycle.py` commit command above. The execute-only helper validates frozen inventories internally and records nothing unless the complete assessment and Repair candidate pass. Preserve all initial evidence without opening it. Verification must not append a defect, create a new repair target, change the fixed inventory or generate another prompt file. Complete verification before counting the attempt or deciding whether to retry the same defect or advance to the next one; never open a separate Audit timer or count it twice. Never abort, emit an interim summary, or stop mid-way while Repair is still `in_progress` or `verification-results.json` has `null` entries, and never invoke `capture_timestamp.py --event end` before `validate_repair_rounds.py --final` exits `0`.
5. After every fixed defect has reached a terminal result, preserve the latest evidence-backed BR/Flow snapshot as the post-Repair result. Finish successfully only when every fixed defect is resolved, every BR is `correct`, every Flow is `correct`, Flow Accuracy is `100%`, and no technical or execution-blocking failure remains. Persist `repair_status: completed`, the final source revision/evidence and terminal `run_status: complete`.
6. If one defect remains unresolved after attempt 10, do not run attempt 11 and do not stop the complete invocation early. Mark only that defect terminally unresolved and continue through all remaining prompts. After every fixed defect has been processed, if any defect is unresolved or the final BR/Flow snapshot is not fully passing, persist `repair_status: unresolved` and terminal `run_status: stopped`. Do not fabricate `correct` results or resolution.
7. Stop earlier with `repair_status: blocked` and terminal `run_status: blocked` only when correction requires a requirement/API/ownership/destructive-data decision, a frozen-input or schema change, or another action outside Repair authority. A schema blocker never authorizes an in-run DBML/schema/index/constraint/grant/migration change. Capture the actual END, preserve partial evidence and report the exact blocker. For Docker rebuilds use `--no-deps backend frontend` so the setup migration service cannot run.
8. **Hard Turn-Exit Sequence**: Only after `run_repair_cycle.py` has recorded terminal results for every fixed defect in `repairs/`, execute the remaining three exit steps sequentially before returning any final response:
   1. Run `python -B .codex/skills/repair-source-code/scripts/validate_repair_rounds.py --run-json <canonical.json> --prompt-dir <repair-prompt-directory> --final` and verify it passes (`exit 0`).
   2. Run `python -B .codex/scripts/capture_timestamp.py --run-json <canonical.json> --phase repair --event end --segment-id <same-segment-id> --source-revision auto` to close the Repair phase timer.
   3. Execute `python -B .codex/skills/audit-generation-metrics/scripts/calculate_metrics.py <canonical.json>` as an execute-only final summarizer.
   Only after all four steps succeed may you output the final response printing its pre/post-Repair summary (total attempts, attempts and terminal status for every fixed defect, Repair status, BR counts, Flow counts/accuracy, resolved/unresolved technical-defect counts and the execution-blocked note). Preserve the initial Audit snapshot unchanged. Do not print an `Open defects` field or invoke another top-level operation.

Do not create unit or integration test suites inside `finalsource/`; writing and running your own runtime audit scripts (such as Playwright/Node/Python verification scripts stored under the active run directory) to audit the live application and capture verification evidence during Repair is explicitly authorized.
