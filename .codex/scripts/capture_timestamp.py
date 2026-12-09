#!/usr/bin/env python3
"""Capture a system instant and persist a UC-bound work segment, never backfill time."""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

from metrics_contract import (CORE, AUX, TIMING_PROTOCOL, context, current_source_revision, epoch, journal,
                              ledger_session_ids, register_session_id, require, run_lock, save_journal)
from rollout_contract import analyze_session, classified_phase, find_turn


def resolve_source_revision(raw_value):
    if raw_value is None or raw_value.strip().lower() in {"", "auto"}:
        return current_source_revision()
    require(re.fullmatch(r"sha256:[0-9a-fA-F]{64}", raw_value), "source revision needs full SHA-256")
    return raw_value.lower()


def _auto_close_prior_segment(segment, session, end_source="rollout_turn_boundary_pause"):
    """Close an unfinished segment from an earlier completed turn at that turn's rollout ended_at."""
    original = find_turn(session, segment["start"]["turn_id"])
    require(original["completed"] and original.get("ended_at"),
            "previous work segment belongs to an incomplete turn; end it before starting another")
    end_at = original["ended_at"]
    end_ms = epoch(end_at)
    if end_ms < segment["start"]["epoch_ms"]:
        end_at = segment["start"]["at"]
        end_ms = segment["start"]["epoch_ms"]
    segment["end"] = {
        "at": end_at,
        "epoch_ms": end_ms,
        "timing_protocol": TIMING_PROTOCOL,
        "uc_id": segment["start"]["uc_id"],
        "run_id": segment["start"]["run_id"],
        "session_id": segment["start"]["session_id"],
        "turn_id": segment["start"]["turn_id"],
        "phase": segment["start"]["phase"],
        "event": "end",
        "segment_id": segment["start"]["segment_id"],
        "source_revision": segment["start"]["source_revision"],
        "end_source": end_source,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-json", required=True)
    parser.add_argument("--phase", choices=CORE + AUX, required=True)
    parser.add_argument("--event", choices=("start", "end", "abandon"), required=True)
    parser.add_argument("--segment-id", required=True)
    parser.add_argument("--source-revision", default=None,
                        help="Full sha256:<64-hex> revision, or omit/'auto' to hash current finalsource/")
    parser.add_argument("--reason", help="Optional pause reason, or required reason when abandoning a missing endpoint")
    parser.add_argument("--pause", action="store_true",
                        help="Explicitly mark an end event as an interim pause while the phase remains in progress")
    args = parser.parse_args()
    _, run, folder = context(args.run_json)
    if args.event == "start" and args.phase in ("prompt_generation", "source_generation"):
        from preflight_configuration import preflight
        preflight(run["uc_id"], run_id=run["run_id"], run_json=args.run_json,
                  stage="prompt" if args.phase == "prompt_generation" else "source",
                  check_docker=False)
    source_revision = resolve_source_revision(args.source_revision)
    with run_lock(folder):
        state = journal(run, folder)
        require(state.get("timing_protocol") == TIMING_PROTOCOL,
                "unsupported timing protocol")
        session = analyze_session(extra_session_ids=ledger_session_ids(state, run.get("metrics")))
        current_turns = [t for t in session["turns"] if t["session_id"] == session["session_id"]]
        require(current_turns, "rollout contains no turns")
        turn = current_turns[-1]
        require(not turn["completed"], "current rollout has no active turn")
        turn_id = turn["turn_id"]
        if args.phase == "repair":
            if args.event == "start":
                require(run.get("repair_status") == "in_progress",
                        "prepare the first Repair verification attempt before source-correction START")
            elif args.event == "end":
                repair_status = run.get("repair_status")
                if args.pause:
                    require(repair_status == "in_progress",
                            "paused Repair END requires in_progress Repair status")
                else:
                    require(repair_status in {"completed", "unresolved", "blocked"},
                            "final Repair END requires a terminal Repair status (completed, unresolved, or blocked); pass --pause for an interim pause")
                if repair_status == "blocked":
                    require(run.get("run_status") == "blocked",
                            "blocked Repair must persist terminal blocked run status before END")
                elif repair_status in {"completed", "unresolved"}:
                    require(run.get("repair_rounds_completed", 0) > 0,
                            "completed or unresolved Repair requires at least one recorded attempt before END")
                if args.pause or repair_status != "blocked" or run.get("repairs"):
                    repair_scripts = Path(__file__).resolve().parents[1] / "skills/repair-source-code/scripts"
                    if str(repair_scripts) not in sys.path:
                        sys.path.insert(0, str(repair_scripts))
                    from validate_repair_rounds import validate_data as validate_repair_data
                    validate_repair_data(run, folder / "repairs", final=not args.pause)
        require(state["workflow_status"] == "open", "workflow is finalized")
        register_session_id(state, session["session_id"])
        require(turn_id not in {o["measurement_turn_id"] for o in state["observations"]},
                "measurement turn cannot capture workflow work")
        if args.event == "abandon":
            matches = [s for s in state["segments"] if s["start"]["segment_id"] == args.segment_id]
            require(len(matches) == 1 and "end" not in matches[0] and args.reason,
                    "abandon requires one unfinished segment and an explicit reason")
            original = find_turn(session, matches[0]["start"]["turn_id"])
            require(original["completed"] and original["turn_id"] != turn_id,
                    "abandon is only for an earlier terminal turn with a missing endpoint")
            require(matches[0]["start"]["phase"] == args.phase, "abandon phase mismatch")
            matches[0]["timing_unavailable_reason"] = args.reason
            matches[0]["abandoned_in_turn_id"] = turn_id
            save_journal(folder, state)
            print("Missing endpoint recorded; original time remains unavailable (no end timestamp invented).")
            return
        phase_entry = state["phases"].get(args.phase)
        if args.phase in CORE and not phase_entry:
            require(args.event == "start", "phase must start before ending")
            require(not any(p["status"] == "open" for p in state["phases"].values()), "close previous phase first")
            require(not any(s["start"]["turn_id"] == turn_id and s["start"]["phase"] in CORE
                            and s["start"]["phase"] != args.phase for s in state["segments"]),
                    "do not execute different core phases in one turn")
            prior = CORE[:CORE.index(args.phase)]
            require(all(state["phases"].get(p, {}).get("status") == "closed" for p in prior),
                    "preceding phase must be measured and closed first")
            if args.phase in ("source_generation", "repair"):
                activation = run.get("experiment_configuration", {}).get("run_activation")
                from metrics_contract import ROOT, read_json
                if activation and (ROOT / activation).is_file():
                    receipt = read_json(ROOT / activation)
                    require(all(receipt.get(k) == run[k] for k in ("uc_id", "run_id")), "run activation mismatch")
                    require(receipt.get("status") == "Confirmed" and receipt.get("artifact_type") == "run-activation",
                            "existing run activation must be Confirmed")
            state["phases"][args.phase] = {"status": "open", "first_turn_id": turn_id}
        if args.phase in {"sub_prompt_generation", "repair"} and args.event == "start":
            require(run.get("business_rules", {}).get("initial", {}).get("requirements"),
                    f"{args.phase} requires persisted first-pass BR assessment")
            current_gate = run.get("gates", {}).get("current")
            if args.phase == "sub_prompt_generation":
                require(current_gate == "repair_decision", "sub-prompt generation requires the Repair Decision gate")
                require(not run.get("repairs"), "sub-prompt generation must precede correction rounds")
                require(run.get("repair_prompt_directory") in (None, ""),
                        "sub-prompt generation cannot overwrite an already recorded prompt set")
            else:
                sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/advance-experiment-gate/scripts"))
                from record_gate import validate_repair_authorization
                approval = validate_repair_authorization(run)
                require(current_gate == "repair", "source correction requires the Repair gate")
                approval_turn = find_turn(session, approval["turn_id"])
                source_boundary = find_turn(session, state["phases"]["source_generation"]["measurement_turn_id"])
                require(source_boundary["turn_number"] < approval_turn["turn_number"] <= turn["turn_number"],
                        "repair decision must follow source measurement")
                require(approval_turn["message"].strip() and approval["turn_id"] not in
                        {o["measurement_turn_id"] for o in state["observations"]},
                        "repair decision must belong to a work turn, never a measurement turn")
        expected = classified_phase(state, turn, session)
        require(args.phase in AUX or args.phase == expected,
                "timestamp phase conflicts with open/closed phase boundaries")
        segments = state["segments"]
        matches = [s for s in segments if s["start"]["segment_id"] == args.segment_id]
        now = datetime.now().astimezone()
        value = {"at": now.isoformat(timespec="milliseconds"), "epoch_ms": round(now.timestamp() * 1000),
                 "timing_protocol": TIMING_PROTOCOL,
                 "uc_id": run["uc_id"], "run_id": run["run_id"], "session_id": session["session_id"],
                 "turn_id": turn_id, "phase": args.phase, "event": args.event,
                 "segment_id": args.segment_id, "source_revision": source_revision}
        if args.event == "end" and (args.pause or (args.phase == "repair" and run.get("repair_status") == "in_progress")):
            value["end_kind"] = "paused"
            if args.reason:
                value["pause_reason"] = args.reason
        if args.event == "start":
            require(not matches, "segment ID already exists; timestamps are immutable")
            for prior_seg in segments:
                if "end" not in prior_seg and not prior_seg.get("timing_unavailable_reason"):
                    require(prior_seg["start"]["turn_id"] != turn_id,
                            "end previous work segment in the current turn before starting another")
                    _auto_close_prior_segment(prior_seg, session, "rollout_turn_boundary_pause")
            segments.append({"start": value})
        else:
            require(len(matches) == 1 and "end" not in matches[0] and not matches[0].get("timing_unavailable_reason"),
                    "missing/already ended segment")
            require(matches[0]["start"]["phase"] == value["phase"], "end phase mismatch")
            if matches[0]["start"]["turn_id"] == value["turn_id"] and matches[0]["start"]["session_id"] == value["session_id"]:
                matches[0]["end"] = value
            else:
                _auto_close_prior_segment(matches[0], session, "rollout_turn_boundary_cross_turn_end")
                base_cont_id = f"{args.segment_id}__cont_{turn_id[:8]}"
                existing_ids = {s["start"]["segment_id"] for s in segments}
                cont_id = base_cont_id
                suffix = 2
                while cont_id in existing_ids:
                    cont_id = f"{base_cont_id}_{suffix}"
                    suffix += 1
                cur_start_at = turn["started_at"]
                cur_start_ms = epoch(cur_start_at)
                if cur_start_ms > value["epoch_ms"]:
                    cur_start_at = value["at"]
                    cur_start_ms = value["epoch_ms"]
                cont_start = {
                    "at": cur_start_at,
                    "epoch_ms": cur_start_ms,
                    "timing_protocol": TIMING_PROTOCOL,
                    "uc_id": run["uc_id"],
                    "run_id": run["run_id"],
                    "session_id": session["session_id"],
                    "turn_id": turn_id,
                    "phase": args.phase,
                    "event": "start",
                    "segment_id": cont_id,
                    "source_revision": matches[0]["start"]["source_revision"],
                    "start_source": "rollout_turn_boundary_resume",
                }
                cont_end = dict(value, segment_id=cont_id)
                segments.append({"start": cont_start, "end": cont_end})
                value = cont_end
        save_journal(folder, state)
        import json
        print(json.dumps(value, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"timestamp error: {exc}")
