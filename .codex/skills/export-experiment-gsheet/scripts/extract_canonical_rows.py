#!/usr/bin/env python3
"""Deterministically extract finalized canonical-run metrics for Google Sheets export."""

import argparse
import glob
import hashlib
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

HEADERS: List[str] = [
    "UC ID",
    "Use Case",
    "Run ID",
    "Run Order",
    "Generation Model",
    "Reasoning",
    "Audit Protocol",
    "Run Status",
    "First Pass BR Correct",
    "First Pass BR Incorrect",
    "First Pass BR Not Evaluable",
    "First Pass BR Acceptance (%)",
    "Final BR Correct",
    "Final BR Incorrect",
    "Final BR Not Evaluable",
    "Total BR",
    "Final BR Acceptance (%)",
    "Repairs",
    "Sub-prompts",
    "Prompt Gen Duration (s)",
    "Prompt Gen Wall-clock (s)",
    "Source Gen Duration (s)",
    "Source Gen Wall-clock (s)",
    "Sub-prompt Gen Duration (s)",
    "Sub-prompt Gen Wall-clock (s)",
    "Repair Duration (s)",
    "Repair Wall-clock (s)",
    "Workflow Duration (s)",
    "Workflow Wall-clock (s)",
    "Figma UI Accuracy (%)",
    "Flow Accuracy (%)",
    "Workflow Tokens",
    "Input Tokens",
    "Output Tokens",
    "Fresh Input",
    "Cached Input",
    "Reasoning Tokens",
    "Workflow Turns",
    "Tool Calls",
    "Final Source Hash",
    "Token Provenance",
]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return f"sha256:{h.hexdigest()}"


def val_or_na(v: Any) -> Any:
    if v is None:
        return "N/A"
    return v


def pct(num: Any, den: Any) -> Any:
    if isinstance(num, (int, float)) and isinstance(den, (int, float)) and den > 0:
        return round((num / den) * 100.0, 2)
    return "N/A"


def extract_final_source_hash(data: Dict[str, Any]) -> str:
    gates = data.get("gates", {}).get("history", [])
    for g in reversed(gates):
        if g.get("gate") in ("final_metrics", "repair", "first_pass_audit", "source"):
            rev = (g.get("evidence") or {}).get("source_revision")
            if rev:
                return rev
    repairs = data.get("repairs") or []
    if repairs and isinstance(repairs[-1], dict):
        rev = repairs[-1].get("source_revision_after")
        if rev:
            return rev
    return "N/A"


def extract_provenance(data: Dict[str, Any]) -> str:
    metrics = data.get("metrics") or {}
    prov = metrics.get("provenance_class")
    sess = (metrics.get("session") or {}).get("file_name")
    if prov and sess:
        return f"{prov}; {sess}"
    return prov or "N/A"


def phase_metric(phases: Dict[str, Any], phase_name: str, field: str) -> Any:
    phase = phases.get(phase_name)
    if not isinstance(phase, dict):
        return "N/A"
    status = phase.get("status")
    vals = phase.get("values") or {}
    if status == "skipped" and vals.get(field) is not None:
        return vals.get(field)
    return val_or_na(vals.get(field))


def extract_row(path: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    uc_id = data.get("uc_id")
    run_id = data.get("run_id")
    run_status = data.get("run_status")
    if not uc_id or not run_id:
        return None, f"{path}: missing uc_id or run_id"
    if run_status != "complete":
        return None, f"{path}: run_status is '{run_status}' (expected 'complete')"

    br = data.get("business_rules") or {}
    br_init = br.get("initial") or {}
    br_final = br.get("final") or {}

    init_c = val_or_na(br_init.get("correct"))
    init_i = val_or_na(br_init.get("incorrect"))
    init_ne = val_or_na(br_init.get("not_evaluable"))
    init_tot = br_init.get("total")

    fin_c = val_or_na(br_final.get("correct"))
    fin_i = val_or_na(br_final.get("incorrect"))
    fin_ne = val_or_na(br_final.get("not_evaluable"))
    fin_tot = val_or_na(br_final.get("total"))

    metrics = data.get("metrics") or {}
    phases = metrics.get("phases") or {}
    wf = metrics.get("workflow") or {}
    wf_tokens = wf.get("tokens") or {}

    inp = wf_tokens.get("input_tokens")
    cached = wf_tokens.get("cached_input_tokens")
    fresh = (inp - cached) if isinstance(inp, int) and isinstance(cached, int) else "N/A"

    gen_model = data.get("generation_model") or {}
    row_map: Dict[str, Any] = {
        "UC ID": uc_id,
        "Use Case": val_or_na(data.get("uc_name")),
        "Run ID": run_id,
        "Run Order": val_or_na(data.get("run_order")),
        "Generation Model": val_or_na(gen_model.get("requested_model_id")),
        "Reasoning": val_or_na(gen_model.get("requested_reasoning_effort")),
        "Audit Protocol": val_or_na(data.get("audit_protocol")),
        "Run Status": run_status,
        "First Pass BR Correct": init_c,
        "First Pass BR Incorrect": init_i,
        "First Pass BR Not Evaluable": init_ne,
        "First Pass BR Acceptance (%)": pct(br_init.get("correct"), init_tot),
        "Final BR Correct": fin_c,
        "Final BR Incorrect": fin_i,
        "Final BR Not Evaluable": fin_ne,
        "Total BR": fin_tot,
        "Final BR Acceptance (%)": pct(br_final.get("correct"), br_final.get("total")),
        "Repairs": val_or_na(data.get("repair_rounds_completed")),
        "Sub-prompts": val_or_na(data.get("all_sub_prompt_count")),
        "Prompt Gen Duration (s)": phase_metric(phases, "prompt_generation", "duration_seconds"),
        "Prompt Gen Wall-clock (s)": phase_metric(phases, "prompt_generation", "wall_clock_seconds"),
        "Source Gen Duration (s)": phase_metric(phases, "source_generation", "duration_seconds"),
        "Source Gen Wall-clock (s)": phase_metric(phases, "source_generation", "wall_clock_seconds"),
        "Sub-prompt Gen Duration (s)": phase_metric(phases, "sub_prompt_generation", "duration_seconds"),
        "Sub-prompt Gen Wall-clock (s)": phase_metric(phases, "sub_prompt_generation", "wall_clock_seconds"),
        "Repair Duration (s)": phase_metric(phases, "repair", "duration_seconds"),
        "Repair Wall-clock (s)": phase_metric(phases, "repair", "wall_clock_seconds"),
        "Workflow Duration (s)": val_or_na(wf.get("duration_seconds")),
        "Workflow Wall-clock (s)": val_or_na(wf.get("wall_clock_seconds")),
        "Figma UI Accuracy (%)": val_or_na(data.get("ui_accuracy_percent")),
        "Flow Accuracy (%)": val_or_na(data.get("flow_accuracy_percent")),
        "Workflow Tokens": val_or_na(wf_tokens.get("total_tokens")),
        "Input Tokens": val_or_na(inp),
        "Output Tokens": val_or_na(wf_tokens.get("output_tokens")),
        "Fresh Input": fresh,
        "Cached Input": val_or_na(cached),
        "Reasoning Tokens": val_or_na(wf_tokens.get("reasoning_output_tokens")),
        "Workflow Turns": val_or_na(wf.get("workflow_turn_count")),
        "Tool Calls": val_or_na(wf.get("tool_call_count")),
        "Final Source Hash": extract_final_source_hash(data),
        "Token Provenance": extract_provenance(data),
    }

    return {
        "uc_id": uc_id,
        "run_id": run_id,
        "source_path": path,
        "source_sha256": sha256_file(path),
        "fields": row_map,
        "ordered_values": [row_map[h] for h in HEADERS],
    }, None


def discover_files(ucs: List[str], model: Optional[str], run_json: Optional[str]) -> List[str]:
    if run_json:
        return [run_json]
    paths: List[str] = []
    if len(ucs) == 1 and ucs[0].lower() == "all":
        pattern = "docs/04-experiments/UC-*/canonical-run-*.json"
        paths.extend(sorted(glob.glob(pattern)))
    else:
        for uc in ucs:
            m = re.match(r"^(?:uc-)?(\d+)$", uc.strip(), re.IGNORECASE)
            norm = f"UC-{int(m.group(1)):02d}" if m else uc.upper()
            pattern = f"docs/04-experiments/{norm}/canonical-run-*.json"
            paths.extend(sorted(glob.glob(pattern)))
    if model:
        suffix = f"-{model}.json"
        paths = [p for p in paths if p.endswith(suffix)]
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract finalized canonical run rows for Google Sheets.")
    parser.add_argument("--uc", nargs="+", default=["all"], help="UC ID(s) like uc-01 or 'all'.")
    parser.add_argument("--model", default=None, help="Filter by model suffix, e.g. GPT-6-Luna.")
    parser.add_argument("--run-json", default=None, help="Explicit path to one canonical-run JSON.")
    parser.add_argument("--format", choices=["json", "tsv"], default="json", help="Output format (json or tsv).")
    parser.add_argument("--include-header", action="store_true", help="Include header row in TSV output.")
    parser.add_argument("--output", default=None, help="Optional output path.")
    args = parser.parse_args()

    files = discover_files(args.uc, args.model, args.run_json)
    if not files:
        print(json.dumps({"rows": [], "errors": ["No matching canonical-run JSON files found."]}, indent=2))
        return 1

    rows: List[Dict[str, Any]] = []
    errors: List[str] = []
    for p in files:
        if not os.path.exists(p):
            errors.append(f"{p}: file not found")
            continue
        row, err = extract_row(p)
        if err:
            errors.append(err)
        elif row:
            rows.append(row)

    if args.format == "tsv":
        lines: List[str] = []
        if args.include_header:
            lines.append("\t".join(HEADERS))
        for r in rows:
            cells = [str(v).replace("\t", " ").replace("\r", " ").replace("\n", " ") for v in r["ordered_values"]]
            lines.append("\t".join(cells))
        text = "\n".join(lines)
    else:
        payload = {
            "headers": HEADERS,
            "rows": rows,
            "errors": errors,
        }
        text = json.dumps(payload, indent=2, ensure_ascii=False)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
