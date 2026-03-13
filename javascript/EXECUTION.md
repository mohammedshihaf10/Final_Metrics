# JavaScript Tool Execution

This workspace does not have Jupyter notebooks.

Use the runner in each technique folder instead. All runners target the shared repo by default:

- Repo: `D:\Projects\sample repo\javascript\validator.js`

Run commands from `D:\Projects\sample repo\javascript`.

## Shared Pattern

Most runners follow this pattern:

```powershell
py -3.12 .\Technique Folder\run_tool.py install
py -3.12 .\Technique Folder\run_tool.py run --repo .\validator.js
```

Some runners do not need an install step. Their `install` command is a no-op, but it is still safe to run.

## Per Technique

### Cyclomatic Complexity

```powershell
py -3.12 .\Cyclomatic Complexity\run_lizard.py install
py -3.12 .\Cyclomatic Complexity\run_lizard.py run --repo .\validator.js -- -l javascript src
```

### Maintainability Index

```powershell
py -3.12 .\Maintainability Index\run_lizard.py install
py -3.12 .\Maintainability Index\run_lizard.py run --repo .\validator.js -- -l javascript src
```

### Code Duplication

```powershell
py -3.12 .\Code Duplication\run_jscpd.py install
py -3.12 .\Code Duplication\run_jscpd.py run --repo .\validator.js -- --pattern src/**/*.js
```

### Code Churn

```powershell
py -3.12 .\Code Churn\run_pydriller.py install
py -3.12 .\Code Churn\run_pydriller.py run --repo .\validator.js
```

### Cognitive Complexity

```powershell
py -3.12 .\Cognitive Complexity\run_sonarjs.py install
py -3.12 .\Cognitive Complexity\run_sonarjs.py run --repo .\validator.js
```

### Lint / Rule Violation

```powershell
py -3.12 .\Lint Rule Violation\run_eslint.py install
py -3.12 .\Lint Rule Violation\run_eslint.py run --repo .\validator.js
```

### Static Vulnerabilities (SAST)

```powershell
py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py install
py -3.12 .\Static Vulnerabilities (SAST)\run_security_eslint.py run --repo .\validator.js
```

### Dependency Risk (SCA)

```powershell
py -3.12 .\Dependency Risk (SCA)\run_npm_audit.py install
py -3.12 .\Dependency Risk (SCA)\run_npm_audit.py run --repo .\validator.js
```

### Statement Coverage

```powershell
py -3.12 .\Statement Coverage\run_nyc.py install
py -3.12 .\Statement Coverage\run_nyc.py run --repo .\validator.js
```

### Branch Coverage

```powershell
py -3.12 .\Branch Coverage\run_nyc.py install
py -3.12 .\Branch Coverage\run_nyc.py run --repo .\validator.js
```

### Coverage Delta

```powershell
py -3.12 .\Coverage Delta\run_diff_cover.py install
py -3.12 .\Coverage Delta\run_diff_cover.py run --repo .\validator.js
```

### Path Coverage

```powershell
py -3.12 .\Path Coverage\run_js_paths.py install
py -3.12 .\Path Coverage\run_js_paths.py run --repo .\validator.js
```

### Mutation Score

```powershell
py -3.12 .\Mutation Score\run_js_mutation.py install
py -3.12 .\Mutation Score\run_js_mutation.py run --repo .\validator.js
```

### All Definition Coverage

Run coverage first so `.nyc_output` exists, then run the dataflow step.

```powershell
py -3.12 .\Statement Coverage\run_nyc.py run --repo .\validator.js
py -3.12 .\All Definition Coverage\run_all_definition.py install
py -3.12 .\All Definition Coverage\run_all_definition.py run --repo .\validator.js
```

### All Uses Coverage

Run coverage first so `.nyc_output` exists, then run the dataflow step.

```powershell
py -3.12 .\Statement Coverage\run_nyc.py run --repo .\validator.js
py -3.12 .\All Uses Coverage\run_all_uses.py install
py -3.12 .\All Uses Coverage\run_all_uses.py run --repo .\validator.js
```

## Output Locations

Each technique writes its own reports inside its folder, for example:

- `Cyclomatic Complexity\`
- `Maintainability Index\`
- `Code Duplication\jscpd_report\`
- `Code Churn\pydriller_report\`
- `Cognitive Complexity\sonarjs_report\`
- `Lint Rule Violation\eslint_report\`
- `Static Vulnerabilities (SAST)\security_report\`
- `Dependency Risk (SCA)\npm_audit_report\`
- `Statement Coverage\` and `Branch Coverage\` use the repo coverage output under `validator.js\coverage\`
- `Coverage Delta\coverage_delta_report\`
- `Path Coverage\path_report\`
- `Mutation Score\mutation_report\`
- `All Definition Coverage\dataflow_report\`
- `All Uses Coverage\dataflow_report\`
