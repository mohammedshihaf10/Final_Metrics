#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
REPORT_DIR = ROOT / "dotnet_format_report"
SUMMARY = REPORT_DIR / "sast_summary.json"
LOG_FILE = REPORT_DIR / "dotnet_format_security.log"
SOLUTION = Path("GuardClauses.sln")
SECURITY_DIAGNOSTICS = [
    "CA2100",
    "CA3001",
    "CA3002",
    "CA3003",
    "CA3004",
    "CA3005",
    "CA3006",
    "CA3007",
    "CA3008",
    "CA3009",
    "CA3010",
    "CA3011",
    "CA3012",
    "CA3061",
    "CA3075",
    "CA5350",
    "CA5351",
    "CA5358",
    "CA5364",
    "CA5368",
    "CA5369",
    "CA5379",
    "CA5380",
    "CA5381",
    "CA5386",
]
sys.path.insert(0, str(ROOT.parent))

from _native_dotnet_format import run_analyzers, summarize_report  # noqa: E402


def install_tool() -> int:
    return 0


def run_tool(repo: Path) -> int:
    code, report_json = run_analyzers(
        repo / SOLUTION,
        REPORT_DIR,
        LOG_FILE,
        diagnostics=SECURITY_DIAGNOSTICS,
    )
    summary = summarize_report(report_json)
    summary["exit_code"] = code
    summary["report_json"] = str(report_json)
    summary["log_file"] = str(LOG_FILE)
    summary["requested_diagnostics"] = SECURITY_DIAGNOSTICS
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(SUMMARY.read_text(encoding="utf-8"))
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
