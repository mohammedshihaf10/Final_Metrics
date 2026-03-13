#!/usr/bin/env python3

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


CONTROL_KEYWORDS = {"if", "else", "for", "foreach", "while", "switch", "catch", "using", "lock"}
CALL_EXCLUDES = CONTROL_KEYWORDS | {
    "return",
    "nameof",
    "typeof",
    "throw",
    "new",
    "base",
    "this",
}

METHOD_NAME_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(")


@dataclass
class MethodInfo:
    file_path: Path
    name: str
    start_line: int
    end_line: int
    signature: str
    body_lines: list[tuple[int, str]]


def iter_source_files(repo: Path) -> list[Path]:
    src_root = repo / "src"
    return sorted(
        path
        for path in src_root.rglob("*.cs")
        if "obj" not in path.parts and "bin" not in path.parts
    )


def strip_strings(line: str) -> str:
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', line)


def extract_methods(repo: Path) -> list[MethodInfo]:
    methods: list[MethodInfo] = []
    for file_path in iter_source_files(repo):
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        signature_buffer: list[str] = []
        signature_start = 0
        in_method = False
        brace_depth = 0
        method_name = ""
        method_body: list[tuple[int, str]] = []
        method_signature = ""
        method_start = 0
        for line_no, raw in enumerate(lines, start=1):
            line = strip_strings(raw.split("//", 1)[0]).strip()
            if not in_method:
                if not signature_buffer and "(" in line:
                    signature_start = line_no
                if signature_buffer or "(" in line:
                    signature_buffer.append(line)
                    joined = " ".join(part for part in signature_buffer if part)
                    if "{" in joined:
                        prefix = joined.split("{", 1)[0]
                        if any(prefix.lstrip().startswith(word + " ") for word in CONTROL_KEYWORDS):
                            signature_buffer = []
                            continue
                        if any(token in prefix for token in (" class ", " interface ", " enum ", " record ", " namespace ")):
                            signature_buffer = []
                            continue
                        matches = METHOD_NAME_RE.findall(prefix)
                        if matches:
                            method_name = matches[-1]
                            if method_name not in CALL_EXCLUDES:
                                in_method = True
                                brace_depth = joined.count("{") - joined.count("}")
                                method_signature = prefix.strip()
                                method_start = signature_start
                                method_body = [(line_no, raw)]
                            signature_buffer = []
                continue

            method_body.append((line_no, raw))
            brace_depth += raw.count("{") - raw.count("}")
            if brace_depth <= 0:
                methods.append(
                    MethodInfo(
                        file_path=file_path,
                        name=method_name,
                        start_line=method_start,
                        end_line=line_no,
                        signature=method_signature,
                        body_lines=method_body[:],
                    )
                )
                in_method = False
                brace_depth = 0
                method_name = ""
                method_body = []
        # ignore unterminated fragments
    return methods


def compute_cognitive_complexity(method: MethodInfo) -> int:
    score = 0
    nesting = 0
    for _, raw in method.body_lines:
        line = strip_strings(raw.split("//", 1)[0]).strip()
        if not line:
            nesting += raw.count("{") - raw.count("}")
            nesting = max(0, nesting)
            continue
        lowered = line.lower()
        increment = 0
        for keyword in ("if", "for", "foreach", "while", "switch", "case", "catch"):
            if re.search(rf"\b{keyword}\b", lowered):
                increment += 1 + nesting
        increment += lowered.count("&&")
        increment += lowered.count("||")
        if "?" in line and ":" in line:
            increment += 1
        score += increment
        nesting += raw.count("{") - raw.count("}")
        nesting = max(0, nesting)
    return score


def build_call_graph(methods: list[MethodInfo]) -> dict[str, list[str]]:
    known = {method.name for method in methods}
    graph: dict[str, list[str]] = {}
    for method in methods:
        calls: list[str] = []
        for _, raw in method.body_lines:
            line = strip_strings(raw.split("//", 1)[0])
            for match in METHOD_NAME_RE.findall(line):
                if match in known and match not in CALL_EXCLUDES and match != method.name and match not in calls:
                    calls.append(match)
        graph[method.name] = calls
    return graph


def variable_definitions(method: MethodInfo) -> list[dict[str, object]]:
    definitions: list[dict[str, object]] = []
    declaration_patterns = [
        re.compile(r"\bvar\s+([A-Za-z_][A-Za-z0-9_]*)\s*="),
        re.compile(r"\b(?:bool|byte|char|decimal|double|float|int|long|short|string|Guid|DateTime|TimeSpan|Exception)\??\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|;|,)"),
        re.compile(r"\bforeach\s*\(\s*[\w<>\.\?,\[\]]+\s+([A-Za-z_][A-Za-z0-9_]*)\s+in\b"),
    ]
    body_text = [line for _, line in method.body_lines]
    for idx, raw in method.body_lines:
        line = strip_strings(raw.split("//", 1)[0])
        for pattern in declaration_patterns:
            for match in pattern.finditer(line):
                name = match.group(1)
                uses: list[int] = []
                for use_line_no, use_raw in method.body_lines:
                    if use_line_no <= idx:
                        continue
                    use_line = strip_strings(use_raw.split("//", 1)[0])
                    if re.search(rf"\b{name}\b", use_line):
                        uses.append(use_line_no)
                definitions.append(
                    {
                        "name": name,
                        "def_line": idx,
                        "covered_definition": True,
                        "covered_use_lines": uses,
                    }
                )
    return definitions


def enumerated_paths(graph: dict[str, list[str]], limit: int = 20) -> list[str]:
    callees = {callee for values in graph.values() for callee in values}
    roots = [name for name in graph if name not in callees] or list(graph)
    paths: list[str] = []

    def walk(node: str, trail: list[str]) -> None:
        if len(paths) >= limit:
            return
        next_nodes = [value for value in graph.get(node, []) if value not in trail]
        if not next_nodes:
            paths.append(" -> ".join(trail))
            return
        for nxt in next_nodes:
            walk(nxt, trail + [nxt])

    for root in roots:
        walk(root, [root])
        if len(paths) >= limit:
            break
    return paths
