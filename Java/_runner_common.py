from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def load_tool_config(tool_name: str) -> dict:
    return json.loads((ROOT / "tools" / tool_name / "tool.json").read_text(encoding="utf-8"))


def tool_dir(tool_name: str) -> Path:
    return ROOT / "tools" / tool_name


def venv_python(tool_name: str) -> Path:
    suffix = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    return tool_dir(tool_name) / ".venv" / suffix


def create_venv(tool_name: str) -> Path:
    python_path = venv_python(tool_name)
    if python_path.exists():
        return python_path
    subprocess.run([sys.executable, "-m", "venv", str(tool_dir(tool_name) / ".venv")], check=True)
    return python_path


def install_python_tool(tool_name: str) -> Path:
    python_path = create_venv(tool_name)
    requirements = tool_dir(tool_name) / "requirements.txt"
    if requirements.exists() and requirements.read_text(encoding="utf-8").strip():
        subprocess.run([str(python_path), "-m", "pip", "install", "--upgrade", "pip"], check=True)
        subprocess.run([str(python_path), "-m", "pip", "install", "-r", str(requirements)], check=True)
    return python_path


def ensure_download(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return destination
    print(f"Downloading {url} -> {destination}")
    urllib.request.urlretrieve(url, destination)
    return destination


def ensure_command(command: str) -> None:
    if shutil.which(command):
        return
    raise SystemExit(f"Required command not found on PATH: {command}")


def resolve_repo(repo: str) -> Path:
    path = Path(repo)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def run_command(args: list[str], cwd: Path | None = None) -> int:
    print("Running:", " ".join(args))
    return subprocess.run(args, cwd=str(cwd) if cwd else None, check=False).returncode


def parse_known_runner_args(description: str) -> tuple[argparse.ArgumentParser, argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(description=description)
    subparsers = parser.add_subparsers(dest="command", required=True)

    install_parser = subparsers.add_parser("install")
    install_parser.set_defaults(command="install")

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--repo", required=True)
    run_parser.add_argument("tool_args", nargs=argparse.REMAINDER)
    run_parser.set_defaults(command="run")

    args = parser.parse_args()
    tool_args = getattr(args, "tool_args", [])
    if tool_args and tool_args[0] == "--":
        tool_args = tool_args[1:]
    return parser, args, tool_args
