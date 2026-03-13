const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const acorn = require('acorn');
const estraverse = require('estraverse');
const escodegen = require('escodegen');

const repo = path.resolve(process.argv[2]);
const outFile = path.resolve(process.argv[3]);
const targetFile = path.join(repo, 'src', 'lib', 'isURL.js');
const original = fs.readFileSync(targetFile, 'utf8');

function runTests() {
  const env = { ...process.env, HOME: repo, USERPROFILE: repo };
  return spawnSync(
    'cmd.exe',
    ['/c', 'npx.cmd', 'mocha', '--require', '@babel/register', '--reporter', 'dot', '--recursive'],
    { cwd: repo, encoding: 'utf8', env, timeout: 120000 },
  );
}

const baseline = runTests();
if (baseline.status !== 0) {
  const summary = { baseline_passed: false, error: (baseline.stderr || '') + (baseline.stdout || '') };
  fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
  console.log(JSON.stringify(summary, null, 2));
  process.exit(0);
}

const ast = acorn.parse(original, { ecmaVersion: 'latest', sourceType: 'module', locations: true, ranges: true });
const mutants = [];

estraverse.traverse(ast, {
  enter(node) {
    if (mutants.length >= 10) return estraverse.VisitorOption.Break;
    if (node.type === 'BinaryExpression') {
      const replacements = {
        '===': '!==',
        '!==': '===',
        '==': '!=',
        '!=': '==',
        '>': '<=',
        '<': '>=',
        '>=': '<',
        '<=': '>',
      };
      if (replacements[node.operator]) {
        mutants.push({ loc: node.loc.start.line, original: node.operator, replacement: replacements[node.operator], range: node.range });
      }
    } else if (node.type === 'LogicalExpression') {
      const replacements = { '&&': '||', '||': '&&' };
      if (replacements[node.operator]) {
        mutants.push({ loc: node.loc.start.line, original: node.operator, replacement: replacements[node.operator], range: node.range });
      }
    }
  },
});

const results = [];
let killed = 0;
let survived = 0;

for (const mutant of mutants) {
  const mutantAst = acorn.parse(original, { ecmaVersion: 'latest', sourceType: 'module', locations: true, ranges: true });
  let applied = false;
  estraverse.replace(mutantAst, {
    enter(node) {
      if (node.range && node.range[0] === mutant.range[0] && node.range[1] === mutant.range[1]) {
        node.operator = mutant.replacement;
        applied = true;
        return node;
      }
      return node;
    },
  });
  if (!applied) continue;
  fs.writeFileSync(targetFile, escodegen.generate(mutantAst));
  const testResult = runTests();
  const status = testResult.status === 0 ? 'SURVIVED' : 'KILLED';
  if (status === 'KILLED') killed += 1;
  else survived += 1;
  results.push({ line: mutant.loc, original: mutant.original, replacement: mutant.replacement, status });
}

fs.writeFileSync(targetFile, original);

const summary = {
  baseline_passed: true,
  source_file: 'src/lib/isURL.js',
  tested_mutants: results.length,
  killed_mutants: killed,
  survived_mutants: survived,
  mutation_score: results.length ? Number(((killed / results.length) * 100).toFixed(2)) : 0.0,
  mutants: results,
};

fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
