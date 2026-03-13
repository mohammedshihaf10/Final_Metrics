#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"


def install_tool() -> int:
    return 0


def run_tool(repo: Path) -> int:
    env_prefix = "$env:HOME='{}'; $env:USERPROFILE='{}'; ".format(repo, repo)
    commands = [
        "npm.cmd run build:node",
        "npm.cmd run build:es",
        "npm.cmd run build:browser",
        "npx.cmd nyc --reporter=cobertura --reporter=json-summary --reporter=text-summary mocha --require @babel/register --reporter dot --recursive",
    ]
    for command in commands:
        result = subprocess.run(["powershell", "-Command", env_prefix + command], cwd=str(repo))
        if result.returncode != 0:
            return result.returncode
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
