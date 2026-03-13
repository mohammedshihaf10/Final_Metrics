#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
REPORT_DIR = ROOT / "gcovr_report"
SUMMARY = REPORT_DIR / "statement_summary.json"
sys.path.insert(0, str(ROOT.parent))

from _native_coverage import run_native_coverage, write_summary  # noqa: E402


def install_tool() -> int:
    return 0


def run_tool(repo: Path, _: list[str]) -> int:
    if REPORT_DIR.exists():
        shutil.rmtree(REPORT_DIR)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    payload = run_native_coverage(repo, REPORT_DIR, "statement_coverage")
    write_summary(SUMMARY, payload)
    print(SUMMARY.read_text(encoding="utf-8"))
    return 0


def summarize() -> int:
    print(SUMMARY.read_text(encoding="utf-8"))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("gcovr_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    return run_tool(repo, args.gcovr_args)


if __name__ == "__main__":
    raise SystemExit(main())
