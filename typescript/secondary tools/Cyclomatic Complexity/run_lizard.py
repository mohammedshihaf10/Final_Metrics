#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "lizard"
DEFAULT_REPO_PATH = ROOT.parent / "zod"
DEFAULT_REPORT_PATH = ROOT / "lizard_report.txt"
DEFAULT_TARGETS = ["packages/zod/src"]


def venv_python(path: Path) -> Path:
    if sys.platform.startswith("win"):
        return path / ".venv" / "Scripts" / "python.exe"
    return path / ".venv" / "bin" / "python"


def create_venv() -> str:
    tool_python = venv_python(TOOL_DIR)
    if tool_python.is_file():
        return str(tool_python)
    subprocess.run([sys.executable, "-m", "venv", str(TOOL_DIR / ".venv")], check=True, cwd=str(ROOT))
    return str(tool_python)


def install_tool() -> int:
    python = create_venv()
    return subprocess.run([python, "-m", "pip", "install", "-r", str(TOOL_DIR / "requirements.txt")], cwd=str(ROOT)).returncode


def run_tool(repo: Path, extra_args: list[str], report: Path | None = None) -> int:
    python = create_venv()
    cmd = [python, "-m", "lizard", *extra_args]
    result = subprocess.run(cmd, cwd=str(repo), capture_output=True, text=True)
    output = (result.stdout or "") + (result.stderr or "")
    if report:
      report.write_text(output, encoding="utf-8")
    print(output)
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--report")
    run.add_argument("lizard_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    report = Path(args.report).resolve() if args.report else DEFAULT_REPORT_PATH.resolve()
    extra_args = args.lizard_args or ["-l", "typescript", *DEFAULT_TARGETS]
    return run_tool(repo, extra_args, report)


if __name__ == "__main__":
    raise SystemExit(main())
