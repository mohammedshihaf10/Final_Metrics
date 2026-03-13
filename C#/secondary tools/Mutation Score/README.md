# Mutation Score

This folder follows the same model as the Python workspace.

Tools included:
- `universalmutator`
- `cmake`
- `ctest`

Shared target repo:
- `..\GuardClauses`

Typical flow:
1. `py -3.12 .\run_universalmutator.py install`
2. `py -3.12 .\run_universalmutator.py run --repo "..\GuardClauses"`
