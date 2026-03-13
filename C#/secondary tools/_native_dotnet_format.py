#!/usr/bin/env python3

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parent
SDK_OVERLAY = WORKSPACE_ROOT / ".dotnet_sdks"


def dotnet_env() -> dict[str, str]:
    env = dict(os.environ)
    if SDK_OVERLAY.exists():
        env["MSBuildSDKsPath"] = str(SDK_OVERLAY.resolve())
    return env


def run_analyzers(
    solution: Path,
    report_dir: Path,
    log_file: Path,
    diagnostics: list[str] | None = None,
) -> tuple[int, Path]:
    report_dir.mkdir(parents=True, exist_ok=True)
    report_json = report_dir / "format-report.json"
    cmd = [
        "dotnet",
        "format",
        "analyzers",
        str(solution),
        "--no-restore",
        "--severity",
        "info",
        "--report",
        str(report_dir),
    ]
    if diagnostics:
        cmd.extend(["--diagnostics", *diagnostics])
    result = subprocess.run(
        cmd,
        cwd=str(WORKSPACE_ROOT),
        env=dotnet_env(),
        text=True,
        capture_output=True,
    )
    log_file.write_text(
        (result.stdout or "") + ("\n" if result.stdout else "") + (result.stderr or ""),
        encoding="utf-8",
    )
    return result.returncode, report_json


def summarize_report(report_json: Path) -> dict[str, object]:
    if not report_json.exists():
        return {"diagnostic_count": 0, "diagnostics": {}}
    payload = json.loads(report_json.read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    for item in payload:
        for change in item.get("FileChanges", []):
            diagnostic = change.get("DiagnosticId", "")
            counts[diagnostic] = counts.get(diagnostic, 0) + 1
    return {
        "diagnostic_count": sum(counts.values()),
        "diagnostics": dict(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))),
    }
