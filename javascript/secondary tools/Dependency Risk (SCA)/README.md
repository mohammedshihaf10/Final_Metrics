# Dependency Risk (SCA)

This folder exposes the existing runner as a notebook-style secondary tool.

Shared target repo:
- `..\\validator.js`

Typical flow:
1. `py -3.12 .\\run_npm_audit.py install`
2. `py -3.12 .\\run_npm_audit.py run --repo "..\\validator.js"`
