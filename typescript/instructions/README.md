# TypeScript Execution Instructions

This folder collects instructions for running the TypeScript techniques without opening the notebooks.

## Target Repository

- Repo: `D:\Projects\sample repo\typescript\zod`
- Execute commands from `D:\Projects\sample repo\typescript`.

## Common Pattern

```
py -3.12 .\Technique Folder\run_tool.py install
py -3.12 .\Technique Folder\run_tool.py run --repo .\zod
```

Use `--` to pass additional tool arguments after the repo.

## Per Technique Highlights

- Cyclomatic Complexity: `py -3.12 .\Cyclomatic Complexity\run_lizard.py install` then run
- Maintainability Index: same pattern using its `run_lizard.py`
- Code Duplication: `py -3.12 .\Code Duplication\run_jscpd.py install` then run `-- --pattern src/**/*.ts`
- Code Churn: `py -3.12 .\Code Churn\run_pydriller.py install/run`
- Cognitive Complexity: `py -3.12 .\Cognitive Complexity\run_sonarjs_ts.py install/run`
- Lint/Rule Violation: `py -3.12 .\Lint Rule Violation\run_biome.py install/run`
- Static Vulnerabilities: `py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py install/run`
- Dependency Risk: `py -3.12 .\Dependency Risk (SCA)\run_pnpm_audit.py install/run`
- Statement Coverage: `py -3.12 .\Statement Coverage\run_vitest_coverage.py install/run`
- Branch Coverage: same `run_vitest_coverage.py`
- Coverage Delta: `py -3.12 .\Coverage Delta\run_diff_cover.py install/run`
- Path Coverage: `py -3.12 .\Path Coverage\run_ts_paths.py install/run`
- Mutation Score: `py -3.12 .\Mutation Score\run_ts_mutation.py install/run`
- All Definition / All Uses Coverage: run Statement Coverage first, then the dataflow scripts (`All Definition Coverage`, `All Uses Coverage`)

## Output Locations

Check each technique folder (e.g., `coverage_report/`, `jscpd_report/`, `biome_report/`, etc.) for generated logs that feed the `_simple_mapping.txt` files.
