#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
DEFAULT_OUTPUT_PATH = ROOT / "cvebin_report" / "dependency_risk.json"
DEFAULT_PROJECT = DEFAULT_REPO_PATH / "test" / "GuardClauses.UnitTests" / "GuardClauses.UnitTests.csproj"


def install_tool() -> int:
    return 0


def run_command(args: list[str]) -> dict[str, object]:
    result = subprocess.run(args, capture_output=True, text=True)
    return {
        "command": args,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def run_tool(repo: Path, output_path: Path) -> int:
    project = repo / "test" / "GuardClauses.UnitTests" / "GuardClauses.UnitTests.csproj"
    package_list = run_command(["dotnet", "list", str(project), "package", "--include-transitive", "--format", "json"])
    outdated = run_command(["dotnet", "list", str(project), "package", "--outdated", "--include-transitive", "--format", "json"])
    vulnerable = run_command(["dotnet", "list", str(project), "package", "--vulnerable", "--include-transitive", "--format", "json"])

    payload = {
        "project": str(project),
        "package_list": json.loads(package_list["stdout"]) if package_list["returncode"] == 0 and package_list["stdout"].strip() else None,
        "outdated": {
            "returncode": outdated["returncode"],
            "stdout": outdated["stdout"],
            "stderr": outdated["stderr"],
        },
        "vulnerable": {
            "returncode": vulnerable["returncode"],
            "stdout": vulnerable["stdout"],
            "stderr": vulnerable["stderr"],
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output")
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    output_path = Path(args.output or DEFAULT_OUTPUT_PATH).resolve()
    return run_tool(repo, output_path)


if __name__ == "__main__":
    raise SystemExit(main())
