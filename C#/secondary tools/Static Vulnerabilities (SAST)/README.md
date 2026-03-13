# Static Vulnerabilities (SAST)

This folder follows the same model as the Python workspace.

Tool included:
- `cppcheck`

Shared target repo:
- `..\GuardClauses`

Typical flow:
1. `py -3.12 .\run_cppcheck.py install`
2. `py -3.12 .\run_cppcheck.py run --repo "..\GuardClauses"`
