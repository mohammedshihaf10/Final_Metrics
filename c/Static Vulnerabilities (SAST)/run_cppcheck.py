#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = str(ROOT.parent / "cJSON")
REPORT_DIR = ROOT / "cppcheck_report"


def install_tool() -> int:
    return 0


def run_tool(repo: Path, tool_args: list[str]) -> int:
    bash = r"C:\msys64\usr\bin\bash.exe"
    repo_unix = f"/d/Projects/sample\\ repo/c/{repo.name}"
    REPORT_DIR.mkdir(exist_ok=True)
    report_file = REPORT_DIR / "cppcheck_sast.xml"
    args = " ".join(tool_args) if tool_args else "--enable=warning,style,performance,portability,information --inconclusive --xml --xml-version=2 -ibuild -ibuild-coverage -ibuild-branch -itests/unity -ifuzzing cJSON.c cJSON_Utils.c test.c tests 2> cppcheck_sast.xml"
    cmd = f"export PATH=/mingw64/bin:$PATH; cd {repo_unix} && cppcheck {args}"
    result = subprocess.run([bash, "-lc", cmd], cwd=str(ROOT)).returncode
    repo_report = repo / "cppcheck_sast.xml"
    if repo_report.exists():
        report_file.write_bytes(repo_report.read_bytes())
        repo_report.unlink()
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("tool_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    tool_args = args.tool_args[1:] if args.tool_args and args.tool_args[0] == "--" else args.tool_args
    return run_tool(repo, tool_args)


if __name__ == "__main__":
    raise SystemExit(main())
