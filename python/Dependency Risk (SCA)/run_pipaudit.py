#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "pipaudit"
DEFAULT_REPO_PATH = str(ROOT.parent / "Cyclomatic Complexity" / "github-actions-cicd-example")
DEFAULT_OUTPUT_PATH = str(ROOT / "pipaudit_report" / "pipaudit.json")


def venv_python(path: Path) -> Path:
    if sys.platform.startswith("win"):
        return path / ".venv" / "Scripts" / "python.exe"
    return path / ".venv" / "bin" / "python"


def resolve_python() -> str:
    tool_python = venv_python(TOOL_DIR)
    if tool_python.is_file():
        return str(tool_python)
    return sys.executable


def create_venv() -> str:
    tool_python = venv_python(TOOL_DIR)
    if tool_python.is_file():
        return str(tool_python)

    subprocess.run(
        [sys.executable, "-m", "venv", str(TOOL_DIR / ".venv")],
        check=True,
        cwd=str(ROOT),
    )
    return str(tool_python)


def install_pipaudit() -> int:
    requirements = TOOL_DIR / "requirements.txt"
    if not requirements.is_file():
        raise SystemExit(f"Missing requirements file: {requirements}")

    python = create_venv()
    return subprocess.run(
        [python, "-m", "pip", "install", "-r", str(requirements)],
        cwd=str(ROOT),
        env=build_tool_env(),
    ).returncode


def run_pipaudit(repo: Path, output_path: Path | None, audit_args: list[str]) -> int:
    if not repo.is_dir():
        raise SystemExit(f"Repo path does not exist or is not a directory: {repo}")

    python = resolve_python()
    command = [python, "-m", "pip_audit", *audit_args]
    result = subprocess.run(
        command,
        cwd=str(repo),
        capture_output=True,
        text=True,
        env=build_tool_env(),
    )

    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")

    if output_path is not None and result.stdout:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_text = result.stdout
        if "--format" in audit_args:
            try:
                fmt = audit_args[audit_args.index("--format") + 1]
            except IndexError:
                fmt = None
            if fmt == "json":
                start = output_text.find("{")
                end = output_text.rfind("}")
                if start != -1 and end != -1 and end >= start:
                    output_text = output_text[start : end + 1]
        output_path.write_text(output_text, encoding="utf-8")

    return result.returncode


def build_tool_env() -> dict[str, str]:
    temp_dir = TOOL_DIR / ".tmp"
    temp_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["TMP"] = str(temp_dir)
    env["TEMP"] = str(temp_dir)
    env["TMPDIR"] = str(temp_dir)
    return env


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Install or run pip-audit against a provided repo.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("install", help="Install pip-audit")

    run_parser = subparsers.add_parser("run", help="Run pip-audit")
    run_parser.add_argument("--repo", help="Target repository path")
    run_parser.add_argument("--output", help="Optional file path for captured stdout")
    run_parser.add_argument(
        "audit_args",
        nargs=argparse.REMAINDER,
        help="Arguments passed directly to pip-audit",
    )
    return parser


def normalize_tool_args(args: list[str]) -> list[str]:
    if args and args[0] == "--":
        return args[1:]
    return args


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "install":
        return install_pipaudit()

    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    audit_args = normalize_tool_args(args.audit_args)
    output_path = Path(args.output).resolve() if args.output else None
    return run_pipaudit(repo, output_path, audit_args)


if __name__ == "__main__":
    raise SystemExit(main())
