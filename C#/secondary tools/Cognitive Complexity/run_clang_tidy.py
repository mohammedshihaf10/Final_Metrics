#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
TEXT_OUTPUT = ROOT / "clang_tidy_report" / "cognitive_complexity.txt"
JSON_OUTPUT = ROOT / "clang_tidy_report" / "cognitive_complexity.json"
sys.path.insert(0, str(ROOT.parent))

from _csharp_source_analysis import compute_cognitive_complexity, extract_methods  # noqa: E402


def install_tool() -> int:
    return 0


def run_tool(repo: Path) -> int:
    methods = extract_methods(repo)
    ranked = sorted(
        (
            {
                "file": str(method.file_path.relative_to(repo)),
                "function": method.name,
                "start_line": method.start_line,
                "end_line": method.end_line,
                "cognitive_complexity": compute_cognitive_complexity(method),
            }
            for method in methods
        ),
        key=lambda item: item["cognitive_complexity"],
        reverse=True,
    )
    TEXT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(
        f"{item['file']}:{item['start_line']} {item['function']} cognitive-complexity={item['cognitive_complexity']}"
        for item in ranked[:50]
    )
    payload = {
        "method_count": len(ranked),
        "max_cognitive_complexity": ranked[0]["cognitive_complexity"] if ranked else 0,
        "top_methods": ranked[:20],
    }
    TEXT_OUTPUT.write_text(text + ("\n" if text else ""), encoding="utf-8")
    JSON_OUTPUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(text)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    return run_tool(repo)


if __name__ == "__main__":
    raise SystemExit(main())
