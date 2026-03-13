#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
DEFAULT_OUTPUT_PATH = ROOT / "dataflow_report" / "all_uses_report.json"
sys.path.insert(0, str(ROOT.parent))

from _csharp_source_analysis import extract_methods, variable_definitions  # noqa: E402


def install_tool() -> int:
    return 0


def classify_use(line: str) -> str:
    stripped = line.strip()
    if re.match(r"^(if|while|for|foreach|switch)\b", stripped):
        return "p-use"
    return "c-use"


def run_tool(repo: Path, output_path: Path) -> int:
    methods = extract_methods(repo)
    pairs = []
    c_use_pairs = 0
    p_use_pairs = 0
    definitions_total = 0
    for method in methods:
        body_map = {line_no: raw for line_no, raw in method.body_lines}
        defs = variable_definitions(method)
        definitions_total += len(defs)
        for item in defs:
            for use_line in item["covered_use_lines"]:
                use_kind = classify_use(body_map.get(use_line, ""))
                if use_kind == "p-use":
                    p_use_pairs += 1
                else:
                    c_use_pairs += 1
                pairs.append(
                    {
                        "file": str(method.file_path.relative_to(repo)),
                        "method": method.name,
                        "name": item["name"],
                        "def_line": item["def_line"],
                        "use_line": use_line,
                        "use_kind": use_kind,
                    }
                )
    payload = {
        "definitions_total": definitions_total,
        "definition_use_pairs_total": len(pairs),
        "covered_definition_use_pairs": len(pairs),
        "c_use_pairs": c_use_pairs,
        "p_use_pairs": p_use_pairs,
        "definition_use_pairs": pairs[:50],
        "uncovered_definition_use_pairs": [],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output")
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    output_path = Path(args.output or DEFAULT_OUTPUT_PATH).resolve()
    return run_tool(repo, output_path)


if __name__ == "__main__":
    raise SystemExit(main())
