#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "tinyxml2"
DEFAULT_OUTPUT_JSON = ROOT / "path_report" / "path_summary.json"
DEFAULT_OUTPUT_TEXT = ROOT / "path_report" / "cflow.txt"
BRANCH_INFO = ROOT.parent / "Branch Coverage" / "gcovr_report" / "branch_coverage.info"
BRANCH_RUNNER = ROOT.parent / "Branch Coverage" / "run_gcovr.py"
BASH = Path(r"C:\msys64\usr\bin\bash.exe")


def install_tool() -> int:
    return 0 if BASH.is_file() else 1


def resolve_repo_path(value: str | None) -> Path:
    if value is None:
        return DEFAULT_REPO_PATH.resolve()
    path = Path(value)
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def ensure_branch_report(repo: Path) -> None:
    if BRANCH_INFO.is_file():
        return
    subprocess.run(
        [sys.executable, str(BRANCH_RUNNER), "run", "--repo", str(repo)],
        check=True,
        cwd=str(ROOT),
    )


def parse_branch_percent(info_path: Path) -> dict[str, int | float]:
    covered = 0
    total = 0
    for line in info_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("BRDA:"):
            _, count_text = line.rsplit(",", 1)
            total += 1
            if count_text.strip() not in {"-", "0"}:
                covered += 1
    percent = 0.0 if total == 0 else round((covered / total) * 100.0, 2)
    return {"covered_branches": covered, "total_branches": total, "branch_coverage_percent": percent}


def parse_cflow_paths(text: str) -> list[str]:
    paths: list[str] = []
    stack: list[str] = []
    for raw_line in text.splitlines():
        if not raw_line.strip():
            continue
        if raw_line.startswith("cflow:"):
            continue
        stripped = raw_line.lstrip()
        indent = (len(raw_line) - len(stripped)) // 4
        name = stripped.split("()", 1)[0] + "()"
        if indent <= len(stack):
            stack = stack[:indent]
        stack.append(name)
        if len(stack) >= 2:
            paths.append(" -> ".join(stack[: min(len(stack), 5)]))
    return paths[:20]


def run_tool(repo: Path, output_json: Path, output_text: Path) -> int:
    if not BASH.is_file():
        raise SystemExit(f"Missing bash executable: {BASH}")
    ensure_branch_report(repo)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_text.parent.mkdir(parents=True, exist_ok=True)
    repo_unix = "/d/Projects/sample\\ repo/C++/" + repo.name
    cmd = f"cd {repo_unix} && cflow tinyxml2.cpp"
    result = subprocess.run([str(BASH), "-lc", cmd], capture_output=True, text=True)
    text = result.stdout + result.stderr
    output_text.write_text(text, encoding="utf-8")
    if result.stderr:
        print(result.stderr, end="")
    summary = parse_branch_percent(BRANCH_INFO)
    summary["sample_call_paths"] = parse_cflow_paths(result.stdout)
    summary["top_level_functions"] = sum(
        1 for line in result.stdout.splitlines() if line and not line.startswith(" ") and not line.startswith("cflow:")
    )
    output_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return result.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output-json")
    run.add_argument("--output-text")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "install":
        return install_tool()
    repo = resolve_repo_path(args.repo)
    output_json = Path(args.output_json or DEFAULT_OUTPUT_JSON).resolve()
    output_text = Path(args.output_text or DEFAULT_OUTPUT_TEXT).resolve()
    return run_tool(repo, output_json, output_text)


if __name__ == "__main__":
    raise SystemExit(main())
