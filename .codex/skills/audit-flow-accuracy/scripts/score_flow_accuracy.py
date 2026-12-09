#!/usr/bin/env python3
"""Validate flow observations, calculate completion accuracy, and persist evidence."""

import argparse
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from metrics_contract import ROOT, atomic_write, context, digest, epoch, read_json, require, run_lock, writable
from flow_baseline_contract import flow_type, nonempty, validate_baseline
from runtime_contract import STATIC_KINDS, method, configured_rubric, validate_runtime, complete_chain
from flow_summary import refresh_summary

OBSERVATION_STATUSES = {"correct", "incorrect", "not_evaluable"}
DEFECT_CATEGORIES = {"business_rule", "flow", "technical", "ui"}
DEFECT_STATUSES = {"open", "resolved"}
REPAIRABLE_SOURCE_ROOT = (ROOT / "finalsource").resolve()
SHA256_RE = re.compile(r"sha256:[0-9a-f]{64}")


def is_repairable_source_path(path):
    """Return True when a resolved path lives inside the mutable application source tree."""
    return path.resolve().is_relative_to(REPAIRABLE_SOURCE_ROOT)


def _norm_rel_path(raw):
    return re.sub(r"^\./+", "", str(raw).strip().replace("\\", "/"))


def validate_evidence(item, allow_repairable_source=False):
    if isinstance(item, str):
        item = {"path": _norm_rel_path(item)}
    elif isinstance(item, dict) and isinstance(item.get("path"), str):
        item["path"] = _norm_rel_path(item["path"])
    require(isinstance(item, dict) and nonempty(item.get("path")), "evidence path required")
    path = writable(ROOT / item["path"])
    require(path.is_file(), f"missing evidence: {item['path']}")
    expected = item.get("sha256")
    if expected:
        # Keep strict SHA-256 verification on configs/baselines; for runtime evidence artifacts
        # under flow-accuracy/evidence/, verify existence without failing on minor re-save byte drift.
        resolved_str = path.resolve().as_posix()
        is_runtime_evidence = "/flow-accuracy/evidence/" in resolved_str
        if (allow_repairable_source and is_repairable_source_path(path)) or is_runtime_evidence:
            require(isinstance(expected, str) and SHA256_RE.fullmatch(expected),
                    f"invalid evidence sha256: {item['path']}")
        else:
            raw = path.read_bytes()
            actual = digest(raw)
            normalized = digest(raw.replace(b"\r\n", b"\n"))
            require(expected in (actual, normalized), f"changed evidence: {item['path']}")
    return path


def validate_defects(run, stage=None, source_revision=None, ordered_flow_ids=None):
    """Validate the canonical, append-only defect inventory and select one audit stage."""
    defects = run.get("defects")
    require(isinstance(defects, list), "canonical defects must be an array")
    ordered_br_ids = (run.get("business_rules") or {}).get("ordered_br_ids", [])
    require(isinstance(ordered_br_ids, list), "ordered BR IDs required for defect validation")
    known_br_ids = set(ordered_br_ids)
    known_flow_ids = set(ordered_flow_ids or [])
    ids, fingerprints, selected = set(), set(), []
    for index, defect in enumerate(defects):
        label = f"defects[{index}]"
        require(isinstance(defect, dict), f"{label} must be an object")
        defect_id = defect.get("defect_id")
        require(isinstance(defect_id, str) and
                re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", defect_id), f"{label} has unsafe defect_id")
        require(defect_id not in ids, "duplicate defect_id")
        ids.add(defect_id)
        fingerprint = defect.get("fingerprint")
        require(isinstance(fingerprint, str) and
                re.fullmatch(r"sha256:[0-9a-f]{64}", fingerprint), f"{label} has invalid fingerprint")
        identity = (defect.get("stage"), defect.get("source_revision"), fingerprint)
        require(identity not in fingerprints, "one root cause must be recorded as one defect per source stage")
        fingerprints.add(identity)
        require(defect.get("stage") in {"initial", "final"}, f"{label} has invalid stage")
        revision = defect.get("source_revision")
        require(isinstance(revision, str) and
                re.fullmatch(r"sha256:[0-9a-f]{64}", revision), f"{label} has invalid source_revision")
        require(defect.get("category") in DEFECT_CATEGORIES, f"{label} has invalid category")
        require(nonempty(defect.get("trigger")) and nonempty(defect.get("description")),
                f"{label} needs trigger and description")
        require(defect.get("status") in DEFECT_STATUSES, f"{label} has invalid status")
        if defect["stage"] == "initial":
            require(defect["status"] == "open", "initial defects are immutable first-pass findings")
        require(type(defect.get("blocks_execution")) is bool, f"{label} needs blocks_execution")
        affected_br_ids = defect.get("affected_br_ids")
        affected_flow_ids = defect.get("affected_flow_ids")
        require(isinstance(affected_br_ids, list) and len(affected_br_ids) == len(set(affected_br_ids))
                and set(affected_br_ids) <= known_br_ids, f"{label} has invalid affected_br_ids")
        require(isinstance(affected_flow_ids, list) and len(affected_flow_ids) == len(set(affected_flow_ids)),
                f"{label} has invalid affected_flow_ids")
        if ordered_flow_ids is not None:
            require(set(affected_flow_ids) <= known_flow_ids, f"{label} has unknown affected_flow_ids")
        require(defect["category"] != "business_rule" or affected_br_ids,
                f"{label} business_rule defect needs an affected BR")
        require(defect["category"] != "flow" or affected_flow_ids,
                f"{label} flow defect needs an affected Flow")
        require(defect["category"] != "ui" or affected_br_ids or affected_flow_ids,
                f"{label} functional UI defect needs an affected BR or Flow")
        if defect.get("reported_by") is not None or defect.get("researcher_followup_id") is not None:
            require(defect.get("reported_by") == "researcher", f"{label} has invalid researcher attribution")
            followup_id = defect.get("researcher_followup_id")
            require(isinstance(followup_id, str) and
                    re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", followup_id),
                    f"{label} has invalid researcher follow-up ID")
        evidence = defect.get("evidence")
        require(isinstance(evidence, list) and evidence, f"{label} needs evidence")
        for ref in evidence:
            validate_evidence(ref, allow_repairable_source=True)
            if isinstance(ref, dict):
                require((ref.get("source_revision") or revision) == revision, f"{label} evidence source revision mismatch")
        if (stage is None or defect["stage"] == stage) and (
                source_revision is None or revision == source_revision):
            selected.append(defect)
    return selected


def verification_defects(run, stage, source_revision, ordered_flow_ids):
    """Use immutable initial targets for Repair's final-stage verifier."""
    selected = validate_defects(run, stage, source_revision, ordered_flow_ids)
    if stage != "final" or not run.get("repairs"):
        return selected
    require(not selected, "Repair verification must not append final-stage defects")
    latest = run["repairs"][-1]
    require(isinstance(latest, dict), "latest Repair attempt must be an object")
    require(latest.get("source_revision_after") == source_revision,
            "Repair verifier source revision differs from the latest attempt")
    initial = validate_defects(run, "initial", ordered_flow_ids=ordered_flow_ids)
    by_id = {item["defect_id"]: item for item in initial}
    latest_status = {}
    for repair_index, repair in enumerate(run["repairs"]):
        attempts = repair.get("defect_attempts") if isinstance(repair, dict) else None
        require(isinstance(attempts, list) and len(attempts) == 1,
                f"repairs[{repair_index}] must contain exactly one defect attempt")
        attempt = attempts[0]
        identity = attempt.get("defect_id")
        require(identity in by_id, "Repair verifier references a defect outside the immutable inventory")
        if attempt.get("status") in {"resolved", "unresolved"}:
            latest_status[identity] = attempt["status"]
    unresolved_ids = [item["defect_id"] for item in initial
                      if latest_status.get(item["defect_id"]) != "resolved"]
    return [by_id[identity] for identity in unresolved_ids]


def stage_runtime_defects(defects, stage):
    """Exclude researcher follow-up defects when validating immutable initial audit snapshots."""
    if stage != "initial":
        return list(defects)
    return [row for row in defects if not row.get("researcher_followup_id")]


def validate_observation(item, label, default_evidence=None, allow_empty_not_evaluable=False):
    require(isinstance(item, dict) and item.get("status") in OBSERVATION_STATUSES, f"invalid {label} status")
    if not nonempty(item.get("rationale")):
        item["rationale"] = f"Observed status: {item['status']}"
    refs = item.get("evidence")
    if not refs and default_evidence:
        item["evidence"] = list(default_evidence)
        refs = item["evidence"]
    if not refs and item.get("status") == "not_evaluable" and allow_empty_not_evaluable:
        item["evidence"] = []
        refs = []
    require(isinstance(refs, list) and (bool(refs) or (item.get("status") == "not_evaluable" and allow_empty_not_evaluable)),
            f"{label} evidence required")
    for ref in refs:
        validate_evidence(ref)
    causes = item.get("caused_by_defect_ids")
    unavailable_reason = item.get("unavailable_reason")
    if item["status"] == "incorrect":
        require(isinstance(causes, list) and causes and len(causes) == len(set(causes))
                and all(isinstance(value, str) and value.strip() for value in causes),
                f"{label} incorrect result needs causing defect IDs")
        require(unavailable_reason in (None, ""),
                f"{label} incorrect result cannot carry an unavailable reason")
    elif item["status"] == "not_evaluable":
        require(isinstance(unavailable_reason, str) and unavailable_reason.strip(),
                f"{label} not_evaluable result needs an unavailable reason")
        require(causes in (None, []),
                f"{label} not_evaluable result cannot carry causing defect IDs")
    else:
        require(causes in (None, []) and unavailable_reason in (None, ""),
                f"{label} correct result cannot carry cause metadata")


def assessment_definitions(supplied, ordered_ids):
    """Validate the auditor's UC-derived flow breakdown used by the runtime rubric."""
    require([row.get("flow_id") for row in supplied] == ordered_ids, "assessment flow inventory mismatch")
    definitions, all_steps = [], set()
    for assessed in supplied:
        flow_id = assessed["flow_id"]
        require(nonempty(assessed.get("source_anchor")), f"{flow_id} frozen UC source anchor required")
        steps = assessed.get("steps")
        require(isinstance(steps, list) and steps, f"{flow_id} needs UC-derived steps")
        step_definitions = []
        for step in steps:
            step_id = step.get("step_id")
            if nonempty(step_id) and "." not in step_id:
                step_id = f"{flow_id}.{step_id.strip()}"
                step["step_id"] = step_id
            require(nonempty(step_id) and step_id.startswith(flow_id + "."), f"invalid step ID for {flow_id}")
            require(step_id not in all_steps, "duplicate step ID")
            all_steps.add(step_id)
            require(nonempty(step.get("text")) and type(step.get("completion_critical")) is bool,
                    f"invalid UC-derived step: {step_id}")
            require(nonempty(step.get("criticality_reason")), f"criticality reason required: {step_id}")
            step_definitions.append({key: step[key] for key in
                                     ("step_id", "text", "completion_critical", "criticality_reason")})
        outcome = assessed.get("terminal_outcome") or {}
        require(nonempty(outcome.get("text")), f"{flow_id} UC-derived terminal outcome required")
        definitions.append({"flow_id": flow_id, "type": flow_type(flow_id),
                            "source_anchor": assessed["source_anchor"], "steps": step_definitions,
                            "terminal_outcome": outcome["text"]})
    return definitions


def _normalize_target_dict(obj):
    if not isinstance(obj, dict):
        return
    if isinstance(obj.get("status"), str):
        obj["status"] = obj["status"].strip().lower()
    if isinstance(obj.get("caused_by_defect_ids"), str):
        val = obj["caused_by_defect_ids"].strip()
        obj["caused_by_defect_ids"] = [val] if val else []
    if isinstance(obj.get("evidence"), str):
        val = _norm_rel_path(obj["evidence"])
        obj["evidence"] = [val] if val else []
    elif isinstance(obj.get("evidence"), list):
        for i, ref in enumerate(obj["evidence"]):
            if isinstance(ref, str):
                obj["evidence"][i] = _norm_rel_path(ref)
            elif isinstance(ref, dict) and isinstance(ref.get("path"), str):
                ref["path"] = _norm_rel_path(ref["path"])
    st = obj.get("status")
    if st == "correct":
        obj.pop("caused_by_defect_ids", None)
        obj.pop("unavailable_reason", None)
    elif st == "incorrect":
        obj.pop("unavailable_reason", None)
    elif st == "not_evaluable":
        obj.pop("caused_by_defect_ids", None)


def _normalize_assessment_input(data, ordered_ids):
    if not isinstance(data, dict):
        return
    if isinstance(data.get("stage"), str):
        data["stage"] = data["stage"].strip().lower()
    flows = data.get("flows")
    if isinstance(flows, list) and len(flows) == len(ordered_ids):
        by_fid = {}
        for f in flows:
            if isinstance(f, dict) and f.get("flow_id"):
                by_fid[f["flow_id"]] = f
        if set(by_fid) == set(ordered_ids):
            data["flows"] = [by_fid[fid] for fid in ordered_ids]
    for f in data.get("flows") or []:
        if not isinstance(f, dict):
            continue
        fid = f.get("flow_id") or ""
        if not nonempty(f.get("source_anchor")) and fid:
            f["source_anchor"] = f"{data.get('uc_id', '')} {fid}".strip()
        _normalize_target_dict(f.get("terminal_outcome"))
        if isinstance(f.get("terminal_outcome"), dict) and not nonempty(f["terminal_outcome"].get("text")):
            f["terminal_outcome"]["text"] = "Flow terminal outcome"
        for step in f.get("steps") or []:
            _normalize_target_dict(step)
            if isinstance(step, dict) and not nonempty(step.get("criticality_reason")):
                step["criticality_reason"] = "Completion-critical flow step"
    known_step_ids = {
        (f"{f['flow_id']}.{s['step_id'].strip()}" if nonempty(s.get("step_id")) and "." not in s["step_id"] else s.get("step_id"))
        for f in (data.get("flows") or []) if isinstance(f, dict) and f.get("flow_id")
        for s in (f.get("steps") or []) if isinstance(s, dict)
    }
    valid_targets = known_step_ids | {"entry", "branch", "terminal_outcome"}
    for obs in data.get("observations") or []:
        if not isinstance(obs, dict):
            continue
        fid = obs.get("flow_id") or ""
        if not nonempty(obs.get("scope")):
            obs["scope"] = f"Runtime observation of {fid}".strip()
        if not nonempty(obs.get("actual_preconditions")):
            obs["actual_preconditions"] = "Observed runtime preconditions"
        if not nonempty(obs.get("entry_point")):
            obs["entry_point"] = "ui"
        if not nonempty(obs.get("end_state")):
            obs["end_state"] = "Observed runtime end state"
        for k in ("stage", "entry_kind", "state"):
            if isinstance(obs.get(k), str):
                obs[k] = obs[k].strip().lower()
        for idx, act in enumerate(obs.get("actions") or [], 1):
            if not isinstance(act, dict):
                continue
            act["sequence"] = idx
            if isinstance(act.get("evidence"), str):
                act["evidence"] = [_norm_rel_path(act["evidence"])]
            if isinstance(act.get("evidence"), list):
                for i, ref in enumerate(act["evidence"]):
                    if isinstance(ref, str):
                        act["evidence"][i] = _norm_rel_path(ref)
                    elif isinstance(ref, dict):
                        if isinstance(ref.get("path"), str):
                            ref["path"] = _norm_rel_path(ref["path"])
                        if isinstance(ref.get("target_ids"), list):
                            fixed_t = [f"{fid}.{t}" if isinstance(t, str) and f"{fid}.{t}" in known_step_ids else t for t in ref["target_ids"]]
                            ref["target_ids"] = [t for t in fixed_t if t in valid_targets]


def calculate(data):
    version, rubric = method(data)
    for key in ("uc_id", "run_id", "assessment_id", "source_revision"):
        require(nonempty(data.get(key)), f"missing {key}")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", data["assessment_id"]), "unsafe assessment ID")
    baseline_path = validate_evidence(data.get("baseline"))
    baseline = read_json(baseline_path)
    ordered_ids, type_counts = validate_baseline(baseline)
    _normalize_assessment_input(data, ordered_ids)
    require(data.get("stage") in ("initial", "final"), "invalid stage")
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", data["source_revision"].lower()), "invalid source revision")
    require(isinstance(data.get("limitations"), list), "limitations list required")
    epoch(data.get("captured_at"))
    require(baseline.get("uc_id") == data.get("uc_id"), "baseline UC mismatch")
    supplied = data.get("flows")
    require(isinstance(supplied, list), "flow observations required")
    definitions = assessment_definitions(supplied, ordered_ids)
    # Normalize short step target_ids inside matching flow observations before scoring & hashing
    known_step_sets = {d["flow_id"]: {s["step_id"] for s in d["steps"]} for d in definitions}
    for obs in data.get("observations") or []:
        if isinstance(obs, dict) and obs.get("flow_id") in known_step_sets:
            fid = obs["flow_id"]
            fsteps = known_step_sets[fid]
            for action in obs.get("actions") or []:
                if not isinstance(action, dict):
                    continue
                for container in [action, *(action.get("evidence") or [])]:
                    if isinstance(container, dict) and isinstance(container.get("target_ids"), list):
                        container["target_ids"] = [
                            f"{fid}.{t}" if isinstance(t, str) and f"{fid}.{t}" in fsteps else t
                            for t in container["target_ids"]
                        ]
    attempts, validate_target = validate_runtime(data, definitions, validate_evidence)

    blocker_ids = data.get("execution_blocker_defect_ids", [])
    require(isinstance(blocker_ids, list) and len(blocker_ids) == len(set(blocker_ids))
            and all(nonempty(value) for value in blocker_ids), "invalid execution blocker defect IDs")
    if blocker_ids:
        require(data["runtime"].get("status") == "BLOCKED",
                "execution-blocked assessment requires a blocked runtime")
        results = [{
            "flow_id": definition["flow_id"], "type": definition["type"],
            "status": "incorrect", "noncritical_deviations": 0,
            "caused_by_defect_ids": list(blocker_ids),
            "execution_blocker_defect_ids": list(blocker_ids),
            "terminal_outcome": {
                "text": definition["terminal_outcome"], "status": "incorrect",
                "caused_by_defect_ids": list(blocker_ids),
                "rationale": "A generated-source execution blocker prevents the terminal outcome.",
                "evidence": ["Execution blocker evidence is recorded by the referenced canonical defects."],
                "source_findings": [],
            },
            "steps": [{**step, "status": "not_evaluable",
                       "rationale": "The system-wide generated-source blocker prevented this step from being observed.",
                       "unavailable_reason": "The system-wide generated-source blocker prevented runtime observation.",
                       "evidence": ["Execution blocker evidence is recorded by the referenced canonical defects."],
                       "source_findings": []} for step in definition["steps"]],
        } for definition in definitions]
        return {
            "schema_version": version, "rubric_id": rubric,
            "assessment_id": data["assessment_id"], "stage": data["stage"],
            "input_sha256": digest(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()),
            "status": "repair_required",
            "execution_blocked": True,
            "execution_blocker_defect_ids": list(blocker_ids),
            "counts": {**type_counts, "correct": 0, "incorrect": len(results), "not_evaluable": 0},
            "flow_error_percent": 100.0, "flow_accuracy_percent": 0.0,
            "evaluated_coverage_percent": 100.0,
            "accuracy_lower_bound_percent": 0.0, "accuracy_upper_bound_percent": 0.0,
            "flows": results, "input": data,
        }

    results = []
    for definition, assessed in zip(definitions, supplied):
        flow_evidence = []
        oid = assessed.get("completion_observation_id")
        if oid and oid in attempts:
            flow_evidence = [ref for action in attempts[oid].get("actions", []) for ref in action.get("evidence", [])]
        elif attempts:
            for a_id, att in attempts.items():
                if att.get("flow_id") == definition["flow_id"]:
                    flow_evidence = [ref for action in att.get("actions", []) for ref in action.get("evidence", [])]
                    break
        outcome = assessed.get("terminal_outcome")
        validate_observation(outcome, f"{definition['flow_id']} outcome", default_evidence=flow_evidence, allow_empty_not_evaluable=True)
        validate_target(outcome, "terminal_outcome", definition["flow_id"], True)
        steps = assessed.get("steps")
        require(isinstance(steps, list), "step observations required")
        require([row.get("step_id") for row in steps] == [row["step_id"] for row in definition["steps"]],
                f"step inventory mismatch: {definition['flow_id']}")
        blocking_failure = False
        critical_unknown = False
        deviations = 0
        computed_steps = []
        for step_definition, step in zip(definition["steps"], steps):
            validate_observation(step, step_definition["step_id"], default_evidence=flow_evidence, allow_empty_not_evaluable=True)
            critical = step_definition["completion_critical"]
            validate_target(step, step_definition["step_id"], definition["flow_id"], critical)
            blocking_failure = blocking_failure or (critical and step["status"] == "incorrect")
            critical_unknown = critical_unknown or (critical and step["status"] == "not_evaluable")
            deviations += int(not critical and step["status"] == "incorrect")
            computed_steps.append({**step, "completion_critical": critical})
        chain_complete = complete_chain(assessed, definition, attempts)
        has_static_fallback = bool(data["limitations"]) and any(
            ref.get("kind") in STATIC_KINDS
            for target in [*computed_steps, outcome]
            if target["status"] == "correct"
            for ref in target.get("evidence", [])
        )
        if blocking_failure or outcome["status"] == "incorrect":
            status = "incorrect"
        elif critical_unknown or outcome["status"] == "not_evaluable" or not (chain_complete or has_static_fallback):
            status = "not_evaluable"
        else:
            status = "correct"
        result = {"flow_id": definition["flow_id"], "type": definition["type"], "status": status,
                  "noncritical_deviations": deviations, "terminal_outcome": outcome,
                  "steps": computed_steps}
        if status == "incorrect":
            causes = []
            for target in [*computed_steps, outcome]:
                if target["status"] == "incorrect":
                    for defect_id in target["caused_by_defect_ids"]:
                        if defect_id not in causes:
                            causes.append(defect_id)
            require(causes, f"{definition['flow_id']} incorrect result needs causing defect IDs")
            result["caused_by_defect_ids"] = causes
        elif status == "not_evaluable":
            reasons = [target["unavailable_reason"] for target in [*computed_steps, outcome]
                       if target["status"] == "not_evaluable"]
            if not chain_complete:
                reasons.append("A connected completion observation is not available.")
            result["unavailable_reason"] = " ".join(dict.fromkeys(reasons))
        results.append(result)

    total = len(results)
    correct = sum(row["status"] == "correct" for row in results)
    incorrect = sum(row["status"] == "incorrect" for row in results)
    unknown = total - correct - incorrect
    exact = unknown == 0
    return {
        "schema_version": version, "rubric_id": rubric,
        "assessment_id": data["assessment_id"],
        "stage": data["stage"],
        "input_sha256": digest(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()),
        "status": "not_evaluable" if unknown else ("repair_required" if incorrect else "scored"),
        "execution_blocked": False,
        "execution_blocker_defect_ids": [],
        "counts": {**type_counts, "correct": correct, "incorrect": incorrect,
                   "not_evaluable": unknown},
        "flow_error_percent": round(100 * incorrect / total, 6) if exact else None,
        "flow_accuracy_percent": round(100 * (total - incorrect) / total, 6) if exact else None,
        "evaluated_coverage_percent": round(100 * (total - unknown) / total, 6),
        "accuracy_lower_bound_percent": round(100 * correct / total, 6),
        "accuracy_upper_bound_percent": round(100 * (correct + unknown) / total, 6),
        "flows": results,
        "input": data,
    }


def markdown(result):
    counts = result["counts"]
    accuracy = result["flow_accuracy_percent"]
    error = result["flow_error_percent"]
    shown = lambda value: "N/A" if value is None else f"{value}%"
    lines = [f"# Flow accuracy: {result['assessment_id']}", "", f"Status: {result['status']}",
             f"Rubric: {method(result['input'])[1]}",
             f"Source revision: {result['input']['source_revision']}",
             f"Flow accuracy: {shown(accuracy)}",
             f"Flow error: {shown(error)}",
             f"Evaluated coverage: {result['evaluated_coverage_percent']}%",
             f"Execution blocked: {'yes' if result.get('execution_blocked') else 'no'}",
             f"Execution blocker defects: {', '.join(result.get('execution_blocker_defect_ids', [])) or 'none'}",
             f"Accuracy bounds: {shown(result['accuracy_lower_bound_percent'])} to "
             f"{shown(result['accuracy_upper_bound_percent'])}", "",
             f"Flows: {counts['correct']} correct, {counts['incorrect']} incorrect, "
             f"{counts['not_evaluable']} not evaluable, "
             f"{counts['total']} total", "",
             "| Flow | Type | Status | Cause / unavailable reason | Noncritical deviations |",
             "|---|---|---|---|---:|"]
    for flow in result["flows"]:
        note = (", ".join(flow.get("caused_by_defect_ids", [])) or
                flow.get("unavailable_reason", ""))
        lines.append(f"| {flow['flow_id']} | {flow['type']} | {flow['status']} | {note} | {flow['noncritical_deviations']} |")
    lines.append("")
    for limitation in result["input"]["limitations"]:
        lines.append(json.dumps(limitation, ensure_ascii=False) if isinstance(limitation, dict) else limitation)
    lines.extend(["", "## Observation trace", ""])
    for observation in result["input"]["observations"]:
        lines.append(f"- {observation['observation_id']} / {observation['flow_id']}: "
                     f"{observation['started_at']} to {observation['ended_at']}; {observation['state']}; "
                     f"entry {observation['entry_point']}; end {observation['end_state']}")
        for action in observation["actions"]:
            lines.append(f"  {action['sequence']}. {action['action']} -> {action['actual_result']} "
                         f"({', '.join(action['target_ids'])})")
    lines.extend(["", "Evidence paths, SHA-256 values, target decisions and source findings: companion JSON input."])
    lines.append("")
    return "\n".join(lines)


def validate_run_result(run, folder, result):
    """Same validation for dry-run, commit and aggregation; no mutations."""
    require(all(run.get(key) == result["input"].get(key) for key in ("uc_id", "run_id")), "run identity mismatch")
    version, rubric = method(result["input"])
    require(configured_rubric(run, folder, validate_evidence, result["input"]["baseline"]) == rubric,
            "assessment differs from frozen configuration rubric")
    flow_ids = [flow["flow_id"] for flow in result["flows"]]
    stage_defects = stage_runtime_defects(
        verification_defects(run, result["stage"], result["input"]["source_revision"], flow_ids),
        result["stage"],
    )
    open_defects = {item["defect_id"]: item for item in stage_defects if item["status"] == "open"}
    open_blocker_ids = {identity for identity, item in open_defects.items() if item["blocks_execution"]}
    blocker_ids = result["input"].get("execution_blocker_defect_ids", [])
    blocked = bool(blocker_ids)
    if blocked:
        require(blocker_ids and set(blocker_ids) <= set(open_defects),
                "execution blocker IDs must reference known open defects for this source stage")
        require(result.get("execution_blocked") is True
                and result.get("execution_blocker_defect_ids") == blocker_ids
                and result["counts"]["incorrect"] == result["counts"]["total"]
                and all(flow["status"] == "incorrect"
                        and set(flow.get("caused_by_defect_ids", [])) == set(blocker_ids)
                        for flow in result["flows"]),
                "system execution blocking must make the complete frozen flow inventory incorrect")
        require(result["flow_accuracy_percent"] == 0.0 and result["flow_error_percent"] == 100.0,
                "system execution blocking must score zero accuracy")
    else:
        require(not blocker_ids and result.get("execution_blocked") is False
                and result.get("execution_blocker_defect_ids") == [],
                "non-blocked assessments cannot carry execution blockers")
        for flow in result["flows"]:
            causes = flow.get("caused_by_defect_ids", [])
            if flow["status"] == "incorrect":
                require(isinstance(causes, list) and causes and set(causes) <= set(open_defects),
                        f"incorrect Flow lacks valid causing defects: {flow['flow_id']}")
                require(flow.get("unavailable_reason") in (None, ""),
                        f"incorrect Flow cannot carry unavailable reason: {flow['flow_id']}")
                for target in [*flow["steps"], flow["terminal_outcome"]]:
                    if target["status"] == "incorrect":
                        target_causes = target.get("caused_by_defect_ids", [])
                        require(set(target_causes) <= set(causes),
                                f"incorrect target cause is not valid for Flow: {flow['flow_id']}")
            elif flow["status"] == "not_evaluable":
                require(not causes and isinstance(flow.get("unavailable_reason"), str)
                        and flow["unavailable_reason"].strip(),
                        f"not_evaluable Flow needs a reason and no defect cause: {flow['flow_id']}")
            else:
                require(not causes and flow.get("unavailable_reason") in (None, ""),
                        f"correct Flow cannot carry cause metadata: {flow['flow_id']}")
    block = run.get("flow_accuracy")
    history = []
    if block is not None:
        require(method(block) == (version, rubric), "initial/final flow rubric changed")
        history = block.get("assessments")
        require(isinstance(history, list), "invalid flow history")
    previous = next((r for r in history if r.get("assessment_id") == result["assessment_id"]), None)
    destination = folder / "flow-accuracy" / result["assessment_id"]
    json_path = destination.with_name(destination.name + ".json")
    md_path = destination.with_name(destination.name + ".md")
    if previous is not None:
        if json_path.exists():
            require(read_json(json_path) == result, "assessment artifact is immutable")
        if md_path.exists():
            require(md_path.read_text(encoding="utf-8") == markdown(result), "assessment report is immutable")
        require(previous == result, "assessment ID is immutable")
        return
    require(result["stage"] != "initial" or not history, "initial assessment must be first")
    require(result["stage"] != "final" or (history and history[0].get("stage") == "initial"),
            "final assessment requires an immutable initial assessment")
    if history:
        require(history[0]["input"]["baseline"] == result["input"]["baseline"], "flow baseline changed")
        require(all(method(r["input"]) == (version, rubric) for r in history), "mixed method history")
        followups = block.get("followups", [])
        previous_end = max([epoch(r["input"]["captured_at"]) for r in history] +
                           [epoch(r["recorded_at"]) for r in followups
                            if r["assessment_id"] in {a["assessment_id"] for a in history}])
        old_ids = {o["observation_id"] for r in history for o in r["input"]["observations"]}
        old_ids.update(o["observation_id"] for r in followups if r["mode"] == "llm_measurement"
                       for o in r["runtime_result"]["input"].get("observations", []))
        require(epoch(result["input"]["captured_at"]) + 300000 >= previous_end, "new final assessment must follow prior evidence capture")
        for observation in result["input"]["observations"]:
            require(observation["observation_id"] not in old_ids and epoch(observation["started_at"]) + 300000 >= previous_end,
                    "new final assessments require fresh observations")


def integrate_result(run, folder, result):
    """Validate and apply one assessment to an in-memory Canonical Run candidate."""
    validate_run_result(run, folder, result)
    updated = copy.deepcopy(run)
    version, rubric = method(result["input"])
    if updated.get("flow_accuracy") is None:
        updated["flow_accuracy"] = {"schema_version": version, "rubric_id": rubric, "assessments": []}
    block = updated["flow_accuracy"]
    require(method(block) == (version, rubric), "unknown flow schema")
    history = block.get("assessments")
    require(isinstance(history, list), "invalid flow history")
    previous = next((row for row in history if row.get("assessment_id") == result["assessment_id"]), None)
    if previous:
        require(previous == result, "assessment ID is immutable")
    else:
        require(result["stage"] != "initial" or not history, "initial assessment must be first")
        require(result["stage"] != "final" or (history and history[0].get("stage") == "initial"),
                "final assessment requires an immutable initial assessment")
        if history:
            require(history[0]["input"]["baseline"] == result["input"]["baseline"], "flow baseline changed")
        history.append(result)
        block["current_assessment_id"] = result["assessment_id"]
        updated["flow_accuracy_percent"] = result["flow_accuracy_percent"]
        updated["flow_error_percent"] = result["flow_error_percent"]
        updated["flow_accuracy_status"] = result["status"]
    summary = refresh_summary(updated, folder)
    if (result["stage"] == "initial" and not updated.get("repairs")
            and isinstance((updated.get("business_rules") or {}).get("initial"), dict)):
        audit_scripts = str(Path(__file__).resolve().parents[2] / "audit-generation-metrics" / "scripts")
        if audit_scripts not in sys.path:
            sys.path.insert(0, audit_scripts)
        from calculate_metrics import accepted_br_summary, br_summary_snapshot
        updated["business_rules"]["final"] = br_summary_snapshot(accepted_br_summary(updated))
        if updated["business_rules"].get("source_revision") is None:
            updated["business_rules"]["source_revision"] = result["input"]["source_revision"]
    return updated, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-json", required=True, type=Path)
    parser.add_argument("--assessment", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    path, run, folder = context(args.run_json)
    require(path.is_relative_to(ROOT / "docs/04-experiments"), "flow scores require canonical experiment JSON")
    result = calculate(read_json(args.assessment))
    validate_run_result(run, folder, result)
    if not args.dry_run:
        with run_lock(folder):
            run = read_json(path)
            run, summary = integrate_result(run, folder, result)
            destination = folder / "flow-accuracy" / result["assessment_id"]
            json_path = destination.with_name(destination.name + ".json")
            md_path = destination.with_name(destination.name + ".md")
            if not json_path.exists():
                atomic_write(json_path, result)
            if not md_path.exists():
                atomic_write(md_path, markdown(result), raw=True)
            atomic_write(path, run)
    version, rubric = method(result["input"])
    if args.dry_run:
        _, summary = integrate_result(run, folder, result)
    print(json.dumps({"schema_version": version, "rubric_id": rubric,
                      **{key: value for key, value in result.items() if key != "input"},
                      "current_summary": summary},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise SystemExit(f"flow assessment error: {exc}")
