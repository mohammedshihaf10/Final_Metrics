const fs = require("fs");
const path = require("path");
const parser = require("@typescript-eslint/parser");

const srcDir = path.resolve(process.argv[2]);
const outFile = path.resolve(process.argv[3]);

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

const files = walkFiles(srcDir);
const functions = new Map();
const edges = new Map();
const topLevel = new Set();

for (const file of files) {
  const rel = path.relative(srcDir, file);
  const source = fs.readFileSync(file, "utf8");
  const ast = parser.parse(source, { loc: true, range: true, sourceType: "module", ecmaVersion: "latest" });
  const functionStack = [];
  visit(ast, null, (node, parent) => {
    if (node.type === "FunctionDeclaration" && node.id?.name) {
      const key = `${rel}::${node.id.name}`;
      functions.set(key, { file: rel, function: node.id.name, line: node.loc.start.line });
      if (!edges.has(key)) edges.set(key, new Set());
      if (!functionStack.length) topLevel.add(key);
      functionStack.push(key);
    } else if ((node.type === "FunctionExpression" || node.type === "ArrowFunctionExpression") && parent?.type === "VariableDeclarator" && parent.id?.name) {
      const key = `${rel}::${parent.id.name}`;
      functions.set(key, { file: rel, function: parent.id.name, line: node.loc.start.line });
      if (!edges.has(key)) edges.set(key, new Set());
      if (!functionStack.length) topLevel.add(key);
      functionStack.push(key);
    } else if (node.type === "CallExpression" && node.callee?.type === "Identifier" && functionStack.length) {
      const owner = functionStack[functionStack.length - 1];
      for (const key of functions.keys()) {
        if (key.endsWith(`::${node.callee.name}`)) edges.get(owner).add(key);
      }
    }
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

for (const entry of [...topLevel].slice(0, 20)) dfs(entry, new Set([entry]), []);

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
