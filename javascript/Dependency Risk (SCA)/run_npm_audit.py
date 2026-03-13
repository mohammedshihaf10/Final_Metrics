#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"
REPORT_DIR = ROOT / "npm_audit_report"
AUDIT_JSON = REPORT_DIR / "npm_audit.json"
TREE_JSON = REPORT_DIR / "npm_ls.json"
SUMMARY_JSON = REPORT_DIR / "dependency_risk.json"


def install_tool() -> int:
    return 0


def run_json_command(command: list[str], cwd: Path, output_file: Path) -> tuple[int, object]:
    result = subprocess.run(command, cwd=str(cwd), capture_output=True, text=True)
    raw = result.stdout.strip() or result.stderr.strip()
    parsed: object
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        parsed = {"raw": raw}
    output_file.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
    return result.returncode, parsed


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    tree_rc, tree = run_json_command(["npm.cmd", "ls", "--all", "--json"], repo, TREE_JSON)
    audit_rc, audit = run_json_command(["npm.cmd", "audit", "--json"], repo, AUDIT_JSON)

    vulnerabilities = 0
    vuln_meta = {}
    if isinstance(audit, dict):
        vuln_meta = audit.get("metadata", {}).get("vulnerabilities", {})
        if isinstance(vuln_meta, dict):
            vulnerabilities = sum(int(v) for v in vuln_meta.values() if isinstance(v, int))

    transitive = 0
    top_level = 0
    if isinstance(tree, dict):
        deps = tree.get("dependencies", {})
        if isinstance(deps, dict):
            top_level = len(deps)

            def count_nested(items: dict) -> int:
                total = 0
                for item in items.values():
                    nested = item.get("dependencies", {}) if isinstance(item, dict) else {}
                    if isinstance(nested, dict):
                        total += len(nested)
                        total += count_nested(nested)
                return total

            transitive = count_nested(deps)

    summary = {
        "audit_returncode": audit_rc,
        "tree_returncode": tree_rc,
        "top_level_dependencies": top_level,
        "transitive_dependencies": transitive,
        "vulnerability_summary": vuln_meta,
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
