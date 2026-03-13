#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TOOL_DIR = ROOT / "tools" / "universalmutator"
DEFAULT_REPO_PATH = ROOT.parent / "tinyxml2"
DEFAULT_OUTPUT_PATH = ROOT / "mutation_report" / "mutation_summary.json"
MUTANTS_DIR = ROOT / "mutation_report" / "mutants"
SOURCE_FILE = "tinyxml2.cpp"
SITE_PACKAGES = TOOL_DIR / "site-packages"
FALLBACK_SITE_PACKAGES = ROOT.parent.parent / "c" / "Mutation Score" / "tools" / "universalmutator" / "site-packages"
BASH = Path(r"C:\msys64\usr\bin\bash.exe")


def cleanup_typing_backport() -> None:
    for path in SITE_PACKAGES.glob("typing*"):
        if path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)


def copy_fallback_packages() -> bool:
    if not FALLBACK_SITE_PACKAGES.is_dir():
        return False
    if SITE_PACKAGES.exists():
        shutil.rmtree(SITE_PACKAGES)
    shutil.copytree(FALLBACK_SITE_PACKAGES, SITE_PACKAGES)
    cleanup_typing_backport()
    return True


def install_tool() -> int:
    if SITE_PACKAGES.exists():
        shutil.rmtree(SITE_PACKAGES)
    SITE_PACKAGES.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--target", str(SITE_PACKAGES), "-r", str(TOOL_DIR / "requirements.txt")],
        cwd=str(ROOT),
    ).returncode
    if result != 0 and copy_fallback_packages():
        return 0
    cleanup_typing_backport()
    return result


def resolve_repo_path(value: str | None) -> Path:
    if value is None:
        return DEFAULT_REPO_PATH.resolve()
    path = Path(value)
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def generate_mutants(repo: Path, source_path: Path, limit: int) -> list[Path]:
    if MUTANTS_DIR.exists():
        shutil.rmtree(MUTANTS_DIR)
    MUTANTS_DIR.mkdir(parents=True, exist_ok=True)
    gcc_path = r"C:/msys64/mingw64/bin/g++.exe"
    cmd = f'"{gcc_path}" -fsyntax-only -I. "MUTANT"'
    env = dict(os.environ)
    env["PYTHONPATH"] = str(SITE_PACKAGES) + os.pathsep + env.get("PYTHONPATH", "")
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "universalmutator.genmutants",
            str(source_path),
            "cpp",
            "--mutantDir",
            str(MUTANTS_DIR),
            "--cmd",
            cmd,
        ],
        cwd=str(repo),
        capture_output=True,
        text=True,
        env=env,
    )
    log_path = ROOT / "mutation_report" / "genmutants.txt"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(run.stdout + run.stderr, encoding="utf-8")
    if run.returncode != 0:
        raise SystemExit(run.stdout + run.stderr)
    mutants = sorted(MUTANTS_DIR.glob("*.mutant.*"))
    return mutants[:limit]


def baseline_test(repo: Path) -> None:
    repo_unix = "/d/Projects/sample\\ repo/C++/" + repo.name
    cmd = (
        "export PATH=/mingw64/bin:$PATH; "
        f"cd {repo_unix} && rm -rf build-mutation && "
        "cmake -G Ninja -S . -B build-mutation -DBUILD_TESTING=ON -Dtinyxml2_BUILD_TESTING=ON && "
        "cmake --build build-mutation && "
        "ctest --test-dir build-mutation --output-on-failure"
    )
    subprocess.run([str(BASH), "-lc", cmd], cwd=str(ROOT), check=True)


def run_mutant(repo: Path, mutant_path: Path) -> bool:
    source_path = repo / SOURCE_FILE
    backup = source_path.read_bytes()
    try:
        source_path.write_bytes(mutant_path.read_bytes())
        repo_unix = "/d/Projects/sample\\ repo/C++/" + repo.name
        cmd = (
            "export PATH=/mingw64/bin:$PATH; "
            f"cd {repo_unix} && rm -rf build-mutation && "
            "cmake -G Ninja -S . -B build-mutation -DBUILD_TESTING=ON -Dtinyxml2_BUILD_TESTING=ON && "
            "cmake --build build-mutation && "
            "ctest --test-dir build-mutation --output-on-failure"
        )
        result = subprocess.run([str(BASH), "-lc", cmd], cwd=str(ROOT))
        return result.returncode != 0
    finally:
        source_path.write_bytes(backup)


def run_tool(repo: Path, output_path: Path, limit: int) -> int:
    if not SITE_PACKAGES.exists():
        install_result = install_tool()
        if install_result != 0:
            return install_result
    cleanup_typing_backport()
    baseline_test(repo)
    mutants = generate_mutants(repo, repo / SOURCE_FILE, limit)
    killed = 0
    survived = []
    for mutant in mutants:
        if run_mutant(repo, mutant):
            killed += 1
        else:
            survived.append(mutant.name)
    total = len(mutants)
    score = 0.0 if total == 0 else round((killed / total) * 100.0, 2)
    payload = {
        "source_file": SOURCE_FILE,
        "tested_mutants": total,
        "killed_mutants": killed,
        "survived_mutants": len(survived),
        "mutation_score": score,
        "survived_samples": survived[:10],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output")
    run.add_argument("--limit", type=int, default=25)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "install":
        return install_tool()
    repo = resolve_repo_path(args.repo)
    output_path = Path(args.output or DEFAULT_OUTPUT_PATH).resolve()
    return run_tool(repo, output_path, args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
