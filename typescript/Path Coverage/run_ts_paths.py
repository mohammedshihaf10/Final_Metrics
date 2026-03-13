#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "ts_paths"
DEFAULT_REPO_PATH = ROOT.parent / "zod"
REPORT_DIR = ROOT / "path_report"
SUMMARY_JSON = REPORT_DIR / "path_summary.json"
TEXT_REPORT = REPORT_DIR / "ts_paths.txt"


def install_tool() -> int:
    return subprocess.run(["npm.cmd", "install"], cwd=str(TOOL_DIR)).returncode


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["node", str(TOOL_DIR / "analyze_paths.js"), str(repo / "packages" / "zod" / "src"), str(SUMMARY_JSON)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    TEXT_REPORT.write_text((result.stdout or "") + (result.stderr or ""), encoding="utf-8")
    print(result.stdout)
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    return run_tool(Path(args.repo or DEFAULT_REPO_PATH).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
