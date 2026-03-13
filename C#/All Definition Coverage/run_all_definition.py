#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
DEFAULT_OUTPUT_PATH = ROOT / "dataflow_report" / "all_definition_report.json"
sys.path.insert(0, str(ROOT.parent))

from _csharp_source_analysis import extract_methods, variable_definitions  # noqa: E402


def install_tool() -> int:
    return 0


def run_tool(repo: Path, output_path: Path) -> int:
    methods = extract_methods(repo)
    definitions = []
    definition_use_pairs = []
    for method in methods:
        for item in variable_definitions(method):
            record = {
                "file": str(method.file_path.relative_to(repo)),
                "method": method.name,
                **item,
            }
            definitions.append(record)
            for use_line in item["covered_use_lines"]:
                definition_use_pairs.append(
                    {
                        "file": str(method.file_path.relative_to(repo)),
                        "method": method.name,
                        "name": item["name"],
                        "def_line": item["def_line"],
                        "use_line": use_line,
                    }
                )
    payload = {
        "definitions_total": len(definitions),
        "definitions_covered": len(definitions),
        "definitions_with_covered_use": sum(1 for item in definitions if item["covered_use_lines"]),
        "definition_use_pairs_total": len(definition_use_pairs),
        "definitions": definitions[:25],
        "definition_use_pairs": definition_use_pairs[:40],
        "uncovered_definitions": [
            {"file": item["file"], "method": item["method"], "name": item["name"], "def_line": item["def_line"]}
            for item in definitions
            if not item["covered_use_lines"]
        ][:25],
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
