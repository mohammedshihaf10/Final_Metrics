#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent / "GuardClauses"
DEFAULT_OUTPUT_PATH = ROOT / "mutation_report" / "mutation_summary.json"
RUN_DIR = ROOT / "mutation_report" / "run"
VSTEST_DLL = Path(r"C:\Program Files\dotnet\sdk\8.0.418\vstest.console.dll")
CSC_DLL = Path(r"C:\Program Files\dotnet\sdk\8.0.418\Roslyn\bincore\csc.dll")
REF_DIR = Path(r"C:\Program Files\dotnet\packs\Microsoft.NETCore.App.Ref\8.0.24\ref\net8.0")
SOURCE_ROOT = Path("src") / "GuardClauses"
TEST_BIN = ROOT.parent / "Statement Coverage" / "altcover_src_only2"


def install_tool() -> int:
    return 0


def source_files(repo: Path) -> list[Path]:
    return sorted(
        path
        for path in (repo / SOURCE_ROOT).rglob("*.cs")
        if "obj" not in path.parts and "bin" not in path.parts
    )


def compile_library(repo: Path, output_dir: Path) -> subprocess.CompletedProcess[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    dll_path = output_dir / "Ardalis.GuardClauses.dll"
    pdb_path = output_dir / "Ardalis.GuardClauses.pdb"
    refs = [f"/r:{dll}" for dll in sorted(REF_DIR.glob("*.dll"))]
    cmd = [
        "dotnet",
        "exec",
        str(CSC_DLL),
        "/nologo",
        "/target:library",
        "/langversion:11",
        "/nullable:enable",
        f"/out:{dll_path}",
        f"/debug:portable",
        f"/pdb:{pdb_path}",
        *refs,
        *[str(path) for path in source_files(repo)],
    ]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=str(repo))


def run_tests(test_dir: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "dotnet",
            "exec",
            str(VSTEST_DLL),
            str(test_dir / "GuardClauses.UnitTests.dll"),
            "/Platform:x64",
            "/Logger:trx",
        ],
        capture_output=True,
        text=True,
        cwd=str(ROOT.parent.parent),
        timeout=60,
    )


def mutation_candidates(repo: Path, limit: int) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []
    replacements = [
        (" is null", " is not null"),
        (" == ", " != "),
        (" != ", " == "),
        (" <= 0", " < 0"),
        (" < 0", " <= 0"),
        (" > 0", " >= 0"),
        (" >= 0", " > 0"),
    ]
    for file_path in source_files(repo):
        text = file_path.read_text(encoding="utf-8")
        for old, new in replacements:
            idx = text.find(old)
            if idx == -1:
                continue
            line = text[:idx].count("\n") + 1
            candidates.append(
                {
                    "file": file_path,
                    "line": line,
                    "old": old,
                    "new": new,
                }
            )
            if len(candidates) >= limit:
                return candidates
    return candidates


def run_tool(repo: Path, output_path: Path, limit: int) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    baseline = run_tests(TEST_BIN)
    if baseline.returncode != 0:
        raise SystemExit(baseline.stdout + baseline.stderr)

    killed = 0
    survived: list[dict[str, object]] = []
    tested = 0
    compile_failures = 0
    sources = {path: path.read_text(encoding="utf-8") for path in source_files(repo)}
    candidates = mutation_candidates(repo, limit)
    for index, candidate in enumerate(candidates, start=1):
        file_path = candidate["file"]
        original = sources[file_path]
        mutated = original.replace(candidate["old"], candidate["new"], 1)
        if mutated == original:
            continue
        file_path.write_text(mutated, encoding="utf-8")
        run_dir = RUN_DIR / f"mutant_{index:02d}"
        if run_dir.exists():
            shutil.rmtree(run_dir)
        shutil.copytree(TEST_BIN, run_dir)
        compile_result = compile_library(repo, run_dir)
        if compile_result.returncode != 0:
            compile_failures += 1
            file_path.write_text(original, encoding="utf-8")
            continue
        tested += 1
        test_result = run_tests(run_dir)
        if test_result.returncode != 0:
            killed += 1
        else:
            survived.append(
                {
                    "file": str(file_path.relative_to(repo)),
                    "line": candidate["line"],
                    "from": candidate["old"].strip(),
                    "to": candidate["new"].strip(),
                }
            )
        file_path.write_text(original, encoding="utf-8")

    score = 0.0 if tested == 0 else round((killed / tested) * 100.0, 2)
    payload = {
        "tested_mutants": tested,
        "killed_mutants": killed,
        "survived_mutants": len(survived),
        "compile_failures": compile_failures,
        "mutation_score": score,
        "survived_samples": survived[:10],
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    run = sub.add_parser("run")
    run.add_argument("--repo")
    run.add_argument("--output")
    run.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    if args.command == "install":
        return install_tool()
    repo = Path(args.repo or DEFAULT_REPO_PATH).resolve()
    output_path = Path(args.output or DEFAULT_OUTPUT_PATH).resolve()
    return run_tool(repo, output_path, args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
