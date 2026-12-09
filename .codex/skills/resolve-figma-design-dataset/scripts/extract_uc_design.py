#!/usr/bin/env python3
"""Extract compact, checksum-verified multi-frame Figma design specs and deduplicated SVGs for a UC."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from resolve import digest, resolve_uc_entry, select_dataset, verify


def _hex_color(color: dict, opacity: float = 1.0) -> str:
    r = round(float(color.get("r", 0)) * 255)
    g = round(float(color.get("g", 0)) * 255)
    b = round(float(color.get("b", 0)) * 255)
    a = float(color.get("a", 1.0)) * float(opacity)
    if a >= 0.999:
        return f"#{r:02X}{g:02X}{b:02X}"
    return f"rgba({r}, {g}, {b}, {round(a, 3)})"


def _format_paints(paints: list | None) -> list[str]:
    result = []
    for paint in (paints if isinstance(paints, list) else []):
        if not isinstance(paint, dict) or paint.get("visible") is False:
            continue
        ptype = paint.get("type")
        opacity = paint.get("opacity", 1.0)
        if ptype == "SOLID" and isinstance(paint.get("color"), dict):
            result.append(_hex_color(paint["color"], opacity))
        elif ptype in {"GRADIENT_LINEAR", "GRADIENT_RADIAL", "GRADIENT_ANGULAR", "GRADIENT_DIAMOND"}:
            stops = []
            for stop in paint.get("gradientStops") or []:
                if isinstance(stop, dict) and isinstance(stop.get("color"), dict):
                    pos = round(float(stop.get("position", 0)) * 100, 1)
                    stops.append(f"{_hex_color(stop['color'], opacity)} {pos}%")
            result.append(f"{ptype}({', '.join(stops)})")
        elif ptype == "IMAGE":
            result.append(f"IMAGE(scaleMode={paint.get('scaleMode', 'FILL')})")
    return result


def _format_effects(effects: list | None) -> list[str]:
    result = []
    for eff in (effects if isinstance(effects, list) else []):
        if not isinstance(eff, dict) or eff.get("visible") is False:
            continue
        etype = eff.get("type", "EFFECT")
        if etype in {"DROP_SHADOW", "INNER_SHADOW"}:
            off = eff.get("offset") or {}
            col = _hex_color(eff["color"]) if isinstance(eff.get("color"), dict) else ""
            result.append(
                f"{etype}({off.get('x', 0)}px {off.get('y', 0)}px {eff.get('radius', 0)}px {eff.get('spread', 0)}px {col})"
            )
        else:
            result.append(f"{etype}(radius={eff.get('radius', 0)})")
    return result


def _format_line_height(lh: dict | None) -> str | None:
    if not isinstance(lh, dict):
        return None
    unit = lh.get("unit")
    if unit == "AUTO":
        return "AUTO"
    val = lh.get("value")
    if val is None:
        return None
    suffix = "px" if unit == "PIXELS" else ("%" if unit == "PERCENT" else str(unit or ""))
    return f"{round(float(val), 2)}{suffix}"


def _compact_node(
    node: dict,
    tokens: dict,
    texts: list[dict],
    depth: int = 0,
) -> dict | None:
    if node.get("visible") is False:
        return None
    ntype = node.get("type")
    out: dict = {
        "id": node.get("id"),
        "type": ntype,
        "name": node.get("name"),
        "box": [
            round(float(node.get("x", 0)), 1),
            round(float(node.get("y", 0)), 1),
            round(float(node.get("width", 0)), 1),
            round(float(node.get("height", 0)), 1),
        ],
    }
    opacity = node.get("opacity", 1)
    if opacity not in (None, 1):
        out["opacity"] = round(float(opacity), 3)

    layout_mode = node.get("layoutMode")
    if layout_mode and layout_mode != "NONE":
        out["layout"] = {
            "mode": layout_mode,
            "primaryAlign": node.get("primaryAxisAlignItems"),
            "counterAlign": node.get("counterAxisAlignItems"),
            "gap": node.get("itemSpacing"),
            "padding": [
                node.get("paddingTop", 0),
                node.get("paddingRight", 0),
                node.get("paddingBottom", 0),
                node.get("paddingLeft", 0),
            ],
        }
        if node.get("layoutWrap") not in (None, "NO_WRAP"):
            out["layout"]["wrap"] = node.get("layoutWrap")

    sizing = {}
    if node.get("layoutSizingHorizontal") not in (None, "FIXED"):
        sizing["h"] = node.get("layoutSizingHorizontal")
    if node.get("layoutSizingVertical") not in (None, "FIXED"):
        sizing["v"] = node.get("layoutSizingVertical")
    if sizing:
        out["sizing"] = sizing

    fills = _format_paints(node.get("fills"))
    if fills:
        out["fills"] = fills
        for f in fills:
            tokens["colors"].add(f)

    strokes = _format_paints(node.get("strokes"))
    if strokes:
        out["strokes"] = {
            "colors": strokes,
            "weight": node.get("strokeWeight"),
            "align": node.get("strokeAlign"),
        }
        for s in strokes:
            tokens["colors"].add(s)

    radii = [
        node.get("topLeftRadius", 0),
        node.get("topRightRadius", 0),
        node.get("bottomRightRadius", 0),
        node.get("bottomLeftRadius", 0),
    ]
    cr = node.get("cornerRadius")
    if isinstance(cr, (int, float)) and cr > 0:
        out["radius"] = round(float(cr), 2)
        tokens["radii"].add(str(out["radius"]))
    elif any(isinstance(r, (int, float)) and r > 0 for r in radii):
        out["radius"] = [round(float(r or 0), 2) for r in radii]
        tokens["radii"].add(str(out["radius"]))

    effects = _format_effects(node.get("effects"))
    if effects:
        out["effects"] = effects
        for e in effects:
            tokens["effects"].add(e)

    if ntype == "TEXT":
        raw_font = node.get("fontName")
        font_name = raw_font if isinstance(raw_font, dict) else {}
        typo = {
            "family": font_name.get("family"),
            "style": font_name.get("style"),
            "size": node.get("fontSize"),
            "weight": node.get("fontWeight"),
            "lineHeight": _format_line_height(node.get("lineHeight")),
            "letterSpacing": _format_line_height(node.get("letterSpacing")),
            "align": node.get("textAlignHorizontal"),
        }
        typo = {k: v for k, v in typo.items() if v is not None}
        out["text"] = node.get("characters", "")
        out["typography"] = typo
        tokens["typography"].add(json.dumps(typo, sort_keys=True))
        texts.append({
            "id": node.get("id"),
            "name": node.get("name"),
            "characters": node.get("characters", ""),
            "fills": fills,
            "typography": typo,
        })

    # Avoid dumping deep internal vector geometry paths; keep container + UI leaf nodes.
    children_out = []
    if ntype not in {"VECTOR", "BOOLEAN_OPERATION"}:
        for child in node.get("children") or []:
            compact = _compact_node(child, tokens, texts, depth + 1)
            if compact is not None:
                children_out.append(compact)
    if children_out:
        out["children"] = children_out
    return out


def extract_uc(
    uc_target: str,
    dataset_version: str,
    include_svg: bool = False,
    node_filter: str | None = None,
) -> dict:
    dataset = select_dataset(dataset_version)
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    checks = verify(dataset)
    integrity_ok = all(item["ok"] for item in checks)
    if not integrity_ok:
        failed = [item["path"] for item in checks if not item["ok"]]
        raise ValueError(f"Figma dataset checksum validation failed for {len(failed)} file(s): {failed[:5]}")

    uc_id, manifest_key, entry = resolve_uc_entry(manifest, uc_target)

    if entry["status"] == "no-design":
        return {
            "uc_id": uc_id,
            "manifest_uc_key": manifest_key,
            "source_uc": entry.get("source_uc"),
            "status": "no-design",
            "dataset_version": manifest["dataset_version"],
            "frames": [],
            "unique_assets": [],
        }

    if entry["status"] != "complete":
        raise ValueError(f"{uc_id} ({manifest_key}) dataset status is {entry['status']}, expected complete")

    node_ids = list(entry.get("required_node_ids") or ([entry["node_id"]] if entry.get("node_id") else []))
    if node_filter:
        normalized_filter = node_filter.replace("-", ":")
        if normalized_filter not in node_ids:
            raise ValueError(f"Node {node_filter} is not in {uc_id} ({manifest_key}) required_node_ids: {node_ids}")
        node_ids = [normalized_filter]
    tokens = {"colors": set(), "radii": set(), "effects": set(), "typography": set()}
    frames = []
    unique_assets: dict[str, dict] = {}

    for nid in node_ids:
        node_info = manifest["nodes"].get(nid)
        if not node_info or not node_info.get("snapshot_dir"):
            raise ValueError(f"Missing snapshot directory for node {nid}")
        snap_dir = (dataset / node_info["snapshot_dir"]).resolve()
        meta = json.loads((snap_dir / "metadata.json").read_text(encoding="utf-8"))
        native_path = snap_dir / "native-design.json"
        native_sha = "sha256:" + digest(native_path)
        native_data = json.loads(native_path.read_text(encoding="utf-8"))
        asset_map = json.loads((snap_dir / "asset-map.json").read_text(encoding="utf-8"))
        assets_by_id = {a["identifier"]: a for a in asset_map.get("assets", []) if a.get("identifier")}

        texts: list[dict] = []
        compact_tree = _compact_node(native_data["tree"], tokens, texts)

        frame_assets = []
        for aid in native_data.get("asset_identifiers") or []:
            asset = assets_by_id.get(aid)
            if not asset:
                raise ValueError(f"Referenced asset {aid} missing in {snap_dir / 'asset-map.json'}")
            rel_local = asset["local_path"]
            resolved_asset = (snap_dir / rel_local).resolve()
            if not resolved_asset.is_relative_to(dataset.resolve()) or not resolved_asset.is_file():
                raise ValueError(f"Missing canonical asset file: {resolved_asset}")
            sha = asset["sha256"]
            frame_assets.append({"identifier": aid, "sha256": sha, "mime_type": asset["mime_type"]})
            bucket = unique_assets.setdefault(sha, {
                "sha256": sha,
                "mime_type": asset["mime_type"],
                "byte_size": asset["byte_size"],
                "dataset_path": resolved_asset.relative_to(dataset).as_posix(),
                "usages": [],
            })
            bucket["usages"].append({"node_id": nid, "identifier": aid})
            if include_svg and asset["mime_type"] == "image/svg+xml" and "svg" not in bucket:
                bucket["svg"] = resolved_asset.read_text(encoding="utf-8").strip()

        frames.append({
            "node_id": nid,
            "frame_name": meta.get("frame_name") or node_info.get("frame_name"),
            "page_id": meta.get("page_id"),
            "dimensions": f"{meta.get('natural_width')}x{meta.get('natural_height')}",
            "native_design_sha256": native_sha,
            "snapshot_dir": node_info["snapshot_dir"],
            "texts": texts,
            "referenced_assets": frame_assets,
            "compact_tree": compact_tree,
        })

    return {
        "uc_id": uc_id,
        "manifest_uc_key": manifest_key,
        "source_uc": entry.get("source_uc"),
        "status": entry["status"],
        "dataset_version": manifest["dataset_version"],
        "platforms": entry.get("platforms", []),
        "excluded_platforms": entry.get("excluded_platforms", []),
        "design_limitations": entry.get("design_limitations", []),
        "design_tokens": {
            "colors": sorted(tokens["colors"]),
            "radii": sorted(tokens["radii"]),
            "effects": sorted(tokens["effects"]),
            "typography": [json.loads(t) for t in sorted(tokens["typography"])],
        },
        "frames": frames,
        "unique_assets": list(unique_assets.values()),
    }


def _render_markdown(payload: dict, mode: str = "full") -> str:
    lines = [
        f"# Figma Extraction Summary: {payload['uc_id']} (`{payload['dataset_version']}`)",
        "",
        f"- Status: `{payload['status']}`",
    ]
    if payload.get("source_uc") or payload.get("manifest_uc_key"):
        lines.append(
            f"- Source UC: `{payload.get('source_uc') or 'N/A'}` "
            f"(dataset manifest key: `{payload.get('manifest_uc_key') or 'N/A'}`)"
        )
    lines.append(f"- Platforms: `{payload.get('platforms')}` (Excluded: `{payload.get('excluded_platforms')}`)")
    if payload.get("design_limitations"):
        lines.append("- Design limitations:")
        for lim in payload["design_limitations"]:
            lines.append(f"  - {lim}")
    if mode != "assets":
        lines += ["", "## Target Frames & Provenance", ""]
        lines.append("| Node ID | Frame Name | Dimensions | Native Design SHA-256 | Referenced Assets |")
        lines.append("|---|---|---|---|---:|")
        for frame in payload["frames"]:
            lines.append(
                f"| `{frame['node_id']}` | {frame['frame_name']} | {frame['dimensions']} | "
                f"`{frame['native_design_sha256']}` | {len(frame['referenced_assets'])} |"
            )
        lines += ["", "## Deduplicated Design Tokens", ""]
        dt = payload["design_tokens"]
        lines.append(f"- Colors ({len(dt['colors'])}): " + ", ".join(f"`{c}`" for c in dt["colors"]))
        lines.append(f"- Radii ({len(dt['radii'])}): " + ", ".join(f"`{r}`" for r in dt["radii"]))
        lines.append(f"- Effects ({len(dt['effects'])}): " + ", ".join(f"`{e}`" for e in dt["effects"]))
        lines.append("- Typography:")
        for t in dt["typography"]:
            lines.append(f"  - `{json.dumps(t, ensure_ascii=False)}`")

        for frame in payload["frames"]:
            lines += [
                "",
                f"## Frame `{frame['node_id']}` - {frame['frame_name']} ({frame['dimensions']})",
                "",
                f"- Native SHA-256: `{frame['native_design_sha256']}`",
                "- Text Copy:",
            ]
            for txt in frame["texts"]:
                lines.append(
                    f"  - `{txt['id']}` ({txt['name']}): {json.dumps(txt['characters'], ensure_ascii=False)} "
                    f"| fills={txt['fills']} | typo={json.dumps(txt['typography'], ensure_ascii=False)}"
                )
            lines.append("- Referenced Asset Hashes:")
            for ref in frame["referenced_assets"]:
                lines.append(f"  - `{ref['identifier']}` -> `{ref['sha256']}` ({ref['mime_type']})")
            if mode == "full":
                lines += [
                    "- Compact Layout Tree:",
                    "```json",
                    json.dumps(frame["compact_tree"], ensure_ascii=False),
                    "```",
                ]

    if mode in {"full", "assets"}:
        assets = payload["unique_assets"]
        total_assets = len(assets)
        asset_slice = payload.get("asset_slice")
        if asset_slice is not None:
            start, end = asset_slice
            assets = assets[start:end]
            header = f"## Deduplicated Native Assets ({start}..{min(end, total_assets)} of {total_assets})"
        else:
            header = f"## Deduplicated Native Assets ({total_assets})"
        lines += ["", header, ""]
        for idx, asset in enumerate(assets, start=asset_slice[0] if asset_slice else 0):
            usages = ", ".join(f"`{u['node_id']}/{u['identifier']}`" for u in asset["usages"])
            lines.append(
                f"### [{idx}] `{asset['sha256']}` ({asset['mime_type']}, {asset['byte_size']}B)"
            )
            lines.append(f"Used in: {usages}")
            if "svg" in asset:
                lines += ["```xml", asset["svg"], "```"]
            else:
                lines.append(
                    "- Raster PNG asset: represent visually with CSS/HTML fallback treatment (no dataset file paths)."
                )
            lines.append("")
    return "\n".join(lines)


def _parse_slice(value: str | None) -> tuple[int, int] | None:
    if not value:
        return None
    parts = value.split(":", 1)
    if len(parts) != 2:
        raise ValueError("--asset-slice must use START:END (e.g. 0:9)")
    start = int(parts[0]) if parts[0].strip() else 0
    end = int(parts[1]) if parts[1].strip() else 10**9
    if start < 0 or end < start:
        raise ValueError("--asset-slice requires 0 <= START <= END")
    return start, end


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="UC ID or UC file path")
    parser.add_argument("--dataset-version", required=True, help="Exact immutable Figma dataset version")
    parser.add_argument("--node", help="Extract full compact tree for one specific node ID")
    parser.add_argument("--summary-only", action="store_true",
                        help="Emit provenance, tokens, text copy, and asset hash map without per-node trees")
    parser.add_argument("--assets-only", action="store_true",
                        help="Emit deduplicated inline SVG assets and raster asset summaries")
    parser.add_argument("--asset-slice", help="Optional START:END slice of deduplicated assets (e.g. 0:9)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--include-svg", action="store_true", help="Include deduplicated inline SVG markup")
    args = parser.parse_args()
    include_svg = args.include_svg or args.assets_only
    mode = "assets" if args.assets_only else ("summary" if args.summary_only else "full")
    try:
        asset_slice = _parse_slice(args.asset_slice)
        payload = extract_uc(
            args.target,
            args.dataset_version,
            include_svg=include_svg,
            node_filter=args.node,
        )
        if asset_slice is not None:
            payload["asset_slice"] = asset_slice
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        raise SystemExit(f"figma extraction error: {exc}")
    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_render_markdown(payload, mode=mode))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
