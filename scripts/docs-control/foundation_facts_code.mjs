#!/usr/bin/env node
/**
 * foundation_facts_code.mjs: write the code-facts snapshot for the Foundation facts (RL-61).
 *
 * Reads bc-core's contract state machine (`governanceMachine` in
 * src/registry/contracts/contract.service.ts) at one named commit, through git (read only),
 * and parses it with the TypeScript compiler's syntax tree, not with a text pattern.
 * It refuses (exit 2) when the declaration is missing, is not an object literal of string
 * arrays, or yields no edge. It never writes an empty edge list.
 *
 * Local only (bc-docs CI has no bc-core checkout). The committed output is
 * docs-control/foundation-facts/code-facts.json; its sha256 is pinned in pin.json and
 * scripts/docs-control/foundation_facts.py checks the pin and the rendered sections.
 *
 * Run:
 *   node scripts/docs-control/foundation_facts_code.mjs --bc-core ~/MyProjects/bc-core --ref origin/main \
 *     > docs-control/foundation-facts/code-facts.json
 * The TypeScript compiler is loaded from the bc-core checkout's node_modules.
 */
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const SOURCE_PATH = 'src/registry/contracts/contract.service.ts';
const DECLARATION = 'governanceMachine';
const KINDS_PATH = 'src/registry/contracts/contract-kinds.ts';
const KIND_TABLES = 'CONTRACT_KIND_VERSION_TABLES';
const PROVISIONAL = 'PROVISIONAL_CONTRACT_FAMILIES';

function arg(name) {
  const i = process.argv.indexOf(name);
  return i > 0 ? process.argv[i + 1] : undefined;
}

function fail(message) {
  process.stderr.write(`foundation_facts_code: ${message}\n`);
  process.exit(2);
}

function findDeclaration(ts, node, name = DECLARATION) {
  if (ts.isVariableDeclaration(node) && node.name.getText() === name) return node;
  return ts.forEachChild(node, (child) => findDeclaration(ts, child, name));
}

/** The literal under an "as const" declaration of the kinds file. */
function constLiteral(ts, sf, name) {
  const init = findDeclaration(ts, sf, name)?.initializer;
  if (!init || !ts.isAsExpression(init)) fail(`${name} is not "<literal> as const" in ${KINDS_PATH}`);
  return init.expression;
}

function kindsFrom(ts, sf) {
  const table = constLiteral(ts, sf, KIND_TABLES);
  if (!ts.isObjectLiteralExpression(table)) fail(`${KIND_TABLES} is not an object literal`);
  const kinds = table.properties.map((p) => {
    if (!ts.isPropertyAssignment(p) || !ts.isStringLiteral(p.initializer)) fail(`${KIND_TABLES} has a member that is not "kind: 'table'"`);
    return { kind_code: p.name.getText(), version_table: p.initializer.text };
  });
  const list = constLiteral(ts, sf, PROVISIONAL);
  if (!ts.isArrayLiteralExpression(list) || !list.elements.every((e) => ts.isStringLiteral(e))) {
    fail(`${PROVISIONAL} is not an array of string literals`);
  }
  if (kinds.length === 0) fail(`${KIND_TABLES} declares no kind`);
  return { kinds, provisional: list.elements.map((e) => e.text) };
}

function edgesFrom(ts, declaration) {
  const init = declaration.initializer;
  if (!init || !ts.isNewExpression(init) || !init.arguments || init.arguments.length !== 1) {
    fail(`${DECLARATION} is not "new StateMachine({...})"`);
  }
  const table = init.arguments[0];
  if (!ts.isObjectLiteralExpression(table)) fail(`${DECLARATION} argument is not an object literal`);
  const states = [];
  const edges = [];
  for (const prop of table.properties) {
    if (!ts.isPropertyAssignment(prop) || !ts.isArrayLiteralExpression(prop.initializer)) {
      fail(`${DECLARATION} has a member that is not "state: [targets]"`);
    }
    const from = prop.name.getText().replace(/^['"]|['"]$/g, '');
    states.push(from);
    for (const el of prop.initializer.elements) {
      if (!ts.isStringLiteral(el)) fail(`${DECLARATION}.${from} has a target that is not a string literal`);
      edges.push({ from_state_code: from, to_state_code: el.text });
    }
  }
  if (edges.length === 0) fail(`${DECLARATION} yields no edge`);
  return { states, edges };
}

const bcCore = arg('--bc-core');
const ref = arg('--ref') ?? 'origin/main';
if (!bcCore) fail('--bc-core <path to a bc-core checkout> is required');
const repo = resolve(bcCore);
const commit = execFileSync('git', ['-C', repo, 'rev-parse', `${ref}^{commit}`], { encoding: 'utf8' }).trim();
const text = execFileSync('git', ['-C', repo, 'show', `${commit}:${SOURCE_PATH}`], { encoding: 'utf8' });
const ts = createRequire(resolve(repo, 'package.json'))('typescript');
const sf = ts.createSourceFile(SOURCE_PATH, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
const declaration = findDeclaration(ts, sf);
if (!declaration) fail(`${DECLARATION} not found in ${SOURCE_PATH} at ${commit}`);
const { states, edges } = edgesFrom(ts, declaration);

const kindsText = execFileSync('git', ['-C', repo, 'show', `${commit}:${KINDS_PATH}`], { encoding: 'utf8' });
const kindsSource = ts.createSourceFile(KINDS_PATH, kindsText, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
const out = {
  source_repo: 'bc-core',
  source_commit: commit,
  source_path: SOURCE_PATH,
  source_sha256: createHash('sha256').update(text).digest('hex'),
  declaration: DECLARATION,
  command: 'node scripts/docs-control/foundation_facts_code.mjs --bc-core <bc-core checkout> --ref ' + commit,
  contract_family_machine: { states, edges },
  kinds_path: KINDS_PATH,
  kinds_sha256: createHash('sha256').update(kindsText).digest('hex'),
  contract_kinds: kindsFrom(ts, kindsSource),
};
process.stdout.write(JSON.stringify(out, null, 2) + '\n');
