const fs = require('fs');
const path = require('path');
const acorn = require('acorn');
const eslintScope = require('eslint-scope');
const estraverse = require('estraverse');

const srcDir = path.resolve(process.argv[2]);
const nycDir = path.resolve(process.argv[3]);
const mode = process.argv[4];
const outFile = path.resolve(process.argv[5]);

function walkFiles(dir) {
  const results = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...walkFiles(full));
    } else if (entry.isFile() && full.endsWith('.js')) {
      results.push(full);
    }
  }
  return results;
}

function readCoverage(nycOutputDir) {
  const files = fs.readdirSync(nycOutputDir).filter((f) => f.endsWith('.json') && f !== 'index.json');
  const merged = {};
  for (const file of files) {
    const data = JSON.parse(fs.readFileSync(path.join(nycOutputDir, file), 'utf8'));
    Object.assign(merged, data);
  }
  return merged;
}

function isPredicateUse(parent) {
  if (!parent) return false;
  return [
    'IfStatement',
    'WhileStatement',
    'DoWhileStatement',
    'ForStatement',
    'ConditionalExpression',
    'LogicalExpression',
    'SwitchStatement',
  ].includes(parent.type);
}

const coverage = readCoverage(nycDir);
const files = walkFiles(srcDir);
let definitionsTotal = 0;
let definitionsCovered = 0;
let definitionsWithCoveredUse = 0;
let duPairsTotal = 0;
let coveredPairs = 0;
let cUsePairs = 0;
let pUsePairs = 0;
const uncoveredDefinitions = [];
const uncoveredPairs = [];
const samplePairs = [];

for (const file of files) {
  const source = fs.readFileSync(file, 'utf8');
  const ast = acorn.parse(source, { ecmaVersion: 'latest', sourceType: 'module', locations: true, ranges: true });
  const scopeManager = eslintScope.analyze(ast, { sourceType: 'module', ecmaVersion: 2021 });
  const cov = coverage[file] || coverage[file.replace(/\//g, '\\')];
  const statementMap = cov ? cov.statementMap || {} : {};
  const statementHits = cov ? cov.s || {} : {};

  function isLineCovered(line) {
    for (const [id, loc] of Object.entries(statementMap)) {
      if (loc.start.line <= line && loc.end.line >= line && (statementHits[id] || 0) > 0) return true;
    }
    return false;
  }

  const parentMap = new Map();
  estraverse.traverse(ast, {
    enter(node, parent) {
      if (parent) parentMap.set(node, parent);
    },
  });

  for (const scope of scopeManager.scopes) {
    for (const variable of scope.variables) {
      for (const def of variable.defs || []) {
        if (!def.name || !def.name.loc) continue;
        definitionsTotal += 1;
        const defLine = def.name.loc.start.line;
        const defCovered = isLineCovered(defLine);
        if (defCovered) definitionsCovered += 1;
        let coveredUseFound = false;

        for (const ref of variable.references || []) {
          if (!ref.identifier || !ref.identifier.loc || ref.init === true) continue;
          const useLine = ref.identifier.loc.start.line;
          const parent = parentMap.get(ref.identifier);
          const useKind = isPredicateUse(parent) ? 'p-use' : 'c-use';
          duPairsTotal += 1;
          if (useKind === 'p-use') pUsePairs += 1;
          else cUsePairs += 1;
          const pairCovered = defCovered && isLineCovered(useLine);
          if (pairCovered) {
            coveredPairs += 1;
            coveredUseFound = true;
          } else {
            uncoveredPairs.push({ file: path.relative(srcDir, file), name: variable.name, def_line: defLine, use_line: useLine, use_kind: useKind });
          }
          if (samplePairs.length < 25) {
            samplePairs.push({ file: path.relative(srcDir, file), name: variable.name, def_line: defLine, use_line: useLine, use_kind: useKind, covered: pairCovered });
          }
        }

        if (coveredUseFound) definitionsWithCoveredUse += 1;
        else uncoveredDefinitions.push({ file: path.relative(srcDir, file), name: variable.name, def_line: defLine });
      }
    }
  }
}

const report = {
  mode,
  definitions_total: definitionsTotal,
  definitions_covered: definitionsCovered,
  definitions_with_covered_use: definitionsWithCoveredUse,
  definition_use_pairs_total: duPairsTotal,
  covered_definition_use_pairs: coveredPairs,
  uncovered_definition_use_pairs: uncoveredPairs.length,
  c_use_pairs: cUsePairs,
  p_use_pairs: pUsePairs,
  uncovered_definitions: uncoveredDefinitions.slice(0, 50),
  sample_pairs: samplePairs,
};

fs.writeFileSync(outFile, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
