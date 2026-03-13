#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "zod"
REPORT_DIR = ROOT / "pnpm_audit_report"
AUDIT_JSON = REPORT_DIR / "pnpm_audit.json"
TREE_JSON = REPORT_DIR / "pnpm_list.json"
SUMMARY_JSON = REPORT_DIR / "dependency_risk.json"


def install_tool() -> int:
    return 0


def decode_output(result: subprocess.CompletedProcess[bytes]) -> str:
    stdout = result.stdout.decode("utf-8", errors="replace") if result.stdout else ""
    stderr = result.stderr.decode("utf-8", errors="replace") if result.stderr else ""
    return stdout.strip() or stderr.strip()


def run_json_command(command: list[str], cwd: Path, output_file: Path) -> tuple[int, object]:
    result = subprocess.run(command, cwd=str(cwd), capture_output=True)
    raw = decode_output(result)
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        parsed = {"raw": raw}
    output_file.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
    return result.returncode, parsed


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    tree_rc, tree = run_json_command(["pnpm.cmd", "list", "--json", "--depth", "10"], repo, TREE_JSON)
    audit_rc, audit = run_json_command(["pnpm.cmd", "audit", "--json"], repo, AUDIT_JSON)
    vulnerabilities = {}
    if isinstance(audit, dict):
        vulnerabilities = audit.get("metadata", {}).get("vulnerabilities", {}) or {}
    top_level = 0
    transitive = 0
    if isinstance(tree, list) and tree:
        root = tree[0]
        top_nodes = {}
        if isinstance(root, dict):
            for field in ("dependencies", "devDependencies"):
                values = root.get(field, {}) or {}
                if isinstance(values, dict):
                    top_nodes.update(values)
        top_level = len(top_nodes)

        def nested_children(item: object) -> dict:
            if not isinstance(item, dict):
                return {}
            combined = {}
            for field in ("dependencies", "devDependencies"):
                values = item.get(field, {}) or {}
                if isinstance(values, dict):
                    combined.update(values)
            return combined

        def count_nested(items: dict) -> int:
            total = 0
            for item in items.values():
                nested = nested_children(item)
                total += len(nested)
                total += count_nested(nested)
            return total

        transitive = count_nested(top_nodes)
    summary = {
        "audit_returncode": audit_rc,
        "tree_returncode": tree_rc,
        "top_level_dependencies": top_level,
        "transitive_dependencies": transitive,
        "vulnerability_summary": vulnerabilities,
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
