const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

const repo = path.resolve(process.argv[2]);
const outFile = path.resolve(process.argv[3]);
const targetFile = path.join(repo, "packages", "zod", "src", "v4", "core", "parse.ts");
const original = fs.readFileSync(targetFile, "utf8");

function runTests() {
  return spawnSync(
    "cmd.exe",
    ["/c", "pnpm.cmd", "vitest", "run", "--testTimeout", "30000"],
    { cwd: repo, encoding: "utf8", timeout: 300000 }
  );
}

const baseline = runTests();
if (baseline.status !== 0) {
  const summary = { baseline_passed: false, error: (baseline.stderr || "") + (baseline.stdout || "") };
  fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  process.exit(0);
}

const replacements = [
  ["??", "||"],
  ["instanceof Promise", "!== Promise.resolve(result)"],
  ["result.issues.length", "!result.issues.length"],
  ["async: false", "async: true"]
];

const mutants = [];
for (const [from, to] of replacements) {
  const index = original.indexOf(from);
  if (index >= 0) {
    mutants.push({ index, original: from, replacement: to, line: original.slice(0, index).split("\n").length });
  }
}

let killed = 0;
let survived = 0;
const results = [];

for (const mutant of mutants.slice(0, 5)) {
  const mutated = original.slice(0, mutant.index) + mutant.replacement + original.slice(mutant.index + mutant.original.length);
  fs.writeFileSync(targetFile, mutated, "utf8");
  const testResult = runTests();
  const status = testResult.status === 0 ? "SURVIVED" : "KILLED";
  if (status === "KILLED") killed += 1;
  else survived += 1;
  results.push({ line: mutant.line, original: mutant.original, replacement: mutant.replacement, status });
}

fs.writeFileSync(targetFile, original, "utf8");

const summary = {
  baseline_passed: true,
  source_file: "packages/zod/src/v4/core/parse.ts",
  tested_mutants: results.length,
  killed_mutants: killed,
  survived_mutants: survived,
  mutation_score: results.length ? Number(((killed / results.length) * 100).toFixed(2)) : 0,
  mutants: results
};

fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
