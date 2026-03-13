#!/usr/bin/env python3
from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "semgrep"
DEFAULT_REPO_PATH = str((ROOT.parent / "github-actions-cicd-example").resolve())
DEFAULT_OUTPUT_PATH = str(ROOT / "semgrep_report.json")
LOCAL_RULES_PATH = TOOL_DIR / "local_rules.yml"
def venv_python(path: Path) -> Path:
    return path / ".venv" / ("Scripts" if sys.platform.startswith("win") else "bin") / ("python.exe" if sys.platform.startswith("win") else "python")
def resolve_python() -> str:
    p = venv_python(TOOL_DIR)
    return str(p) if p.is_file() else sys.executable
def create_venv() -> str:
    p = venv_python(TOOL_DIR)
    if p.is_file():
        return str(p)
    subprocess.run([sys.executable, "-m", "venv", str(TOOL_DIR / ".venv")], check=True, cwd=str(ROOT))
    return str(p)
def install_tool() -> int:
    return subprocess.run([create_venv(), "-m", "pip", "install", "-r", str(TOOL_DIR / "requirements.txt")], cwd=str(ROOT)).returncode
def normalize(args: list[str]) -> list[str]:
    return args[1:] if args and args[0] == "--" else args
def replace_auto_config(args: list[str]) -> list[str]:
    updated = list(args)
    for i, value in enumerate(updated[:-1]):
        if value == "--config" and updated[i + 1] == "auto":
            updated[i + 1] = str(LOCAL_RULES_PATH)
            break
    return updated
def run_tool(repo: Path, output_path: Path | None, tool_args: list[str]) -> int:
    if not repo.is_dir():
        raise SystemExit(f"Repo path does not exist or is not a directory: {repo}")
    python_path = Path(resolve_python())
    pysemgrep_exe = python_path.parent / ("pysemgrep.exe" if sys.platform.startswith("win") else "pysemgrep")
    semgrep_exe = python_path.parent / ("semgrep.exe" if sys.platform.startswith("win") else "semgrep")
    normalized_args = replace_auto_config(tool_args)
    extra_args = ["--metrics", "off", "--disable-version-check"]
    if normalized_args and normalized_args[0] == "scan":
        ordered_args = ["scan", *extra_args, *normalized_args[1:]]
    else:
        ordered_args = [*extra_args, *normalized_args]
    if pysemgrep_exe.is_file():
        cmd = [str(pysemgrep_exe), *ordered_args]
    elif semgrep_exe.is_file():
        cmd = [str(semgrep_exe), *ordered_args]
    else:
        cmd = [str(python_path), "-m", "semgrep", *ordered_args]
    env = dict(__import__("os").environ)
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("SEMGREP_SEND_METRICS", "off")
    result = subprocess.run(
        cmd,
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if output_path is not None and result.stdout:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(result.stdout, encoding="utf-8")
    return result.returncode
def main() -> int:
    ap = argparse.ArgumentParser(description="Install or run semgrep against a provided repo.")
    sp = ap.add_subparsers(dest="command", required=True)
    sp.add_parser("install")
    rp = sp.add_parser("run")
    rp.add_argument("--repo")
    rp.add_argument("--output")
    rp.add_argument("tool_args", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    if args.command == "install":
        return install_tool()
    return run_tool(Path(args.repo or DEFAULT_REPO_PATH).resolve(), Path(args.output or DEFAULT_OUTPUT_PATH).resolve(), normalize(args.tool_args))
if __name__ == "__main__":
    raise SystemExit(main())
