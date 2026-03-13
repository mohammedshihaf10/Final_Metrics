#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "jscpd"
DEFAULT_REPO_PATH = ROOT.parent / "zod"
REPORT_DIR = ROOT / "jscpd_report"
CONSOLE_REPORT = ROOT / "jscpd_console.txt"


def install_tool() -> int:
    return subprocess.run(["npm.cmd", "install"], cwd=str(TOOL_DIR)).returncode


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "npx.cmd",
        "--prefix",
        str(TOOL_DIR),
        "jscpd",
        "--pattern",
        "packages/**/*.ts",
        "--reporters",
        "json",
        "--output",
        str(REPORT_DIR),
        str(repo),
    ]
    result = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    CONSOLE_REPORT.write_text((result.stdout or "") + (result.stderr or ""), encoding="utf-8")
    print((result.stdout or "") + (result.stderr or ""))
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
