# Static Vulnerabilities (SAST)

This folder exposes the existing runner as a notebook-style secondary tool.

Shared target repo:
- `..\\validator.js`

Typical flow:
1. `py -3.12 .\\run_security_eslint.py install`
2. `py -3.12 .\\run_security_eslint.py run --repo "..\\validator.js"`
