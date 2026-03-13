# TypeScript Tool Execution

This workspace does not have Jupyter notebooks.

Use the runner in each technique folder instead. All runners target the shared repo by default:

- Repo: `D:\Projects\sample repo\typescript\zod`

Run commands from `D:\Projects\sample repo\typescript`.

## Shared Pattern

Most runners follow this pattern:

```powershell
py -3.12 .\Technique Folder\run_tool.py install
py -3.12 .\Technique Folder\run_tool.py run --repo .\zod
```

Some runners do not need an install step. Their `install` command is a no-op, but it is still safe to run.

## Per Technique

### Cyclomatic Complexity

```powershell
py -3.12 .\Cyclomatic Complexity\run_lizard.py install
py -3.12 .\Cyclomatic Complexity\run_lizard.py run --repo .\zod
```

### Maintainability Index

```powershell
py -3.12 .\Maintainability Index\run_lizard.py install
py -3.12 .\Maintainability Index\run_lizard.py run --repo .\zod
```

### Code Duplication

```powershell
py -3.12 .\Code Duplication\run_jscpd.py install
py -3.12 .\Code Duplication\run_jscpd.py run --repo .\zod
```

### Code Churn

```powershell
py -3.12 .\Code Churn\run_pydriller.py install
py -3.12 .\Code Churn\run_pydriller.py run --repo .\zod
```

### Cognitive Complexity

```powershell
py -3.12 .\Cognitive Complexity\run_sonarjs_ts.py install
py -3.12 .\Cognitive Complexity\run_sonarjs_ts.py run --repo .\zod
```

### Lint / Rule Violation

```powershell
py -3.12 .\Lint Rule Violation\run_biome.py install
py -3.12 .\Lint Rule Violation\run_biome.py run --repo .\zod
```

### Static Vulnerabilities (SAST)

```powershell
py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py install
py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py run --repo .\zod
```

### Dependency Risk (SCA)

```powershell
py -3.12 .\Dependency Risk (SCA)\run_pnpm_audit.py install
py -3.12 .\Dependency Risk (SCA)\run_pnpm_audit.py run --repo .\zod
```

### Statement Coverage

```powershell
py -3.12 .\Statement Coverage\run_vitest_coverage.py install
py -3.12 .\Statement Coverage\run_vitest_coverage.py run --repo .\zod
```

### Branch Coverage

```powershell
py -3.12 .\Branch Coverage\run_vitest_coverage.py install
py -3.12 .\Branch Coverage\run_vitest_coverage.py run --repo .\zod
```

### Coverage Delta

```powershell
py -3.12 .\Coverage Delta\run_diff_cover.py install
py -3.12 .\Coverage Delta\run_diff_cover.py run --repo .\zod
```

### Path Coverage

```powershell
py -3.12 .\Path Coverage\run_ts_paths.py install
py -3.12 .\Path Coverage\run_ts_paths.py run --repo .\zod
```

### Mutation Score

```powershell
py -3.12 .\Mutation Score\run_ts_mutation.py install
py -3.12 .\Mutation Score\run_ts_mutation.py run --repo .\zod
```

### All Definition Coverage

Run coverage first so `coverage\coverage-final.json` exists, then run the dataflow step.

```powershell
py -3.12 .\Statement Coverage\run_vitest_coverage.py run --repo .\zod
py -3.12 .\All Definition Coverage\run_all_definition.py install
py -3.12 .\All Definition Coverage\run_all_definition.py run --repo .\zod
```

### All Uses Coverage

Run coverage first so `coverage\coverage-final.json` exists, then run the dataflow step.

```powershell
py -3.12 .\Statement Coverage\run_vitest_coverage.py run --repo .\zod
py -3.12 .\All Uses Coverage\run_all_uses.py install
py -3.12 .\All Uses Coverage\run_all_uses.py run --repo .\zod
```

## Output Locations

Each technique writes its own reports inside its folder, for example:

- `Cyclomatic Complexity\lizard_report.txt`
- `Maintainability Index\lizard_report.txt`
- `Code Duplication\jscpd_report\`
- `Code Churn\pydriller_report\`
- `Cognitive Complexity\sonarjs_report\`
- `Lint Rule Violation\biome_report\`
- `Static Vulnerabilities (SAST)\security_report\`
- `Dependency Risk (SCA)\pnpm_audit_report\`
- `Statement Coverage\coverage_report\`
- `Branch Coverage\coverage_report\`
- `Coverage Delta\coverage_delta_report\`
- `Path Coverage\path_report\`
- `Mutation Score\mutation_report\`
- `All Definition Coverage\dataflow_report\`
- `All Uses Coverage\dataflow_report\`
