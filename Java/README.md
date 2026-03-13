# Java Analysis Toolkit Structure

This repository uses the reference only as a layout pattern. The tool set itself is selected for Java and aligned to your classification taxonomy.

## Folder Pattern

- `tools/` contains one isolated environment or install area per tool, plus that tool's `requirements.txt` and `tool.json`.
- `run_*.py` is the backend entrypoint that installs or runs one tool.
- `*_notebook.ipynb` is the only intended raw-output execution surface for the matching runner.
- `*_simple_mapping.txt` translates raw tool output into your classification language.
- `raw_outputs/` stores the exact stdout and stderr captured by notebook execution.
- `github-actions-cicd-example/` is a small Java Maven repo used as the analysis target.
- `tool_examples/` holds controlled inputs for tools that need focused examples.

## Java Tool Set

- `ck`: Java-native cyclomatic complexity and structural metrics.
- `pmd`: cognitive complexity and rule-driven maintainability signals.
- `checkstyle`: Java-native lint and rule violations.
- `cpd`: code duplication.
- `spotbugs`: static vulnerability and bug pattern detection.
- `dependency_check`: software composition analysis and dependency risk.
- `jacoco`: statement and branch coverage.
- `pitest`: mutation score.

## Combination Rules

Some classifications do not map cleanly to a single tool in Java. For those, use combinations:

- `Path Coverage`: combine `ck` structural complexity, `jacoco` branch coverage, and `pitest` mutation resistance. This is still an approximation, not a full path enumerator.
- `Coverage Delta`, `All Definition Coverage`, `All Uses Coverage`, and `Risk-based testing prioritization` currently keep their notebooks and runners only as placeholders after removal of the Python-oriented bundled tool parts.

## Typical Flow

1. Open `<tool>_notebook.ipynb`.
2. Run the install cell and then the run cell.
3. Review the raw stdout and stderr directly in the notebook.
4. Use the matching file under `raw_outputs/` when you need the saved raw execution output.
5. Use `<tool>_simple_mapping.txt` to translate raw output into your classification table.
