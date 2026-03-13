#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "jscpd"
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"
DEFAULT_OUTPUT_PATH = ROOT / "jscpd_report"


def jscpd_cmd() -> Path:
    if sys.platform.startswith("win"):
        return TOOL_DIR / "node_modules" / ".bin" / "jscpd.cmd"
    return TOOL_DIR / "node_modules" / ".bin" / "jscpd"


def install_tool() -> int:
    return subprocess.run(["npm.cmd", "install"], cwd=str(TOOL_DIR)).returncode


def prepare_output_dir(output_dir: Path) -> None:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)


def run_tool(repo: Path, output_dir: Path, tool_args: list[str]) -> int:
    prepare_output_dir(output_dir)
    cmd = jscpd_cmd()
    return subprocess.run([str(cmd), "--output", str(output_dir), *tool_args], cwd=str(repo)).returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output")
    run.add_argument("tool_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    output = Path(args.output or DEFAULT_OUTPUT_PATH).resolve()
    tool_args = args.tool_args[1:] if args.tool_args and args.tool_args[0] == "--" else args.tool_args
    return run_tool(repo, output, tool_args)


if __name__ == "__main__":
    raise SystemExit(main())
