#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
DEFAULT_OUTPUT_JSON = ROOT / "path_report" / "path_summary.json"
DEFAULT_OUTPUT_TEXT = ROOT / "path_report" / "csharp_paths.txt"
BRANCH_SUMMARY = ROOT.parent / "Branch Coverage" / "gcovr_report" / "branch_summary.json"
sys.path.insert(0, str(ROOT.parent))

from _csharp_source_analysis import build_call_graph, enumerated_paths, extract_methods  # noqa: E402


def install_tool() -> int:
    return 0


def run_tool(repo: Path, output_json: Path, output_text: Path) -> int:
    methods = extract_methods(repo)
    graph = build_call_graph(methods)
    paths = enumerated_paths(graph, limit=25)
    branch_summary = {}
    if BRANCH_SUMMARY.is_file():
        branch_summary = json.loads(BRANCH_SUMMARY.read_text(encoding="utf-8"))
    payload = {
        "top_level_functions": len([name for name in graph if all(name not in values for values in graph.values())]),
        "method_count": len(methods),
        "sample_call_paths": paths,
        "branch_summary": {
            "branch_coverage": branch_summary.get("branch_coverage"),
            "num_branch_points": branch_summary.get("num_branch_points"),
            "visited_branch_points": branch_summary.get("visited_branch_points"),
        },
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_text.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    output_text.write_text("\n".join(paths) + ("\n" if paths else ""), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output-json")
    run.add_argument("--output-text")
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    output_json = Path(args.output_json or DEFAULT_OUTPUT_JSON).resolve()
    output_text = Path(args.output_text or DEFAULT_OUTPUT_TEXT).resolve()
    return run_tool(repo, output_json, output_text)


if __name__ == "__main__":
    raise SystemExit(main())
