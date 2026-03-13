const fs = require('fs');
const path = require('path');
const acorn = require('acorn');
const walk = require('acorn-walk');

const srcDir = path.resolve(process.argv[2]);
const outFile = path.resolve(process.argv[3]);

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

const files = walkFiles(srcDir);
const functions = new Map();
const edges = new Map();
const topLevel = new Set();

for (const file of files) {
  const source = fs.readFileSync(file, 'utf8');
  const ast = acorn.parse(source, { ecmaVersion: 'latest', sourceType: 'module', locations: true, ranges: true });
  const relFile = path.relative(srcDir, file);

  walk.ancestor(ast, {
    FunctionDeclaration(node, ancestors) {
      if (!node.id || !node.id.name) return;
      const key = `${relFile}::${node.id.name}`;
      functions.set(key, { file: relFile, function: node.id.name, line: node.loc.start.line });
      edges.set(key, new Set());
      const parent = ancestors[ancestors.length - 2];
      if (!parent || parent.type === 'Program') topLevel.add(key);
    },
    FunctionExpression(node, ancestors) {
      const parent = ancestors[ancestors.length - 2];
      if (!parent || parent.type !== 'VariableDeclarator' || !parent.id || !parent.id.name) return;
      const key = `${relFile}::${parent.id.name}`;
      functions.set(key, { file: relFile, function: parent.id.name, line: node.loc.start.line });
      edges.set(key, new Set());
      topLevel.add(key);
    },
    ArrowFunctionExpression(node, ancestors) {
      const parent = ancestors[ancestors.length - 2];
      if (!parent || parent.type !== 'VariableDeclarator' || !parent.id || !parent.id.name) return;
      const key = `${relFile}::${parent.id.name}`;
      functions.set(key, { file: relFile, function: parent.id.name, line: node.loc.start.line });
      edges.set(key, new Set());
      topLevel.add(key);
    },
  });

  walk.ancestor(ast, {
    CallExpression(node, ancestors) {
      if (!node.callee || node.callee.type !== 'Identifier') return;
      let owner = null;
      for (let i = ancestors.length - 2; i >= 0; i -= 1) {
        const current = ancestors[i];
        if (current.type === 'FunctionDeclaration' && current.id && current.id.name) {
          owner = `${relFile}::${current.id.name}`;
          break;
        }
        if ((current.type === 'FunctionExpression' || current.type === 'ArrowFunctionExpression') && i > 0) {
          const parent = ancestors[i - 1];
          if (parent.type === 'VariableDeclarator' && parent.id && parent.id.name) {
            owner = `${relFile}::${parent.id.name}`;
            break;
          }
        }
      }
      if (!owner || !edges.has(owner)) return;
      const targetName = node.callee.name;
      for (const key of functions.keys()) {
        if (key.endsWith(`::${targetName}`)) {
          edges.get(owner).add(key);
        }
      }
    },
  });
}

const samplePaths = [];
function dfs(node, seen, acc) {
  if (samplePaths.length >= 20) return;
  const nextAcc = [...acc, node];
  const nextTargets = [...(edges.get(node) || [])].filter((t) => !seen.has(t));
  if (!nextTargets.length) {
    samplePaths.push(nextAcc);
    return;
  }
  for (const target of nextTargets.slice(0, 3)) {
    const nextSeen = new Set(seen);
    nextSeen.add(target);
    dfs(target, nextSeen, nextAcc);
  }
}

for (const entry of [...topLevel].slice(0, 12)) {
  dfs(entry, new Set([entry]), []);
}

const summary = {
  files: files.length,
  function_count: functions.size,
  top_level_functions: topLevel.size,
  sample_call_paths: samplePaths.map((items) =>
    items.map((item) => {
      const meta = functions.get(item);
      return `${meta.function}@${meta.file}:${meta.line}`;
    }),
  ),
};

fs.writeFileSync(outFile, JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
