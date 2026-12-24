'use strict';
const { test } = require('node:test');
const assert = require('node:assert');
const { mkdtempSync, readFileSync, writeFileSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { execFileSync, spawnSync } = require('node:child_process');
const { loadRegister, rulesHeaderProblem } = require('../index.cjs');

const root = join(__dirname, '..', '..', '..');
const bin = join(__dirname, '..', 'bin', 'bc-rules.cjs');
const [a, b] = loadRegister().rules.map((rule) => rule.uid);
const unknown = 'RUL-000000';

function run(message) {
  const file = join(mkdtempSync(join(tmpdir(), 'rules-')), 'message.md');
  writeFileSync(file, message);
  return spawnSync(process.execPath, [bin, 'check-header', file], { encoding: 'utf8' });
}

test('register uids and none are accepted', () => {
  for (const message of [`Rules: ${a}\n`, `Kind: landing\nRules: ${a}, ${b}\n`, 'Rules: none\n']) {
    assert.strictEqual(run(message).status, 0, message);
  }
});

test('planted breaches are refused', () => {
  const late = `${'x\n'.repeat(15)}Rules: ${a}\n`;
  for (const message of ['Kind: landing\n', `Rules: ${unknown}\n`, `Rules: ${a}, ${unknown}\n`, 'Rules: RL-100\n',
    'Rules: \n', `Rules:${a}\n`, `Rules: ${a}\nRules: ${b}\n`, late]) {
    assert.strictEqual(run(message).status, 1, message);
  }
});

test('a withdrawn rule and a rule the export does not hold are refused', () => {
  // RUL-0382d2 is withdrawn and RUL-e8a974 is a DevHub working rule; the rulebook export holds neither.
  for (const uid of ['RUL-0382d2', 'RUL-e8a974']) {
    assert.strictEqual(run(`Rules: ${uid}\n`).status, 1, uid);
  }
});

test('the register is exactly the in-force uids of the export', () => {
  const file = join(root, 'docs', 'governance', 'rules', 'rulebook-export.json');
  const inForce = JSON.parse(readFileSync(file, 'utf8')).rules.filter((rule) => rule.status === 'in_force');
  assert.deepStrictEqual(loadRegister().rules.map((rule) => rule.uid), inForce.map((rule) => rule.uid).sort());
});

test('an empty register fails closed', () => {
  const file = join(mkdtempSync(join(tmpdir(), 'rules-')), 'register.json');
  writeFileSync(file, '{"rules": []}');
  assert.throws(() => loadRegister(file), /no rules/);
  assert.throws(() => rulesHeaderProblem('Rules: none', loadRegister(file)), /no rules/);
});

test('register.json is what the assembler writes, and holds no rule text', () => {
  execFileSync('python3', [join(root, 'scripts', 'docs-control', 'assemble_rules.py'), 'check']);
  const keys = new Set(loadRegister().rules.flatMap((rule) => Object.keys(rule)));
  assert.deepStrictEqual([...keys].sort(), ['enforcement', 'status', 'uid']);
});
