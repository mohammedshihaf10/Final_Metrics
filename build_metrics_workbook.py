from pathlib import Path
from collections import OrderedDict
import zipfile

def col_letter(idx):
    letters = ""
    while idx >= 0:
        letters = chr(ord("A") + idx % 26) + letters
        idx = idx // 26 - 1
    return letters

def make_sheet_xml(rows):
    max_cols = max((len(row) for row in rows), default=0)
    max_row = len(rows)
    last_cell = f"{col_letter(max_cols - 1)}{max_row}" if max_cols and max_row else "A1"
    xml = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        f'<dimension ref="A1:{last_cell}"/>',
        '<sheetViews><sheetView workbookViewId="0"/></sheetViews>',
        '<sheetFormatPr defaultRowHeight="15"/>',
        '<sheetData>',
    ]
    for r, row in enumerate(rows, start=1):
        xml.append(f'<row r="{r}">' + "".join(
            f'<c r="{col_letter(c)}{r}" t="inlineStr"><is><t>{cell}</t></is></c>'
            for c, cell in enumerate(row)
        ) + "</row>")
    xml.append("</sheetData></worksheet>")
    return "\n".join(xml)

def build_workbook_xml(names):
    sheets = "".join(
        f'<sheet name="{n}" sheetId="{i+1}" r:id="rId{i+1}"/>' for i, n in enumerate(names)
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>{sheets}</sheets>
</workbook>"""

def build_rels(count):
    entries = "".join(
        f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.xml"/>'
        for i in range(count)
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  {entries}
</Relationships>"""

def build_content_types(count):
    overrides = "\n".join(
        f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(count)
    )
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  {overrides}
</Types>"""

def build_styles():
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="1"><font><sz val="11"/><color theme="1"/><name val="Calibri"/><family val="2"/></font></fonts>
  <fills count="1"><fill><patternFill patternType="none"/></fill></fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="1"><xf xfId="0" numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellXfs>
</styleSheet>"""

def build_doc_props():
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex Metrics</Application>
  <DocSecurity>0</DocSecurity>
  <ScaleCrop>false</ScaleCrop>
  <HeadingPairs><vt:vector size="2" baseType="variant"><vt:variant><vt:lpstr>Worksheets</vt:lpstr></vt:variant><vt:variant><vt:i4>4</vt:i4></vt:variant></vt:vector></HeadingPairs>
  <TitlesOfParts><vt:vector size="4" baseType="lpstr"><vt:lpstr>Python</vt:lpstr><vt:lpstr>C</vt:lpstr><vt:lpstr>JavaScript</vt:lpstr><vt:lpstr>TypeScript</vt:lpstr></vt:vector></TitlesOfParts>
  <LinksUpToDate>false</LinksUpToDate>
  <SharedDoc>false</SharedDoc>
  <HyperlinksChanged>false</HyperlinksChanged>
  <AppVersion>1.0</AppVersion>
</Properties>"""

def build_core_props():
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:creator>Codex</dc:creator>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">2026-03-13T00:00:00Z</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">2026-03-13T00:00:00Z</dcterms:modified>
</cp:coreProperties>"""

base_header = ["TECHINIQUE","Classifications","Tools","PARAMETERS","GENERIC","TECHINIQUE","Classifications","SECONDARY TOOLS","PARAMETERS","GENERIC","TEST RESULT"]

sheets = OrderedDict(
    [
        (
            "Python",
            [
                ["TECHINIQUE","Classifications","Tools","PARAMETERS","GENERIC","TECHINIQUE","Classifications","SECONDARY TOOLS","PARAMETERS","GENERIC","TEST RESULT"],
                [
                    "Statement Coverage",
                    "Code Execution verification; Unit testing support; Basic logic validation; Dead code detection; Test completeness evaluation",
                    "coverage.py (statements)",
                    "covered_lines; num_statements; percent_covered; missing_lines",
                    "Line coverage 95.24% (20/21); missing line 35 highlights untested logic",
                    "Branch Coverage",
                    "Decision Outcome Verification; Conditional Logic Testing; Control flow validation; Loop condition testing; Edge case detection; Logic Error detection; Test case completeness",
                    "coverage.py (branches)",
                    "covered_branches; num_branches; percent_branches_covered; branch-rate",
                    "Branch coverage 100% (4/4); branch-rate 1.00; no missing branches",
                    "Single pytest run captured sequential coverage metrics"
                ],
                [
                    "Coverage Delta",
                    "Regression Testing Monitoring; Test Suite Effectiveness Tracking; New code testing validation; Quality Improvement Measurement; Test Coverage Trend Monitoring; CI/CD Quality Gate Enforcement; Change Impact Analysis",
                    "diff-cover + coverage baseline",
                    "diff coverage status; lines-valid; lines-covered; line-rate; branch-rate",
                    "No changed lines with coverage info; baseline line-rate 95.24%",
                    "Mutation Score",
                    "Test Suite Effectiveness Evaluation; Fault Detection Capability; Test Coverage Quality Validation; Test Case Improvement Identification; Edge Case Detection; Regression Testing Validation; Code Logic Validation",
                    "cosmic-ray session",
                    "KILLED; SURVIVED; TOTAL; MUTATION SCORE; mutation diff",
                    "KILLED 24; SURVIVED 1; score 96%; surviving mutant changed idx condition",
                    "Mutation session confirms detection of logic gaps"
                ],
                [
                    "All Uses Coverage",
                    "Variable definition detection; Computational use detection; Predicate use detection; Multiple definitions handling; Coverage reporting validation; Definition-use pair identification; Unreachable use detection; All uses coverage verification; Partial uses coverage detection",
                    "coverage.py + beniget",
                    "definitions_total; definition_use_pairs_total; covered_definition_use_pairs; c_use_pairs; p_use_pairs; uncovered_definition_use_pairs",
                    "9 definitions; 12 def-use pairs; 12 covered; 2 predicate uses; no uncovered pairs",
                    "Cyclomatic Complexity",
                    "Maintainability Analysis",
                    "lizard (default + CSV)",
                    "NLOC; CCN; Avg.NLOC; AvgCCN; token; PARAM; length; function_cnt",
                    "Per-function CCN (load_datafile=3, others=1); file Avg.NLOC 5.0; total NLOC 52",
                    "Structural metrics highlight maintainability hotspot load_datafile"
                ],
            ],
        ),  
        (
            "C",
            [
                ["TECHINIQUE","Classifications","Tools","PARAMETERS","GENERIC","TECHINIQUE","Classifications","SECONDARY TOOLS","PARAMETERS","GENERIC","TEST RESULT"],
                [
                    "Statement Coverage",
                    "Code Execution verification; Unit testing support; Basic logic validation; Dead code detection; Test completeness evaluation",
                    "gcovr + lcov",
                    "covered_lines; total_lines; line_pct; covered_functions; total_functions; func_pct",
                    "Line coverage 82.1% (3412/4157); function coverage 92.0% (334/363)",
                    "Branch Coverage",
                    "Decision Outcome Verification; Conditional Logic Testing; Control flow validation; Loop condition testing; Edge case detection; Logic Error detection; Test case completeness",
                    "gcovr branch summary",
                    "covered_branches; total_branches; branch_pct",
                    "Branch coverage 53.1% (1285/2422); highlights untested logic",
                    "Branch summary anchors per-decision metrics"
                ],
                [
                    "Coverage Delta",
                    "Regression Testing Monitoring; Test Suite Effectiveness Tracking; New code testing validation; Quality Improvement Measurement; Test Coverage Trend Monitoring; CI/CD Quality Gate Enforcement; Change Impact Analysis",
                    "diff-cover",
                    "compare_ref; returncode; raw_output; baseline line-rate",
                    "Diff had no coverage info; baseline line-rate reused at 82.1%",
                    "Code Duplication",
                    "Maintainability Testing; Defect Propagation Risk Detection; Refactoring Identification; Code Quality Assessment; Test Maintenance Reduction (partial); Refactoring Opportunity Detection; Risk-based testing prioritization (partial)",
                    "jscpd",
                    "files_analyzed; clones_found; duplicated_lines(%); duplicated_tokens(%)",
                    "91 files; 36 clones; duplicated lines 2899 (22.58%); tokens 11573 (16.36%)",
                    "Clone pairs flag repeated logic across tests and libs"
                ],
            ],
        ),
        (
            "JavaScript",
            [
                ["TECHINIQUE","Classifications","Tools","PARAMETERS","GENERIC","TECHINIQUE","Classifications","SECONDARY TOOLS","PARAMETERS","GENERIC","TEST RESULT"],
                [
                    "Statement Coverage",
                    "Code Execution verification; Unit testing support; Basic logic validation; Dead code detection; Test completeness evaluation",
                    "nyc",
                    "statements.total/covered/pct; lines.total/covered/pct; functions.total/covered/pct; branch_pct; passing_tests",
                    "Statements/lines/functions 100%; branches 96.58%; 317 tests passed",
                    "Branch Coverage",
                    "Decision Outcome Verification; Conditional Logic Testing; Control flow validation; Loop condition testing; Edge case detection; Logic Error detection; Test case completeness",
                    "nyc + cobertura",
                    "branches.total; branches.covered; branch_pct; branch-rate",
                    "Branches 1696/1756 = 96.58%; branch-rate 0.9658",
                    "Branch coverage data ensures decision coverage metrics"
                ],
                [
                    "Coverage Delta",
                    "Regression Testing Monitoring; Test Suite Effectiveness Tracking; New code testing validation; Quality Improvement Measurement; Test Coverage Trend Monitoring; CI/CD Quality Gate Enforcement; Change Impact Analysis",
                    "diff-cover",
                    "compare_ref; returncode; raw_output",
                    "Diff showed no coverage lines; compare ref b1aea75a5e6; returncode 0",
                    "Mutation Score",
                    "Test Suite Effectiveness Evaluation; Fault Detection Capability; Test Coverage Quality Validation; Test Case Improvement Identification; Edge Case Detection; Regression Testing Validation; Code Logic Validation",
                    "mutation runner",
                    "tested_mutants; killed_mutants; survived_mutants; mutation_score; mutants list",
                    "10 mutants tested; all killed; mutation score 100%",
                    "Full kill rate demonstrates strong JS test fault detection"
                ],
                [
                    "Lint Rule Violation",
                    "Rule Detection Test; Multiple Violations Detection; Configuration File Handling; CI/CD Integration Validation; Rule Severity Classification; Unused Variable Detection; Naming Convention Validation; Code Style Rule Validation; Complexity Rule Detection; False Positive Prevention; Violation Reporting Validation",
                    "ESLint",
                    "messages; files; errorCount; warningCount",
                    "129 files linted; 0 messages; 0 errors/warnings",
                    "Dependency Risk",
                    "Vulnerability dependency detection; Transitive dependency analysis; Supply chain security analysis; Dependency health monitoring; Risk Prioritization; Continuous dependency monitoring",
                    "npm audit",
                    "top_level_dependencies; transitive_dependencies; vulnerability_summary",
                    "Top-level deps 17; transitive 1170; vulnerabilities 18 (low 5, moderate 5, high 8)",
                    "Audit outlines severity mix and recommended upgrades"
                ],
            ],
        ),
        (
            "TypeScript",
            [
                ["TECHINIQUE","Classifications","Tools","PARAMETERS","GENERIC","TECHINIQUE","Classifications","SECONDARY TOOLS","PARAMETERS","GENERIC","TEST RESULT"],
                [
                    "Statement Coverage",
                    "Code Execution verification; Unit testing support; Basic logic validation; Dead code detection; Test completeness evaluation",
                    "vitest coverage",
                    "passed_tests; statements.total/covered/pct; lines.total/covered/pct; functions.total/covered/pct",
                    "3575 tests passed; statements 72.31%; lines 73.25%; functions 80.76%",
                    "Lint Rule Violation",
                    "Rule Detection Test; Multiple Violations Detection; Configuration File Handling; CI/CD Integration Validation; Rule Severity Classification; Unused Variable Detection; Naming Convention Validation; Code Style Rule Validation; Complexity Rule Detection; False Positive Prevention; Violation Reporting Validation",
                    "Biome",
                    "summary.changed; summary.unchanged; diagnostics; errors; warnings",
                    "345 unchanged files; diagnostics 0; errors 0; warnings 0",
                    "Clean lint run with no rule violations"
                ],
                [
                    "Dependency Risk",
                    "Vulnerability dependency detection; Transitive dependency analysis; Supply chain security analysis; Dependency health monitoring; Risk Prioritization; Continuous dependency monitoring",
                    "pnpm audit",
                    "top_level_dependencies; transitive_dependencies; vulnerability_summary",
                    "Top-level deps 34; transitive 1946; vulnerabilities high 26, moderate 7, low 4",
                    "Mutation Score",
                    "Test Suite Effectiveness Evaluation; Fault Detection Capability; Test Coverage Quality Validation; Test Case Improvement Identification; Edge Case Detection; Regression Testing Validation; Code Logic Validation",
                    "TS mutation runner",
                    "baseline_passed; tested_mutants; killed_mutants; survived_mutants; mutation_score",
                    "Baseline passed; test 4 mutants; kill 2; survive 2; score 50%",
                    "Survived mutants highlight logical gaps in mutation coverage"
                ],
            ],
        ),
        (
            "C++",
            [
                base_header,
                [
                    "Statement Coverage",
                    "Code Execution verification; Test completeness evaluation",
                    "gcovr + lcov",
                    "covered lines/lines total; function counts",
                    "lcov summary gives line/function coverage and identifies uncovered code",
                    "Branch Coverage",
                    "Decision Outcome Verification; Edge case detection",
                    "gcovr branch summary",
                    "covered branches/total branches; branch pct",
                    "Branch coverage 53.1% indicates missed decision paths",
                    "Branch summary informs decision and edge-case coverage"
                ],
                [
                    "Code Duplication",
                    "Maintainability Testing; Refactoring Identification",
                    "jscpd",
                    "duplicate line/token counts; clone pairs",
                    "Extensive clones (22.58% duplicate lines) signal maintainability risk",
                    "Static Vulnerabilities (SAST)",
                    "Security Vulnerability detection; Data flow security analysis",
                    "cppcheck/clang-tidy",
                    "cppcheck/clang outputs; rule IDs; path warnings",
                    "Static analyzer errors expose potential vulnerabilities",
                    "Results map to security classification"
                ],
                [
                    "Dependency Risk (SCA)",
                    "Vulnerability dependency detection; Supply chain security analysis",
                    "cve-bin-tool",
                    "dependency result JSON; CVE counts",
                    "CVE scans highlight known vulnerable packages",
                    "Code Churn",
                    "Change Impact analysis",
                    "pydriller",
                    "file churn totals; commit counts",
                    "Churn data indicates impact spread",
                    "Churn informs test focus"
                ],
            ],
        ),
        (
            "C#",
            [
                base_header,
                [
                    "Statement Coverage",
                    "Code Execution verification; Test completeness evaluation",
                    "coverlet via dotnet test",
                    "covered lines/statements/functions reported by coverlet",
                    "Coverage percent demonstrates executed C# code",
                    "Branch Coverage",
                    "Decision Outcome Verification; Loop condition testing",
                    "coverlet + slice metrics",
                    "branch counts; branch coverage %; branch-rate",
                    "Branch coverage output shows decision coverage",
                    "Branch metrics confirm loop/decision paths"
                ],
                [
                    "Cyclomatic Complexity",
                    "Maintainability Analysis",
                    "lizard (.NET)",
                    "CCN for each method; NLOC; parameter count",
                    "Structural complexity available via lizard output",
                    "Maintainability Index",
                    "Maintainability Assessment",
                    "lizard/maintainability tool",
                    "Maintainability index, complexity grade",
                    "Grade values guide maintainability review",
                    "High-level maintainability metrics"
                ],
                [
                    "Static Vulnerabilities (SAST)",
                    "Security Vulnerability detection",
                    "dotnet roslyn analyzer + cppcheck",
                    "diagnostic IDs; severity counts",
                    "Roslyn diagnostics expose potential vulnerabilities",
                    "Dependency Risk (SCA)",
                    "Vulnerability dependency detection; Continuous dependency monitoring",
                    "dotnet list package --vulnerable",
                    "vulnerable package list; severity levels",
                    "Dependency vulnerability counts inform risk prioritization",
                    "Dependency data stored for auditing"
                ],
            ],
        ),
        (
            "Java",
            [
                base_header,
                [
                    "Statement Coverage",
                    "Code Execution verification; Test completeness evaluation",
                    "Jacoco",
                    "line, branch, function coverage counts; tests passing",
                    "Jacoco summary details statements/functions lines covered by JVM tests",
                    "Branch Coverage",
                    "Decision Outcome Verification; Conditional Logic Testing",
                    "Jacoco branch report",
                    "branches covered/total; branch-rate; branch percent",
                    "Branch XML ensures decision coverage metrics",
                    "Branch data drives logic validation"
                ],
                [
                    "Cyclomatic Complexity",
                    "Maintainability Analysis",
                    "ck (CodeCounter)",
                    "cyclomatic metrics, complexity grades per class",
                    "CK output quantifies method complexity for Java",
                    "Code Duplication",
                    "Maintainability Testing; Refactoring Identification",
                    "cpd",
                    "Clone counts per file; duplicated lines and percentages",
                    "Duplicates across packages degrade maintainability",
                    "Clone matrix feed refactoring decisions"
                ],
                [
                    "Mutation Score",
                    "Test Suite Effectiveness Evaluation; Fault Detection Capability",
                    "pitest",
                    "mutants tested/killed/survived; mutation score",
                    "Pitest results show coverage of fault detection via mutation analysis",
                    "Static Vulnerabilities (SAST)",
                    "Security Vulnerability detection; Secure Coding validation",
                    "spotbugs + dependency-check",
                    "Bug pattern IDs; dependency CVE counts",
                    "SpotBugs outputs highlight bug patterns; dependency check identifies CVEs",
                    "Data used for security classifications"
                ],
            ],
        ),
    ]
)

output = Path("D:/Projects/sample repo/language_metrics_mapping.xlsx")
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
    def add(path, data):
        z.writestr(str(path), data)

    add("[Content_Types].xml", build_content_types(len(sheets)))
    add("_rels/.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>""")
    add("docProps/core.xml", build_core_props())
    add("docProps/app.xml", build_doc_props())
    add("xl/workbook.xml", build_workbook_xml(list(sheets.keys())))
    add("xl/_rels/workbook.xml.rels", build_rels(len(sheets)))
    add("xl/styles.xml", build_styles())
    for idx, (name, rows) in enumerate(sheets.items(), start=1):
        add(f"xl/worksheets/sheet{idx}.xml", make_sheet_xml(rows))
