# All Definition Coverage

This folder exposes the existing runner as a notebook-style secondary tool.

Shared target repo:
- `..\\validator.js`

Typical flow:
1. `py -3.12 .\\run_all_definition.py install`
2. `py -3.12 .\\run_all_definition.py run --repo "..\\validator.js"`

Run coverage first so the coverage artifact exists, then run the dataflow step.
