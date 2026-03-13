#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "zod"
REPORT_DIR = ROOT / "biome_report"
JSON_REPORT = REPORT_DIR / "biome.json"
SUMMARY_JSON = REPORT_DIR / "lint_summary.json"


def install_tool() -> int:
    return 0


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["pnpm.cmd", "exec", "biome", "lint", ".", "--reporter=json"],
        cwd=str(repo),
        capture_output=True,
        text=True,
    )
    raw = result.stdout.strip() or result.stderr.strip()
    JSON_REPORT.write_text(raw, encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {"raw": raw}
    summary = {
        "returncode": result.returncode,
        "diagnostics": len(data.get("diagnostics", [])) if isinstance(data, dict) else 0,
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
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
    return run_tool(Path(args.repo or DEFAULT_REPO_PATH).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
