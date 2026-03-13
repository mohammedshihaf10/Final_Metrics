#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "lizard"
DEFAULT_REPO_PATH = ROOT.parent / "tinyxml2"
REPORT_DIR = ROOT / "lizard_report"


def venv_python(path: Path) -> Path:
    if sys.platform.startswith("win"):
        return path / ".venv" / "Scripts" / "python.exe"
    return path / ".venv" / "bin" / "python"


def create_venv() -> str:
    python = venv_python(TOOL_DIR)
    if python.is_file():
        return str(python)
    subprocess.run([sys.executable, "-m", "venv", str(TOOL_DIR / ".venv")], check=True, cwd=str(ROOT))
    return str(python)


def ensure_pip(python: str) -> None:
    check = subprocess.run([python, "-m", "pip", "--version"], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode == 0:
        return
    subprocess.run([python, "-m", "ensurepip", "--upgrade"], check=True, cwd=str(ROOT))


def install_tool() -> int:
    python = create_venv()
    ensure_pip(python)
    return subprocess.run([python, "-m", "pip", "install", "-r", str(TOOL_DIR / "requirements.txt")], cwd=str(ROOT)).returncode


def run_tool(repo: Path, tool_args: list[str]) -> int:
    python = create_venv()
    ensure_pip(python)
    args = tool_args or ["tinyxml2.cpp", "tinyxml2.h", "xmltest.cpp"]
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "lizard.txt"
    result = subprocess.run([python, "-m", "lizard", *args], cwd=str(repo), capture_output=True, text=True)
    report_path.write_text(result.stdout, encoding="utf-8")
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    return result.returncode


def normalize_tool_args(args: list[str]) -> list[str]:
    return args[1:] if args and args[0] == "--" else args


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("tool_args", nargs=argparse.REMAINDER)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    return run_tool(repo, normalize_tool_args(args.tool_args))


if __name__ == "__main__":
    raise SystemExit(main())
