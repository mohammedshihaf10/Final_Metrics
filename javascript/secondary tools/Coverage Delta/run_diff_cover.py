#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "diff_cover"
DEFAULT_REPO_PATH = ROOT.parent / "validator.js"
REPORT_DIR = ROOT / "coverage_delta_report"
SUMMARY_JSON = REPORT_DIR / "coverage_delta.json"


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


def run_tool(repo: Path) -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    coverage_xml = repo / "coverage" / "cobertura-coverage.xml"
    diff_ref = subprocess.run(["git", "rev-parse", "HEAD~1"], cwd=str(repo), capture_output=True, text=True)
    compare_ref = diff_ref.stdout.strip() if diff_ref.returncode == 0 else "HEAD~1"
    python = create_venv()
    result = subprocess.run(
        [python, "-m", "diff_cover.diff_cover_tool", str(coverage_xml), "--compare-branch", compare_ref],
        cwd=str(repo),
        capture_output=True,
        text=True,
    )
    raw = result.stdout.strip() or result.stderr.strip()
    summary = {
        "compare_ref": compare_ref,
        "returncode": result.returncode,
        "raw_output": raw,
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
