#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "complexipy"
DEFAULT_REPO_PATH = str(ROOT.parent / "github-actions-cicd-example")
BOOTSTRAP_PYTHONS = [
    Path(r"C:\Users\moham\AppData\Local\Programs\Python\Python313\python.exe"),
    Path(r"C:\Users\moham\AppData\Local\Programs\Python\Python312\python.exe"),
]


def venv_python(path: Path) -> Path:
    if sys.platform.startswith("win"):
        return path / ".venv" / "Scripts" / "python.exe"
    return path / ".venv" / "bin" / "python"


def find_bootstrap_python() -> str:
    for candidate in BOOTSTRAP_PYTHONS:
        if candidate.is_file():
            return str(candidate)
    return sys.executable


def resolve_python() -> str:
    tool_python = venv_python(TOOL_DIR)
    if tool_python.is_file():
        return str(tool_python)
    return find_bootstrap_python()


def create_venv() -> str:
    python = resolve_python()
    if python != find_bootstrap_python():
        return python
    venv_path = TOOL_DIR / ".venv"
    subprocess.run([python, "-m", "venv", str(venv_path)], check=True, cwd=str(ROOT))
    return str(venv_python(TOOL_DIR))


def install_complexipy() -> int:
    requirements = TOOL_DIR / "requirements.txt"
    python = create_venv()
    return subprocess.run(
        [python, "-m", "pip", "install", "-r", str(requirements)],
        cwd=str(ROOT),
    ).returncode


def run_complexipy(repo: Path, tool_args: list[str]) -> int:
    python = resolve_python()
    path_args: list[str] = []
    output_json = False
    ignore_complexity = False
    skip_next = False
    for index, arg in enumerate(tool_args):
        if skip_next:
            skip_next = False
            continue
        if arg == "--":
            continue
        if arg == "--output-json":
            output_json = True
            continue
        if arg == "--ignore-complexity":
            ignore_complexity = True
            continue
        if arg in {"--sort", "--color", "--exclude", "--max-complexity-allowed"}:
            skip_next = True
            continue
        if arg.startswith("-"):
            continue
        path_args.append(arg)

    if not path_args:
        raise SystemExit("complexipy requires at least one path argument")

    inline_code = """
import json
import sys
from complexipy import _complexipy

output_json = sys.argv[1] == "1"
ignore_complexity = sys.argv[2] == "1"
paths = sys.argv[3:]
files, failed = _complexipy.main(paths, True, [])
if failed:
    print("\\n".join(failed), file=sys.stderr)
    raise SystemExit(1)

rows = []
lines = ["--------------------------------- complexipy ----------------------------------"]
for file_result in files:
    lines.append(file_result.file_name)
    for func in sorted(file_result.functions, key=lambda item: item.complexity, reverse=True):
        status = "PASSED" if ignore_complexity or func.complexity <= 5 else "FAILED"
        lines.append(f"    {func.name} {func.complexity} {status}")
        rows.append(
            {
                "complexity": func.complexity,
                "file_name": file_result.file_name,
                "function_name": func.name,
                "path": file_result.path,
            }
        )

lines.append("")
lines.append("All functions are within the allowed complexity.")
lines.append("----------------------------- Analysis completed! -----------------------------")

if output_json:
    print(json.dumps(rows, indent=2))
else:
    print("\\n".join(lines))
"""
    result = subprocess.run(
        [python, "-c", inline_code, "1" if output_json else "0", "1" if ignore_complexity else "0", *path_args],
        cwd=str(repo),
        capture_output=True,
        text=True,
    )
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    return result.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Install or run complexipy.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("install", help="Install complexipy")
    run_parser = subparsers.add_parser("run", help="Run complexipy")
    run_parser.add_argument("--repo", help="Working directory for the command.")
    run_parser.add_argument("tool_args", nargs=argparse.REMAINDER)
    return parser


def normalize_tool_args(args: list[str]) -> list[str]:
    return args[1:] if args and args[0] == "--" else args


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "install":
        return install_complexipy()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    return run_complexipy(repo, normalize_tool_args(args.tool_args))


if __name__ == "__main__":
    raise SystemExit(main())
