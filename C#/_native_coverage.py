#!/usr/bin/env python3

from __future__ import annotations

import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
CSHARP_ROOT = Path(__file__).resolve().parent
EXEC_ALIAS = WORKSPACE_ROOT / ".csharp_exec"
ALT_COVER_DLL = Path(
    r"C:\Users\moham\.nuget\packages\altcover\8.8.21\tools\netcoreapp2.0\AltCover.dll"
)
VSTEST_DLL = Path(r"C:\Program Files\dotnet\sdk\8.0.418\vstest.console.dll")
TEST_DLL_RELATIVE = Path("test/GuardClauses.UnitTests/bin/Debug/net8.0/GuardClauses.UnitTests.dll")
ALT_COVER_EXCLUDES = [
    "GuardClauses.UnitTests",
    "xunit.*",
    "Microsoft.*",
    "testhost",
    "Newtonsoft.Json",
    "AltCover.*",
]


def find_test_dir(repo: Path) -> Path:
    primary = exec_repo_path(repo) / TEST_DLL_RELATIVE.parent
    if (primary / "GuardClauses.UnitTests.dll").exists() and (primary / "GuardClauses.UnitTests.runtimeconfig.json").exists():
        return primary

    candidates = []
    for item in CSHARP_ROOT.rglob("GuardClauses.UnitTests.dll"):
        try:
            _ = item.stat().st_mtime
        except FileNotFoundError:
            continue
        candidates.append(item)
    candidates.sort(key=lambda item: item.stat().st_mtime, reverse=True)
    preferred_markers = ("altcover_src_only2", "altcover_src_only", "bin")
    for marker in preferred_markers:
        for candidate in candidates:
            if marker not in str(candidate):
                continue
            if any(part in {"site-packages", "tools"} for part in candidate.parts):
                continue
            parent = candidate.parent
            if not (parent / "GuardClauses.UnitTests.runtimeconfig.json").exists():
                continue
            alias_root = ensure_exec_alias()
            if candidate.is_relative_to(CSHARP_ROOT):
                return alias_root / parent.relative_to(CSHARP_ROOT)
            return parent
    for candidate in candidates:
        if any(part in {"site-packages", "tools"} for part in candidate.parts):
            continue
        parent = candidate.parent
        if not (parent / "GuardClauses.UnitTests.runtimeconfig.json").exists():
            continue
        alias_root = ensure_exec_alias()
        if candidate.is_relative_to(CSHARP_ROOT):
            return alias_root / parent.relative_to(CSHARP_ROOT)
        return parent
    raise FileNotFoundError(f"Missing runnable test assembly directory near: {primary}")


def copy_runtime_support(source_dir: Path, target_dir: Path) -> None:
    for item in source_dir.iterdir():
        if item.name == "AltCover.Recorder.g.dll":
            continue
        target = target_dir / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target)
        elif item.is_file() and not target.exists():
            shutil.copy2(item, target)


def ensure_exec_alias() -> Path:
    if EXEC_ALIAS.exists():
        return EXEC_ALIAS
    subprocess.run(
        [
            "cmd",
            "/c",
            "mklink",
            "/J",
            str(EXEC_ALIAS),
            str(CSHARP_ROOT),
        ],
        check=True,
        cwd=str(WORKSPACE_ROOT),
    )
    return EXEC_ALIAS


def alias_path(path: Path) -> Path:
    alias_root = ensure_exec_alias()
    if path.is_relative_to(CSHARP_ROOT):
        return alias_root / path.relative_to(CSHARP_ROOT)
    return path


def exec_repo_path(repo: Path) -> Path:
    return alias_path(repo)


def run_native_coverage(repo: Path, report_dir: Path, prefix: str) -> dict[str, object]:
    report_dir.mkdir(parents=True, exist_ok=True)
    test_dir = find_test_dir(repo)
    test_dll = test_dir / "GuardClauses.UnitTests.dll"
    exec_report_dir = alias_path(report_dir)
    exec_report_dir.mkdir(parents=True, exist_ok=True)

    instrumented_dir = report_dir / f"{prefix}_instrumented"
    exec_instrumented_dir = alias_path(instrumented_dir)
    if instrumented_dir.exists():
        shutil.rmtree(instrumented_dir)
    if exec_instrumented_dir.exists():
        shutil.rmtree(exec_instrumented_dir)

    template = report_dir / f"{prefix}-template.xml"
    opencover = report_dir / f"{prefix}-opencover.xml"
    cobertura = report_dir / f"{prefix}-cobertura.xml"
    exec_template = alias_path(template)
    exec_opencover = alias_path(opencover)
    exec_cobertura = alias_path(cobertura)
    for path in (template, opencover, cobertura):
        if path.exists():
            path.unlink()

    instrument_cmd = [
        "dotnet",
        "exec",
        str(ALT_COVER_DLL),
        "-i",
        str(test_dir),
        "-o",
        str(exec_instrumented_dir),
        "-r",
        str(exec_template),
    ]
    for pattern in ALT_COVER_EXCLUDES:
        instrument_cmd.extend(["-s", pattern])
    subprocess.run(instrument_cmd, check=True, cwd=str(WORKSPACE_ROOT))
    copy_runtime_support(test_dir, exec_instrumented_dir)

    run_cmd = [
        "dotnet",
        "exec",
        str(ALT_COVER_DLL),
        "Runner",
        "-r",
        str(exec_instrumented_dir),
        "-c",
        str(exec_cobertura),
        "-o",
        str(exec_opencover),
        "-x",
        "dotnet",
        "--",
        "exec",
        str(VSTEST_DLL),
        str(exec_instrumented_dir / test_dll.name),
        "/Platform:x64",
        "/Logger:trx",
    ]
    run_result = subprocess.run(run_cmd, check=True, cwd=str(WORKSPACE_ROOT), capture_output=True, text=True)
    log_path = report_dir / f"{prefix}-runner.log"
    log_path.write_text(run_result.stdout + run_result.stderr, encoding="utf-8")

    for src, dst in (
        (exec_template, template),
        (exec_opencover, opencover),
        (exec_cobertura, cobertura),
    ):
        if src.exists() and src.resolve() != dst.resolve():
            shutil.copy2(src, dst)

    root = ET.parse(opencover).getroot()
    summary = root.find("./Summary")
    if summary is None:
        raise RuntimeError(f"Missing OpenCover summary in {opencover}")

    payload: dict[str, object] = {
        "test_dll": str(test_dll),
        "opencover_report": str(opencover),
        "cobertura_report": str(cobertura),
        "runner_log": str(log_path),
        "num_sequence_points": int(summary.attrib.get("numSequencePoints", "0")),
        "visited_sequence_points": int(summary.attrib.get("visitedSequencePoints", "0")),
        "sequence_coverage": float(summary.attrib.get("sequenceCoverage", "0")),
        "num_branch_points": int(summary.attrib.get("numBranchPoints", "0")),
        "visited_branch_points": int(summary.attrib.get("visitedBranchPoints", "0")),
        "branch_coverage": float(summary.attrib.get("branchCoverage", "0")),
        "visited_classes": int(summary.attrib.get("visitedClasses", "0")),
        "num_classes": int(summary.attrib.get("numClasses", "0")),
        "visited_methods": int(summary.attrib.get("visitedMethods", "0")),
        "num_methods": int(summary.attrib.get("numMethods", "0")),
    }
    tests_match = re.search(r"Passed!\s+- Failed:\s+(\d+), Passed:\s+(\d+), Skipped:\s+(\d+), Total:\s+(\d+)", run_result.stdout)
    visits_match = re.search(r"A total of ([0-9,]+) visits recorded", run_result.stdout)
    if tests_match:
        payload.update(
            {
                "failed_tests": int(tests_match.group(1)),
                "passed_tests": int(tests_match.group(2)),
                "skipped_tests": int(tests_match.group(3)),
                "total_tests": int(tests_match.group(4)),
            }
        )
    if visits_match:
        payload["visits_recorded"] = int(visits_match.group(1).replace(",", ""))
    return payload


def write_summary(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def parse_opencover_line_hits(opencover_path: Path) -> dict[str, set[int]]:
    root = ET.parse(opencover_path).getroot()
    hits: dict[str, set[int]] = {}
    for module in root.findall("./Modules/Module"):
        files = {
            node.attrib["uid"]: Path(node.attrib["fullPath"]).name
            for node in module.findall("./Files/File")
            if "uid" in node.attrib and "fullPath" in node.attrib
        }
        for point in module.findall(".//SequencePoint"):
            file_id = point.attrib.get("fileid")
            if not file_id or file_id not in files:
                continue
            if int(point.attrib.get("vc", "0")) <= 0:
                continue
            line_no = int(point.attrib.get("sl", "0"))
            hits.setdefault(files[file_id], set()).add(line_no)
    return hits
