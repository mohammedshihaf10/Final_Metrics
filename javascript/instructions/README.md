# JavaScript Execution Instructions

This folder collects the commands necessary to run every tool in the `javascript` workspace without using notebooks.

## Target Repository

- Repo: `D:\Projects\sample repo\javascript\validator.js`
- Run commands from `D:\Projects\sample repo\javascript`.

## Common Pattern

```
py -3.12 .\Technique Folder\run_tool.py install
py -3.12 .\Technique Folder\run_tool.py run --repo .\validator.js
```

Include `--` before any additional tool-specific CLI arguments.

## Per Technique

- Cyclomatic Complexity: `py -3.12 .\Cyclomatic Complexity\run_lizard.py install` then `run --repo .\validator.js -- -l javascript src`
- Maintainability: `py -3.12 .\Maintainability Index\run_lizard.py install` then run similarly
- Code Duplication: `py -3.12 .\Code Duplication\run_jscpd.py install` and run with `-- --pattern src/**/*.js`
- Code Churn: `py -3.12 .\Code Churn\run_pydriller.py install` and run
- Cognitive Complexity: `py -3.12 .\Cognitive Complexity\run_sonarjs.py install` and run
- Lint / Rule Violation: `py -3.12 .\Lint Rule Violation\run_eslint.py install` and run
- Static Vulnerabilities: `py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py install` and run
- Dependency Risk: `py -3.12 .\Dependency Risk (SCA)\run_npm_audit.py install` and run
- Statement Coverage: `py -3.12 .\Statement Coverage\run_nyc.py install` and run
- Branch Coverage: `py -3.12 .\Branch Coverage\run_nyc.py install` and run
- Coverage Delta: `py -3.12 .\Coverage Delta\run_diff_cover.py install` and run
- Path Coverage: `py -3.12 .\Path Coverage\run_js_paths.py install` and run
- Mutation Score: `py -3.12 .\Mutation Score\run_js_mutation.py install` and run
- All Definition / All Uses Coverage: run Statement Coverage first, then run `All Definition Coverage` / `All Uses Coverage` scripts (install + run)

## Output Locations

Each technique writes reports into its own folder (per the `EXECUTION.md` file); reference those when updating `_simple_mapping.txt`.
