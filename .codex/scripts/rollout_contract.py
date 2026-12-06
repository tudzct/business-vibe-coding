"""Resolve and stream the active Codex rollout for deterministic telemetry."""

import hashlib
import json
import os
from pathlib import Path
import re

from metrics_contract import USAGE, digest, require, usage


START = {"turn_started", "task_started"}
END = {"turn_complete", "turn_completed", "task_complete", "task_completed"}
ABORT = {"turn_aborted", "task_aborted"}
INTERNAL_USER_CONTEXT = re.compile(
    r"<(?P<tag>external_codex_apps_[A-Za-z0-9_.:-]+)>.*</(?P=tag)>", re.DOTALL)


def content_text(content):
    if not isinstance(content, list):
        return ""
    return "\n".join(
        item["text"] for item in content
        if isinstance(item, dict) and item.get("type") in {"input_text", "text", "Text"}
        and isinstance(item.get("text"), str)
    ).strip()


def is_internal_user_context(message):
    return bool(INTERNAL_USER_CONTEXT.fullmatch(message.strip()))


def resolve_current_rollout():
    """Prefer the environment-bound rollout, then the newest rollout.

    The fallback is valid for this workflow because the operator runs only one
    active Codex chat at a time. A repository path supplied by the model is
    deliberately not accepted.
    """
    sessions_root = Path.home() / ".codex" / "sessions"
    require(sessions_root.is_dir(), f"Codex sessions directory not found: {sessions_root}")

    session_id = os.environ.get("CODEX_SESSION_ID")
    thread_id = os.environ.get("CODEX_THREAD_ID")
    for identity in (session_id, thread_id):
        if not identity:
            continue
        matches = list(sessions_root.rglob(f"*{identity}*.jsonl"))
        if matches:
            return max(matches, key=lambda item: item.stat().st_mtime_ns), session_id

    rollouts = list(sessions_root.rglob("rollout-*.jsonl"))
    require(rollouts, f"no Codex rollout found in {sessions_root}")
    return max(rollouts, key=lambda item: item.stat().st_mtime_ns), None


def resolve_rollout_by_session_id(session_id):
    """Locate a persisted rollout JSONL file by its session ID."""
    sessions_root = Path.home() / ".codex" / "sessions"
    require(sessions_root.is_dir(), f"Codex sessions directory not found: {sessions_root}")
    matches = list(sessions_root.rglob(f"*{session_id}*.jsonl"))
    require(matches, f"rollout file for session '{session_id}' not found in {sessions_root}")
    return max(matches, key=lambda item: item.stat().st_mtime_ns)


def _parse_rollout_file(path, expected_session_id=None):
    """Parse one rollout JSONL file with incremental hashing and bounded memory."""
    turns, current, previous, session_id = [], None, None, None
    offset = 0
    full_hasher = hashlib.sha256()
    prefix_hasher = hashlib.sha256()
    diagnostics = {"token_updates": 0, "duplicate_updates": 0, "counter_resets": 0}
    file_size = path.stat().st_size

    with path.open("rb") as stream:
        remaining = file_size
        while remaining > 0:
            line = stream.readline(remaining)
            require(bool(line), "rollout ended before its captured snapshot size")
            remaining -= len(line)
            offset += len(line)
            full_hasher.update(line)
            prefix_hasher.update(line)
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                require(offset == file_size and not line.endswith(b"\n"), "malformed JSONL record")
                break
            top, payload = record.get("type"), record.get("payload") or {}
            kind, at = payload.get("type"), record.get("timestamp")
            if top == "session_meta":
                session_id = payload.get("id") or session_id
            if top == "event_msg" and kind in START:
                if current:
                    turns.append(current)
                current = {"turn_id": payload.get("turn_id"), "turn_number": len(turns) + 1,
                           "started_at": at, "ended_at": None, "completed": False,
                           "message": "", "model": None, "tokens": None,
                           "turn_context_seen": False, "user_message_seen": False,
                           "usage_updates": 0, "tool_call_count": 0, "call_ids": set(),
                           "prefix_bytes": None, "prefix_sha256": None}
            elif top == "turn_context" and current:
                current["turn_context_seen"] = True
                current["turn_id"] = current["turn_id"] or payload.get("turn_id")
                current["model"] = payload.get("model") or current["model"]
            elif top == "event_msg" and kind == "user_message" and current:
                message = payload.get("message")
                if isinstance(message, str):
                    current["message"] = message.strip()
                    current["user_message_seen"] = True
            elif top == "event_msg" and kind == "item_completed" and current:
                item = payload.get("item") or {}
                if isinstance(item, dict) and item.get("type") == "UserMessage":
                    message = content_text(item.get("content"))
                    if message:
                        # This is the authoritative user message emitted by the
                        # current Codex rollout format. It may replace an earlier
                        # response_item fallback containing injected app context.
                        current["message"] = message
                        current["user_message_seen"] = True
            elif top == "response_item" and current:
                if payload.get("role") == "user" and current["turn_context_seen"] and not current["user_message_seen"]:
                    message = content_text(payload.get("content"))
                    if message and not is_internal_user_context(message):
                        current["message"] = message
                        current["user_message_seen"] = True
                if isinstance(kind, str) and kind.endswith("_call"):
                    call_id = payload.get("call_id") or payload.get("id")
                    if not call_id or call_id not in current["call_ids"]:
                        current["tool_call_count"] += 1
                        if call_id:
                            current["call_ids"].add(call_id)
            elif top == "event_msg" and kind in END | ABORT and current:
                require(not payload.get("turn_id") or payload["turn_id"] == current["turn_id"],
                        "completion turn identity mismatch")
                current.update(ended_at=at, completed=True, terminal_event=kind,
                               prefix_bytes=offset,
                               prefix_sha256="sha256:" + prefix_hasher.copy().hexdigest())
                turns.append(current)
                current = None

            if top != "event_msg" or kind != "token_count":
                continue
            info = payload.get("info") or {}
            if not isinstance(info.get("total_token_usage"), dict):
                continue
            counters = usage(info["total_token_usage"])
            if counters == previous:
                diagnostics["duplicate_updates"] += 1
                continue
            backwards = previous is not None and any(
                counters[key] is not None and previous[key] is not None and counters[key] < previous[key]
                for key in USAGE)
            if backwards:
                diagnostics["counter_resets"] += 1
                delta = usage(info.get("last_token_usage"))
            elif previous is None:
                delta = counters.copy()
                if current and isinstance(info.get("last_token_usage"), dict):
                    first_usage = usage(info["last_token_usage"])
                    require(all(counters[key] == first_usage[key]
                                for key in ("input_tokens", "output_tokens", "total_tokens")),
                            "first cumulative event contains prior usage without a baseline; supply complete rollout")
            else:
                delta = {key: None if counters[key] is None or previous[key] is None
                         else counters[key] - previous[key] for key in USAGE}
            previous = counters
            diagnostics["token_updates"] += 1
            if current:
                old = current["tokens"]
                current["tokens"] = delta if old is None else {
                    key: None if old[key] is None or delta[key] is None else old[key] + delta[key]
                    for key in USAGE}
                current["usage_updates"] += 1

    if current:
        turns.append(current)
    require(session_id, "session_meta.id required; do not infer identity from file recency")
    if expected_session_id:
        require(session_id == expected_session_id, "resolved rollout session identity mismatch")
    require(all(turn["turn_id"] for turn in turns), "explicit turn IDs required")
    require(len({turn["turn_id"] for turn in turns}) == len(turns), "duplicate turn IDs")
    for turn in turns:
        turn["session_id"] = session_id
    return {"session_id": session_id, "file_name": path.name,
            "sha256": "sha256:" + full_hasher.hexdigest(),
            "turns": turns, "diagnostics": diagnostics}


def analyze_session(extra_session_ids=None):
    """Parse the active Codex rollout and optionally merge earlier UC/run sessions."""
    path, expected_session_id = resolve_current_rollout()
    active = _parse_rollout_file(path, expected_session_id)
    if not extra_session_ids:
        active["sessions"] = [{k: active[k] for k in ("session_id", "file_name", "sha256")}]
        return active

    ordered_ids = []
    for sid in extra_session_ids:
        if isinstance(sid, str) and sid and sid not in ordered_ids and sid != active["session_id"]:
            ordered_ids.append(sid)

    parsed_sessions = []
    for sid in ordered_ids:
        prior_path = resolve_rollout_by_session_id(sid)
        parsed_sessions.append(_parse_rollout_file(prior_path, sid))
    parsed_sessions.append(active)

    merged_turns = []
    merged_diagnostics = {"token_updates": 0, "duplicate_updates": 0, "counter_resets": 0}
    seen_turn_ids = set()
    for sess in parsed_sessions:
        for key in merged_diagnostics:
            merged_diagnostics[key] += sess["diagnostics"][key]
        for turn in sess["turns"]:
            require(turn["turn_id"] not in seen_turn_ids, f"duplicate turn ID across sessions: {turn['turn_id']}")
            seen_turn_ids.add(turn["turn_id"])
            turn["turn_number"] = len(merged_turns) + 1
            merged_turns.append(turn)

    return {
        "session_id": active["session_id"],
        "file_name": active["file_name"],
        "sha256": active["sha256"],
        "sessions": [{k: s[k] for k in ("session_id", "file_name", "sha256")} for s in parsed_sessions],
        "turns": merged_turns,
        "diagnostics": merged_diagnostics,
    }


def public_turn(turn):
    return {key: value for key, value in turn.items() if key not in (
        "message", "call_ids", "usage_updates", "turn_context_seen", "user_message_seen")} | {
        "message_sha256": digest(turn["message"].encode("utf-8"))}


def find_turn(session, turn_id):
    values = [turn for turn in session["turns"] if turn["turn_id"] == turn_id]
    require(len(values) == 1, f"turn not uniquely found: {turn_id}")
    return values[0]


def classified_phase(state, turn, session):
    """Return the live timing/control bucket, never a semantic token label."""
    number = turn["turn_number"]
    for phase, value in state["phases"].items():
        if value["status"] == "skipped":
            continue
        start = find_turn(session, value["first_turn_id"])["turn_number"]
        end = (find_turn(session, value["measurement_turn_id"])["turn_number"]
               if value.get("measurement_turn_id") else float("inf"))
        if start <= number < end:
            return phase
    return None
