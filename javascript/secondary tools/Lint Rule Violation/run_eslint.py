#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"
REPORT_DIR = ROOT / "eslint_report"
JSON_REPORT = REPORT_DIR / "eslint.json"


def install_tool() -> int:
    return 0


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "npx.cmd",
        "eslint",
        "src",
        "test",
        "-f",
        "json",
        "-o",
        str(JSON_REPORT),
    ]
    result = subprocess.run(cmd, cwd=str(repo))
    if JSON_REPORT.is_file():
        data = json.loads(JSON_REPORT.read_text(encoding="utf-8"))
        summary = {
            "files": len(data),
            "messages": sum(len(item.get("messages", [])) for item in data),
        }
        print(json.dumps(summary, indent=2))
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
