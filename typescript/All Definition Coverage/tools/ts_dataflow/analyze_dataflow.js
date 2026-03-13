const fs = require("fs");
const path = require("path");
const parser = require("@typescript-eslint/parser");

const srcDir = path.resolve(process.argv[2]);
const coverageFile = path.resolve(process.argv[3]);
const mode = process.argv[4];
const outFile = path.resolve(process.argv[5]);

function walkFiles(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walkFiles(full));
    else if (entry.isFile() && full.endsWith(".ts") && !full.endsWith(".test.ts")) out.push(full);
  }
  return out;
}

function visit(node, parent, fn) {
  if (!node || typeof node !== "object") return;
  fn(node, parent);
  for (const value of Object.values(node)) {
    if (Array.isArray(value)) value.forEach((item) => visit(item, node, fn));
    else if (value && typeof value === "object" && value.type) visit(value, node, fn);
  }
}

function isPredicateUse(parent) {
  return !!parent && ["IfStatement", "WhileStatement", "DoWhileStatement", "ForStatement", "ConditionalExpression", "LogicalExpression", "SwitchStatement"].includes(parent.type);
}

const coverage = JSON.parse(fs.readFileSync(coverageFile, "utf8"));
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
  const rel = path.relative(srcDir, file);
  const source = fs.readFileSync(file, "utf8");
  const ast = parser.parse(source, { loc: true, range: true, sourceType: "module", ecmaVersion: "latest" });
  const cov = coverage[file] || coverage[file.replace(/\//g, "\\")] || {};
  const statementMap = cov.statementMap || {};
  const statementHits = cov.s || {};

  function isLineCovered(line) {
    for (const [id, loc] of Object.entries(statementMap)) {
      if (loc.start.line <= line && loc.end.line >= line && (statementHits[id] || 0) > 0) return true;
    }
    return false;
  }

  const defs = [];
  const usesByName = new Map();
  visit(ast, null, (node, parent) => {
    if (node.type === "VariableDeclarator" && node.id?.type === "Identifier") {
      defs.push({ name: node.id.name, line: node.id.loc.start.line });
    } else if ((node.type === "FunctionDeclaration" || node.type === "FunctionExpression" || node.type === "ArrowFunctionExpression") && Array.isArray(node.params)) {
      for (const param of node.params) {
        if (param.type === "Identifier") defs.push({ name: param.name, line: param.loc.start.line });
      }
    } else if (node.type === "Identifier" && !(parent?.type === "VariableDeclarator" && parent.id === node) && !(parent?.type === "FunctionDeclaration" && parent.id === node)) {
      const list = usesByName.get(node.name) || [];
      list.push({ line: node.loc.start.line, useKind: isPredicateUse(parent) ? "p-use" : "c-use" });
      usesByName.set(node.name, list);
    }
  });

  for (const def of defs) {
    definitionsTotal += 1;
    const defCovered = isLineCovered(def.line);
    if (defCovered) definitionsCovered += 1;
    const uses = (usesByName.get(def.name) || []).filter((u) => u.line !== def.line);
    let coveredUseFound = false;
    for (const use of uses) {
      duPairsTotal += 1;
      if (use.useKind === "p-use") pUsePairs += 1;
      else cUsePairs += 1;
      const pairCovered = defCovered && isLineCovered(use.line);
      if (pairCovered) {
        coveredPairs += 1;
        coveredUseFound = true;
      } else {
        uncoveredPairs.push({ file: rel, name: def.name, def_line: def.line, use_line: use.line, use_kind: use.useKind });
      }
      if (samplePairs.length < 25) {
        samplePairs.push({ file: rel, name: def.name, def_line: def.line, use_line: use.line, use_kind: use.useKind, covered: pairCovered });
      }
    }
    if (coveredUseFound) definitionsWithCoveredUse += 1;
    else uncoveredDefinitions.push({ file: rel, name: def.name, def_line: def.line });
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
  sample_pairs: samplePairs
};

fs.writeFileSync(outFile, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
