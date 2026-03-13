#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "security-eslint"
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"
REPORT_DIR = ROOT / "security_report"
JSON_REPORT = REPORT_DIR / "security-eslint.json"
SUMMARY_JSON = REPORT_DIR / "security_summary.json"


def install_tool() -> int:
    return subprocess.run(["npm.cmd", "install"], cwd=str(TOOL_DIR)).returncode


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "npx.cmd",
        "--prefix",
        str(TOOL_DIR),
        "eslint",
        "src",
        "--ext",
        ".js",
        "-c",
        str(TOOL_DIR / ".eslintrc.cjs"),
        "-f",
        "json",
        "-o",
        str(JSON_REPORT),
    ]
    result = subprocess.run(cmd, cwd=str(repo))
    if JSON_REPORT.is_file():
        data = json.loads(JSON_REPORT.read_text(encoding="utf-8"))
        diagnostics: list[dict[str, object]] = []
        for item in data:
            for message in item.get("messages", []):
                diagnostics.append(
                    {
                        "file": item.get("filePath"),
                        "line": message.get("line"),
                        "column": message.get("column"),
                        "ruleId": message.get("ruleId"),
                        "severity": message.get("severity"),
                        "message": message.get("message"),
                    }
                )
        summary = {
            "files": len(data),
            "diagnostics": len(diagnostics),
            "rule_counts": {},
            "top_diagnostics": diagnostics[:20],
        }
        for diag in diagnostics:
            rule_id = str(diag.get("ruleId"))
            summary["rule_counts"][rule_id] = summary["rule_counts"].get(rule_id, 0) + 1
        SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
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
