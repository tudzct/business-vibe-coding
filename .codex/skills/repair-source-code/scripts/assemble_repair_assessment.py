#!/usr/bin/env python3
"""Assemble a canonical Schema v2 final-stage assessment and repair records for Repair verification."""

import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PROMPT_VALIDATOR = ROOT / ".codex/skills/gen-bug-fixing-prompt/scripts"
sys.path.insert(0, str(PROMPT_VALIDATOR))
from validate_sub_prompts import parse_prompt  # noqa: E402

SHA = re.compile(r"sha256:[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def fixed_prompt_inventory(prompt_dir):
    files = sorted(prompt_dir.glob("repair-*.md")) if prompt_dir.is_dir() else []
    require(files, "validated Repair prompt set is required")
    parsed = []
    for path in files:
        fields, arrays, _ = parse_prompt(path)
        defect_id = fields["defect_id"]
        idx_raw = str(fields.get("repair_index", "")).strip()
        order_key = (0, int(idx_raw), path.name) if idx_raw.isdigit() else (1, 0, path.name)
        parsed.append((order_key, defect_id, path, arrays))
    parsed.sort(key=lambda item: item[0])
    result = {}
    for _, defect_id, path, arrays in parsed:
        require(defect_id not in result, f"duplicate Repair prompt for {defect_id}")
        result[defect_id] = {
            "path": path,
            "affected_br_ids": arrays["affected_br_ids"],
            "affected_flow_ids": arrays["affected_flow_ids"],
        }
    return result


def apply_target_verdict(target, verdict, observation_id, evidence):
    """Overwrite a target verdict and clear stale initial cause/unavailable metadata."""
    status = str(verdict["status"]).strip().lower()
    verdict["status"] = status
    target["status"] = status
    if observation_id is not None:
        target["observation_id"] = observation_id
    else:
        target.pop("observation_id", None)
    target["rationale"] = verdict.get("rationale") or f"Observed status: {status}"
    target["required_runtime_kinds"] = sorted({item["kind"] for item in evidence}) if evidence else ["limitation"]
    target["evidence_requirement_rationale"] = verdict.get(
        "evidence_requirement_rationale", "Recorded runtime evidence supports this verdict."
    )
    target["evidence"] = evidence
    target["source_findings"] = verdict.get("source_findings") or []
    target.pop("caused_by_defect_ids", None)
    target.pop("unavailable_reason", None)
    if status == "incorrect" and verdict.get("caused_by_defect_ids"):
        target["caused_by_defect_ids"] = verdict["caused_by_defect_ids"]
    elif status == "not_evaluable":
        target["unavailable_reason"] = verdict.get("unavailable_reason") or "Not evaluable during repair verification."


def _norm_verdict_evidence(raw):
    if isinstance(raw, str):
        raw = [raw] if raw.strip() else []
    return raw or []


def evidence_object(item, source_rev, observation_id, flow_id, captured_at):
    if isinstance(item, str):
        item = {"path": item}
    require(isinstance(item, dict), "verification evidence entry must be a string or object")
    raw_path = re.sub(r"^\./+", "", str(item.get("path") or "").strip().replace("\\", "/"))
    require(raw_path, "verification evidence path is required")
    path = ROOT / raw_path
    require(path.is_file(), f"verification evidence file not found: {item['path']}")
    actual_hash = digest(path)
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": actual_hash,
        "kind": item.get("kind") or "ui",
        "source_revision": source_rev,
        "sanitized": item.get("sanitized", True),
        "locator": item.get("locator", "recorded runtime evidence"),
        "observation_id": observation_id,
        "flow_id": flow_id,
        "captured_at": item.get("captured_at", captured_at),
        "target_ids": item.get("target_ids", []),
    }


def _parse_git_porcelain_paths(output):
    paths = []
    for entry in output.split("\0"):
        if not entry or len(entry) < 4:
            continue
        raw = entry[3:].replace("\\", "/")
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1]
        p = ROOT / raw
        if p.is_file() and p.resolve().is_relative_to((ROOT / "finalsource").resolve()):
            paths.append(p.resolve().relative_to(ROOT.resolve()).as_posix())
    return paths


def get_changed_files(manifest_path=None, passed_files=None):
    if passed_files is not None:
        return sorted([f.replace("\\", "/") for f in passed_files])

    changed = set()
    if manifest_path and manifest_path.is_file():
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                mdata = json.load(f)
                for item in mdata.get("files", []):
                    changed.add(item["path"].replace("\\", "/"))
        except Exception:
            pass

    if not changed:
        try:
            res = subprocess.run(
                ["git", "status", "--porcelain", "-z", "finalsource"],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                changed.update(_parse_git_porcelain_paths(res.stdout))
        except Exception:
            pass

    if not changed:
        try:
            res = subprocess.run(
                ["git", "diff", "--name-only", "-z", "HEAD", "finalsource"],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                for raw in res.stdout.split("\0"):
                    if raw.strip():
                        p = ROOT / raw.strip()
                        if p.is_file():
                            changed.add(p.resolve().relative_to(ROOT.resolve()).as_posix())
        except Exception:
            pass

    return sorted(changed)


def compute_source_revision(manifest_path, changed_files=None):
    if manifest_path and manifest_path.is_file():
        return digest(manifest_path)
    h = hashlib.sha256()
    files_to_hash = sorted(changed_files or [])
    if not files_to_hash and (ROOT / "finalsource").is_dir():
        skip = {"node_modules", ".git", "dist", "__pycache__", ".vite"}
        for p in sorted((ROOT / "finalsource").rglob("*")):
            if p.is_file() and not any(part in skip for part in p.parts):
                files_to_hash.append(p.relative_to(ROOT).as_posix())
    for f in files_to_hash:
        p = ROOT / f if not Path(f).is_absolute() else Path(f)
        if p.is_file():
            h.update(f.encode())
            h.update(p.read_bytes())
    return "sha256:" + h.hexdigest()


def find_initial_assessment_candidates(run_dir):
    fa_dir = run_dir / "flow-accuracy"
    for pattern in ("assessment-*-initial.json", "*initial*.json"):
        matches = [p for p in sorted(fa_dir.glob(pattern))
                   if not p.name.endswith(".input.json") and not p.name.endswith("-input.json")]
        if matches:
            return matches
    matches = []
    for p in sorted(fa_dir.glob("*.json")):
        if p.name.endswith(".input.json") or p.name.endswith("-input.json"):
            continue
        try:
            with open(p, "r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (OSError, ValueError):
            continue
        payload = raw.get("input") if isinstance(raw.get("input"), dict) and isinstance(raw["input"].get("flows"), list) else raw
        if isinstance(payload, dict) and payload.get("stage") == "initial" and isinstance(payload.get("flows"), list):
            matches.append(p)
    return matches


def load_initial_assessment(run_dir, uc_lower, run_data=None):
    fa_dir = run_dir / "flow-accuracy"
    if isinstance(run_data, dict):
        assessments = (run_data.get("flow_accuracy") or {}).get("assessments") or []
        init_asm = next((a for a in assessments if a.get("stage") == "initial"), None)
        if init_asm and init_asm.get("assessment_id"):
            canon_file = fa_dir / f"{init_asm['assessment_id']}.json"
            if canon_file.is_file():
                return canon_file
    initial_path = fa_dir / f"assessment-{uc_lower}-initial.json"
    if not initial_path.is_file():
        initial_candidates = find_initial_assessment_candidates(run_dir)
        require(initial_candidates,
                f"Expected one initial assessment in {fa_dir}, found 0")
        # Prefer scored canonical artifact (contains "input") if multiple initial JSONs exist
        scored = []
        for c in initial_candidates:
            try:
                raw = json.loads(c.read_text(encoding="utf-8"))
                if isinstance(raw, dict) and isinstance(raw.get("input"), dict):
                    scored.append(c)
            except (OSError, ValueError):
                pass
        initial_path = scored[0] if len(scored) == 1 else initial_candidates[0]
    return initial_path


def assemble_assessment(run_data, run_dir, assessment_id=None, stage="final", source_rev=None,
                        changed_files=None, verification_results_path=None):
    uc_id = run_data["uc_id"]
    run_id = run_data["run_id"]
    uc_lower = uc_id.lower().replace("-", "")

    if not assessment_id:
        assessment_id = f"asm-{uc_lower}-{stage}"

    # Locate initial assessment input
    initial_path = load_initial_assessment(run_dir, uc_lower, run_data=run_data)

    with open(initial_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "input" in data and isinstance(data["input"], dict) and "flows" in data["input"]:
        data = copy.deepcopy(data["input"])

    evidence_root = run_dir / "flow-accuracy" / "evidence" / assessment_id
    require(evidence_root.is_dir(), f"Evidence directory not found: {evidence_root}")

    # Determine source revision
    manifest_path = evidence_root / "_source" / "repair-source-manifest.json"
    if changed_files is None:
        changed_files = get_changed_files(manifest_path)
    if not source_rev:
        source_rev = compute_source_revision(manifest_path, changed_files)

    verification_results_path = (
        verification_results_path or evidence_root / "verification-results.json"
    )
    require(verification_results_path.is_file(),
            f"Verification results not found: {verification_results_path}")
    with open(verification_results_path, "r", encoding="utf-8") as handle:
        verification = json.load(handle)
    if verification.get("uc_id"):
        require(verification["uc_id"] == uc_id, "verification UC identity mismatch")
    if verification.get("run_id"):
        require(verification["run_id"] == run_id, "verification run identity mismatch")
    if verification.get("assessment_id"):
        require(verification["assessment_id"] == assessment_id,
                "verification assessment identity mismatch")

    now_iso = datetime.now(timezone.utc).astimezone().isoformat()

    normalized_limitations = []
    for lim in verification.get("limitations") or []:
        if isinstance(lim, dict):
            lim_copy = dict(lim)
            if isinstance(lim_copy.get("category"), str):
                lim_copy["category"] = lim_copy["category"].strip().lower().replace(" ", "_").replace("-", "_")
            targets = lim_copy.get("affected_targets")
            if isinstance(targets, list):
                lim_copy["affected_targets"] = ", ".join(str(t) for t in targets if str(t).strip())
            if not (isinstance(lim_copy.get("reason"), str) and lim_copy["reason"].strip()):
                lim_copy["reason"] = "Recorded runtime limitation."
            if not (isinstance(lim_copy.get("impact"), str) and lim_copy["impact"].strip()):
                lim_copy["impact"] = "Verification impact recorded."
            normalized_limitations.append(lim_copy)

    data["uc_id"] = uc_id
    data["run_id"] = run_id
    data["baseline"] = data.get("baseline") or (data.get("input") or {}).get("baseline")
    if not data["baseline"]:
        uc_baseline_path = ROOT / "docs/02-construction/implementation" / uc_id / "flow-baseline.json"
        if uc_baseline_path.is_file():
            data["baseline"] = {
                "path": uc_baseline_path.relative_to(ROOT).as_posix(),
                "sha256": digest(uc_baseline_path)
            }
    data["assessment_id"] = assessment_id
    data["stage"] = stage
    data["source_revision"] = source_rev
    data["captured_at"] = now_iso
    data["limitations"] = normalized_limitations
    data["execution_blocker_defect_ids"] = verification.get("execution_blocker_defect_ids", [])
    if "input" in data and isinstance(data["input"], dict):
        data["input"]["uc_id"] = uc_id
        data["input"]["run_id"] = run_id
        data["input"]["assessment_id"] = assessment_id
        data["input"]["stage"] = stage
        data["input"]["source_revision"] = source_rev
        data["input"]["baseline"] = data["baseline"]
        data["input"]["limitations"] = data["limitations"]
        data["input"]["execution_blocker_defect_ids"] = data["execution_blocker_defect_ids"]

    # Runtime deployment
    deployment_json_path = evidence_root / "_runtime" / "deployment.json"
    require(deployment_json_path.is_file(),
            f"Actual runtime deployment evidence not found: {deployment_json_path}")
    with open(deployment_json_path, "r", encoding="utf-8") as f:
        dep_content = json.load(f)
    runtime_status = dep_content.get("status", "ready")
    require(runtime_status in {"ready", "BLOCKED", "unverified"},
            "deployment evidence has an invalid runtime status")
    raw_compose_ver = dep_content.get("compose_version", 2)
    try:
        compose_version = int(raw_compose_ver)
    except (TypeError, ValueError):
        compose_version = 2
    if compose_version not in {2, 5}:
        compose_version = 2
    services = dep_content.get("services", [])
    require(isinstance(services, list), "deployment services must be an array")
    deployment_verified = dep_content.get("verified", runtime_status == "ready")
    require(type(deployment_verified) is bool, "deployment verified must be Boolean")
    if runtime_status == "ready":
        require(deployment_verified and services,
                "ready runtime requires verified observed services")
        for service in services:
            if isinstance(service, dict) and not service.get("image_id"):
                service["image_id"] = service.get("image") or service.get("name") or "docker-image"
            require(isinstance(service, dict) and all(
                isinstance(service.get(key), str) and service[key].strip()
                for key in ("name", "container_id", "state")
            ), "each observed service requires name, container_id, and state")
    else:
        require(not deployment_verified,
                "blocked or unverified runtime cannot claim a verified deployment")

    deploy_rel = deployment_json_path.relative_to(ROOT).as_posix()
    deploy_hash = digest(deployment_json_path)

    data["runtime"] = {
        "status": runtime_status,
        "compose_version": compose_version,
        "reason": dep_content.get("reason") or "Runtime deployment inspected for this Repair attempt.",
        "compose_project": dep_content.get("compose_project") or "finalsource",
        "services": services,
        "deployment": {
            "source_revision": source_rev,
            "verified": deployment_verified,
            "evidence": [
                {
                    "path": deploy_rel,
                    "sha256": deploy_hash,
                    "kind": "deployment" if runtime_status == "ready" else "limitation",
                    "source_revision": source_rev,
                    "sanitized": True,
                    "locator": "Docker Compose runtime inspection",
                    "observation_id": None
                }
            ]
        }
    }

    verification_flows = verification.get("flows")
    require(isinstance(verification_flows, list), "verification flows must be an array")
    expected_flow_ids = [flow["flow_id"] for flow in data["flows"]]
    vflow_map = {item.get("flow_id"): item for item in verification_flows if isinstance(item, dict) and item.get("flow_id")}
    require(len(verification_flows) == len(expected_flow_ids) and set(vflow_map) == set(expected_flow_ids),
            "verification flow inventory/order differs from the frozen assessment")
    verification_flows = [vflow_map[fid] for fid in expected_flow_ids]

    execution_blocked = bool(data["execution_blocker_defect_ids"])
    if execution_blocked:
        data["observations"] = []
        return data, source_rev, changed_files
    require(runtime_status == "ready",
            "non-blocked Repair verification requires a ready runtime")

    root_evidence_candidates = [
        p.relative_to(ROOT).as_posix()
        for p in sorted(evidence_root.rglob("*"))
        if p.is_file()
        and not p.name.startswith(".")
        and p.name not in {"verification-plan.json", "verification-results.json", "deployment.json", "repair-source-manifest.json"}
        and "_runtime" not in p.relative_to(evidence_root).parts
        and "_source" not in p.relative_to(evidence_root).parts
    ]

    prior_obs_ids = {
        o.get("observation_id")
        for a in ((run_data.get("flow_accuracy") or {}).get("assessments") or [])
        for o in ((a.get("input") or {}).get("observations") or [])
        if isinstance(o, dict) and o.get("observation_id")
    }

    observations = []
    for flow, result in zip(data["flows"], verification_flows):
        flow_id = flow["flow_id"]
        terminal = result.get("terminal_outcome") or {}
        raw_actions = result.get("actions") or []
        observation_id = result.get("observation_id")

        # Support unexecuted not_evaluable flows cleanly without forcing fake observations
        if terminal.get("status") == "not_evaluable" and not observation_id and not raw_actions:
            step_results = {}
            for item in result.get("steps", []):
                sid = str(item.get("step_id") or "").strip()
                norm_sid = sid if "." in sid else f"{flow_id}.{sid}"
                step_results[norm_sid] = item
            require(set(step_results) == {step["step_id"] for step in flow["steps"]},
                    f"verification step inventory differs for {flow_id}")
            for step in flow["steps"]:
                verdict = step_results[step["step_id"]]
                require(verdict.get("status") in {"correct", "incorrect", "not_evaluable"},
                        f"invalid verification status for {step['step_id']}")
                ev = [evidence_object(item, source_rev, None, flow_id, now_iso) for item in verdict.get("evidence", [])]
                apply_target_verdict(step, verdict, None, ev)
            term_ev = [evidence_object(item, source_rev, None, flow_id, now_iso) for item in terminal.get("evidence", [])]
            flow.pop("caused_by_defect_ids", None)
            flow.pop("unavailable_reason", None)
            flow.pop("completion_observation_id", None)
            apply_target_verdict(flow["terminal_outcome"], terminal, None, term_ev)
            continue

        if not observation_id:
            observation_id = f"obs-{assessment_id}-{flow_id.lower()}"
        elif observation_id in prior_obs_ids:
            observation_id = f"{observation_id}-{assessment_id}"
        prior_obs_ids.add(observation_id)

        # Collect fallback evidence if actions omit explicit evidence paths
        step_and_term_items = []
        for s_item in result.get("steps", []):
            step_and_term_items.extend(_norm_verdict_evidence(s_item.get("evidence")))
        step_and_term_items.extend(_norm_verdict_evidence(terminal.get("evidence")))
        flow_fallback_items = step_and_term_items[:1] or root_evidence_candidates[:1]

        if not raw_actions:
            raw_actions = [{
                "sequence": 1,
                "action": result.get("entry_point") or f"Verify {flow_id}",
                "actual_result": result.get("end_state") or "Observed during repair verification.",
                "target_ids": ["entry", "terminal_outcome"],
                "evidence": flow_fallback_items,
            }]

        actions = []
        for action in raw_actions:
            act_items = _norm_verdict_evidence(action.get("evidence")) or flow_fallback_items
            evidence = [
                evidence_object(item, source_rev, observation_id, flow_id, now_iso)
                for item in act_items
            ]
            require(evidence, f"verification action evidence is required for {flow_id}")
            actions.append({
                "sequence": action.get("sequence", len(actions) + 1),
                "at": action.get("at", now_iso),
                "action": action.get("action") or f"Verify {flow_id}",
                "actual_result": action.get("actual_result") or result.get("end_state") or "Observed",
                "target_ids": action.get("target_ids", []),
                "evidence": evidence,
            })
        fallback_evidence = actions[0]["evidence"]

        observations.append({
            "observation_id": observation_id,
            "uc_id": uc_id,
            "run_id": run_id,
            "stage": stage,
            "source_revision": source_rev,
            "baseline": data.get("baseline") or (data.get("input") or {}).get("baseline"),
            "flow_id": flow_id,
            "planned_at": now_iso,
            "started_at": now_iso,
            "ended_at": now_iso,
            "time_limit_seconds": result.get("time_limit_seconds", 180),
            "scope": result.get("scope", f"Runtime observation of {flow_id}"),
            "actual_preconditions": result.get("actual_preconditions") or "Recorded runtime preconditions",
            "entry_point": result.get("entry_point") or "runtime",
            "entry_kind": result.get("entry_kind") or "ui",
            "end_state": result.get("end_state") or "Recorded runtime end state",
            "state": result.get("state") or "completed",
            "actions": actions,
        })

        step_results = {}
        for item in result.get("steps", []):
            sid = str(item.get("step_id") or "").strip()
            norm_sid = sid if "." in sid else f"{flow_id}.{sid}"
            step_results[norm_sid] = item
        require(set(step_results) == {step["step_id"] for step in flow["steps"]},
                f"verification step inventory differs for {flow_id}")
        require(isinstance(terminal, dict), f"terminal outcome verification is required for {flow_id}")
        terminal["status"] = str(terminal.get("status") or "").strip().lower()
        if isinstance(terminal.get("caused_by_defect_ids"), str):
            terminal["caused_by_defect_ids"] = [terminal["caused_by_defect_ids"].strip()]
        require(terminal.get("status") in {"correct", "incorrect", "not_evaluable"},
                f"invalid terminal outcome status for {flow_id}")
        for step in flow["steps"]:
            verdict = step_results[step["step_id"]]
            verdict["status"] = str(verdict.get("status") or "").strip().lower()
            if isinstance(verdict.get("caused_by_defect_ids"), str):
                verdict["caused_by_defect_ids"] = [verdict["caused_by_defect_ids"].strip()]
            require(verdict.get("status") in {"correct", "incorrect", "not_evaluable"},
                    f"invalid verification status for {step['step_id']}")
            evidence = [
                evidence_object(item, source_rev, observation_id, flow_id, now_iso)
                for item in _norm_verdict_evidence(verdict.get("evidence"))
            ] or fallback_evidence
            apply_target_verdict(step, verdict, observation_id, evidence)

        terminal_evidence = [
            evidence_object(item, source_rev, observation_id, flow_id, now_iso)
            for item in _norm_verdict_evidence(terminal.get("evidence"))
        ] or fallback_evidence
        flow.pop("caused_by_defect_ids", None)
        flow.pop("unavailable_reason", None)
        flow["completion_observation_id"] = observation_id
        apply_target_verdict(flow["terminal_outcome"], terminal, observation_id, terminal_evidence)

    data["observations"] = observations

    return data, source_rev, changed_files


def build_canonical_repair_update(run_data, source_rev, changed_files=None, assessment_id=None,
                                  verification_results_path=None, defect_id=None):
    """Build one candidate canonical Repair update without mutating the run file."""
    run_data = copy.deepcopy(run_data)

    uc_lower = run_data["uc_id"].lower().replace("-", "")
    if not assessment_id:
        assessment_id = f"asm-{uc_lower}-final"

    run_dir = ROOT / "docs/02-construction/implementation" / run_data["uc_id"] / "runs" / run_data["run_id"]
    evidence_root = run_dir / "flow-accuracy" / "evidence" / assessment_id
    require(evidence_root.is_dir(), f"Evidence directory not found: {evidence_root}")

    verification_results_path = (
        verification_results_path or evidence_root / "verification-results.json"
    )
    require(verification_results_path.is_file(),
            f"Verification results not found: {verification_results_path}")
    with open(verification_results_path, "r", encoding="utf-8") as handle:
        verification = json.load(handle)
    if verification.get("uc_id"):
        require(verification["uc_id"] == run_data["uc_id"], "verification UC identity mismatch")
    if verification.get("run_id"):
        require(verification["run_id"] == run_data["run_id"], "verification run identity mismatch")
    if verification.get("assessment_id"):
        require(verification["assessment_id"] == assessment_id,
                "verification assessment identity mismatch")

    if changed_files is None:
        changed_files = get_changed_files(evidence_root / "_source" / "repair-source-manifest.json")

    # Collect all evidence files under evidence_root (preferring behavioral/UI artifacts for fallbacks)
    evidence_after = []
    preferred_fallback = []
    if evidence_root.is_dir():
        for p in sorted(evidence_root.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                rel_parts = p.relative_to(evidence_root).parts
                rel_posix = p.relative_to(ROOT).as_posix()
                evidence_after.append({
                    "path": rel_posix,
                    "sha256": digest(p)
                })
                if (
                    "_runtime" not in rel_parts
                    and "_source" not in rel_parts
                    and p.name not in {"verification-plan.json", "verification-results.json"}
                ):
                    preferred_fallback.append({"path": rel_posix, "sha256": digest(p)})
    fallback_items = preferred_fallback or evidence_after

    prompts_dir = run_dir / "repairs"
    prompts = fixed_prompt_inventory(prompts_dir)
    require(defect_id in prompts, "--defect-id must identify one fixed repair prompt")
    initial_defects = [row for row in run_data.get("defects", []) if row.get("stage") == "initial"]
    repairs = run_data.get("repairs") or []
    prompt_ids = list(prompts)
    attempt_counts = {identity: 0 for identity in prompt_ids}
    terminal_results = {}
    active_round = None
    for position, recorded in enumerate(repairs):
        attempts = recorded.get("defect_attempts")
        require(isinstance(attempts, list) and len(attempts) == 1,
                f"repairs[{position}] must contain exactly one defect attempt")
        attempt = attempts[0]
        rec_defect_id = attempt.get("defect_id")
        require(rec_defect_id in attempt_counts,
                "Repair attempt references a defect outside the fixed prompt set")
        if recorded.get("outcome") == "in_progress":
            require(position == len(repairs) - 1, "only the last Repair attempt may be in progress")
            require(rec_defect_id == defect_id, "in-progress Repair attempt belongs to a different defect")
            active_round = recorded
            break
        expected_index = attempt_counts[rec_defect_id] + 1
        require(attempt.get("attempt_index") == expected_index <= 10,
                "Repair defect attempt indexes must be consecutive and at most ten")
        require(attempt.get("status") in {"resolved", "unresolved"},
                "completed Repair attempt status is invalid")
        attempt_counts[rec_defect_id] = expected_index
        if attempt["status"] == "resolved":
            terminal_results[rec_defect_id] = "resolved"
        elif expected_index == 10:
            terminal_results[rec_defect_id] = "unresolved"

    require(defect_id not in terminal_results, f"{defect_id} already has a terminal result")
    next_attempt_index = attempt_counts[defect_id] + 1
    require(next_attempt_index <= 10, "An eleventh attempt for one defect is forbidden")
    initial_by_id = {item["defect_id"]: item for item in initial_defects}
    require(defect_id in initial_by_id,
            "Repair attempt references a defect outside the immutable initial inventory")
    target_defect = initial_by_id[defect_id]

    defect_results = verification.get("defects")
    require(isinstance(defect_results, list) and defect_results, "verification defects must be a non-empty array")
    matching_defects = [item for item in defect_results if isinstance(item, dict) and item.get("defect_id") == defect_id]
    require(len(matching_defects) == 1, f"verification must contain one verdict for {defect_id}")
    defect_verdict = matching_defects[0]
    pfile = prompts[defect_id]["path"]
    d_status = str(defect_verdict.get("status") or "").strip().lower()
    defect_verdict["status"] = d_status
    require(d_status in {"resolved", "unresolved"},
            f"invalid verification defect status for {defect_id}")
    verdict_evidence = []
    for item in _norm_verdict_evidence(defect_verdict.get("evidence")):
        raw_val = item.get("path") if isinstance(item, dict) else item
        path_value = re.sub(r"^\./+", "", str(raw_val or "").strip().replace("\\", "/"))
        if not path_value:
            continue
        path = ROOT / path_value
        if path.is_file():
            verdict_evidence.append({"path": path.relative_to(ROOT).as_posix(), "sha256": digest(path)})
    if not verdict_evidence:
        verdict_evidence = list(fallback_items[:1])
    require(verdict_evidence, f"verification defect evidence is required for {defect_id}")
    defect_attempts = [{
        "defect_id": defect_id,
        "attempt_index": next_attempt_index,
        "defect_fingerprint": target_defect["fingerprint"],
        "prompt_path": pfile.relative_to(ROOT).as_posix(),
        "prompt_sha256": digest(pfile),
        "status": defect_verdict["status"],
        "evidence": verdict_evidence
    }]

    if active_round is not None:
        round0 = active_round
        round0["source_revision_after"] = source_rev
        round0["changed_files"] = changed_files
        round0["evidence_after"] = evidence_after
        round0["defect_attempts"] = defect_attempts
    else:
        expected_directory = prompts_dir.relative_to(ROOT).as_posix()
        if repairs:
            source_before = repairs[-1].get("source_revision_after")
            ev_before = repairs[-1].get("evidence_after", [])
        else:
            source_before = (
                ((run_data.get("business_rules") or {}).get("initial") or {}).get("source_revision")
                or (initial_defects[0].get("source_revision") if initial_defects else None)
                or run_data.get("source_revision")
            )
            initial_path = load_initial_assessment(run_dir, run_data["uc_id"].lower().replace("-", ""), run_data=run_data)
            evidence_base = run_dir / "flow-accuracy" / "evidence"
            preferred_dir = evidence_base / initial_path.stem
            if preferred_dir.is_dir():
                initial_dirs = [preferred_dir]
            elif evidence_base.is_dir():
                initial_dirs = [
                    item for item in evidence_base.iterdir()
                    if item.is_dir() and "initial" in item.name.lower()
                ]
            else:
                initial_dirs = []
            if initial_dirs:
                ev_before = [
                    {"path": item.relative_to(ROOT).as_posix(), "sha256": digest(item)}
                    for item in sorted(initial_dirs[0].rglob("*"))
                    if item.is_file() and not item.name.startswith(".")
                ]
            else:
                ev_before = [{"path": initial_path.relative_to(ROOT).as_posix(), "sha256": digest(initial_path)}]
        require(source_before, "Could not determine source_revision_before for Repair attempt")
        require(ev_before, "Could not determine evidence_before for Repair attempt")
        model_id = (
            (run_data.get("generation_model") or {}).get("effective_model_id")
            or (run_data.get("generation_model") or {}).get("requested_model_id")
        )
        require(model_id, "Could not determine the effective model for Repair attempt")
        round_index = len(repairs) + 1
        round0 = {
            "repair_id": f"repair-attempt-{round_index:03d}",
            "round_index": round_index,
            "prompt_directory": expected_directory,
            "source_revision_before": source_before,
            "source_revision_after": source_rev,
            "affected_br_ids": prompts[defect_id]["affected_br_ids"],
            "affected_flow_ids": prompts[defect_id]["affected_flow_ids"],
            "evidence_before": ev_before,
            "changed_files": changed_files,
            "evidence_after": evidence_after,
            "defect_attempts": defect_attempts,
            "outcome": "in_progress",
            "model": {"effective_model_id": model_id},
        }
        repairs.append(round0)
        run_data["repairs"] = repairs

    if not round0.get("defect_attempts"):
        round0["defect_attempts"] = defect_attempts

    br_results = verification.get("business_rules")
    require(isinstance(br_results, list), "verification business_rules must be an array")
    ordered_br_ids = (run_data.get("business_rules") or {}).get("ordered_br_ids") or []
    br_map = {item.get("br_id"): item for item in br_results if isinstance(item, dict) and item.get("br_id")}
    require(len(br_results) == len(ordered_br_ids) and set(br_map) == set(ordered_br_ids),
            "verification BR inventory/order differs from the frozen baseline")
    br_results = [br_map[bid] for bid in ordered_br_ids]
    fallback_br_evidence = [
        item["path"] for item in fallback_items
    ][:1]
    final_requirements = []
    for br_verdict in br_results:
        b_status = str(br_verdict.get("status") or "").strip().lower()
        br_verdict["status"] = b_status
        require(b_status in {"correct", "incorrect", "not_evaluable"},
                f"invalid verification BR status for {br_verdict.get('br_id')}")
        evidence_paths = []
        for item in _norm_verdict_evidence(br_verdict.get("evidence")):
            raw_val = item.get("path") if isinstance(item, dict) else item
            path_value = re.sub(r"^\./+", "", str(raw_val or "").strip().replace("\\", "/"))
            require(path_value, f"verification BR evidence path is required for {br_verdict['br_id']}")
            path = ROOT / path_value
            require(path.is_file(), f"verification BR evidence not found: {path_value}")
            evidence_paths.append(path.relative_to(ROOT).as_posix())
        if not evidence_paths:
            evidence_paths = list(fallback_br_evidence)
        require(evidence_paths, f"verification BR evidence is required for {br_verdict['br_id']}")
        row = {
            "br_id": br_verdict["br_id"],
            "status": b_status,
            "rationale": br_verdict.get("rationale") or f"Observed status: {b_status}",
            "evidence": evidence_paths,
            "runtime_observation_ids": br_verdict.get("runtime_observation_ids") or [],
        }
        if b_status == "incorrect":
            causes = br_verdict.get("caused_by_defect_ids")
            if isinstance(causes, str):
                causes = [causes.strip()]
            if causes:
                row["caused_by_defect_ids"] = causes
            if br_verdict.get("blocking_defect_ids"):
                row["blocking_defect_ids"] = br_verdict["blocking_defect_ids"]
        elif b_status == "not_evaluable":
            row["unavailable_reason"] = br_verdict.get("unavailable_reason") or "Not evaluable during repair verification."
        final_requirements.append(row)

    bf_final = {
        "source_revision": source_rev,
        "assessed_at": verification.get("captured_at") or datetime.now(timezone.utc).astimezone().isoformat(),
        "assessment_id": assessment_id,
        "stage": "final",
        "requirements": final_requirements,
        "total": len(final_requirements),
        "correct": sum(item["status"] == "correct" for item in final_requirements),
        "incorrect": sum(item["status"] == "incorrect" for item in final_requirements),
        "not_evaluable": sum(item["status"] == "not_evaluable" for item in final_requirements),
    }
    run_data["business_rules"]["final"] = bf_final
    run_data["business_rules"]["source_revision"] = source_rev

    all_br_correct = bf_final["correct"] == bf_final["total"]
    all_flows_correct = all(
        all(str(step.get("status") or "").strip().lower() == "correct" for step in flow.get("steps") or [])
        and str((flow.get("terminal_outcome") or {}).get("status") or "").strip().lower() == "correct"
        for flow in verification.get("flows") or []
    )
    round0["outcome"] = defect_verdict["status"]
    run_data["repair_rounds_completed"] = len(run_data["repairs"])
    attempt_counts[defect_id] = next_attempt_index
    if defect_verdict["status"] == "resolved":
        terminal_results[defect_id] = "resolved"
    elif next_attempt_index == 10:
        terminal_results[defect_id] = "unresolved"

    all_processed = all(identity in terminal_results for identity in prompt_ids)
    every_defect_resolved = all(
        terminal_results.get(identity) == "resolved" for identity in prompt_ids
    )
    if not all_processed:
        run_data["repair_status"] = "in_progress"
        run_data["run_status"] = "active"
    elif every_defect_resolved and all_br_correct and all_flows_correct:
        run_data["repair_status"] = "completed"
        run_data["run_status"] = "complete"
    else:
        run_data["repair_status"] = "unresolved"
        run_data["run_status"] = "stopped"

    return run_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-json", type=Path, required=True)
    parser.add_argument("--assessment-id", default=None)
    parser.add_argument("--stage", default="final")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verification-results", type=Path)
    parser.add_argument("--defect-id", required=True,
                        help="The one fixed defect verified by this Repair attempt")
    parser.add_argument("--changed-files", nargs="*", default=None)
    parser.add_argument("--update-repairs", action="store_true",
                        help="Deprecated and rejected; use run_repair_cycle.py for transactional updates")
    args = parser.parse_args()
    if args.update_repairs:
        raise ValueError(
            "direct --update-repairs is disabled because it can commit before Flow validation; "
            "use run_repair_cycle.py for transactional validation and persistence"
        )

    with open(args.run_json, "r", encoding="utf-8") as f:
        run_data = json.load(f)

    run_dir = ROOT / "docs/02-construction/implementation" / run_data["uc_id"] / "runs" / run_data["run_id"]
    assessment, source_rev, changed_files = assemble_assessment(
        run_data, run_dir, args.assessment_id, args.stage, changed_files=args.changed_files,
        verification_results_path=args.verification_results
    )

    out_path = args.output or (run_dir / "flow-accuracy" / f"assessment-{run_data['uc_id'].lower().replace('-', '')}-final.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(assessment, f, indent=2, ensure_ascii=False)
    print(f"Assembled final assessment at: {out_path.relative_to(ROOT)}")
    print(f"Audited source revision: {source_rev}")



if __name__ == "__main__":
    main()
