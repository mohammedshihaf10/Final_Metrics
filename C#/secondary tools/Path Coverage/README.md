# Path Coverage

This folder follows the same model as the Python workspace.

Tools included:
- `cflow`
- `lcov`

Shared target repo:
- `..\GuardClauses`

Typical flow:
1. `py -3.12 .\run_path_coverage.py install`
2. `py -3.12 .\run_path_coverage.py run --repo "..\GuardClauses"`
