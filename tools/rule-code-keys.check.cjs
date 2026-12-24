// RL-127 (RUL-68dadb): code and data cite a rule by its uid (RUL-xxxxxx), never by its code (RL-nn). The code is a label
// for people and screens only. This check refuses a quoted rule code used as a KEY in a tracked code or JSON file: a
// property or dict key, an element access, a lookup argument, a set or list member test, a comparison operand, a case
// label. A comment, prose or a plain value (rule_code: 'RL-01') is not a key. A text check: it sees these spellings only.
// The register rule-code-keys.baseline.json beside this file (absent: empty) holds the uses that exist, per path: a count
// above it fails, a count below it fails until it is lowered, and against RL127_BASE_REF it may only shrink.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const REGISTER = path.join(__dirname, 'rule-code-keys.baseline.json');
const Q = '[\'"]RL-\\d+[\'"]';
const PATTERNS = [
  `${Q}\\s*:`, `\\[\\s*${Q}\\s*\\]`, `\\.(?:get|set|has|delete|includes|indexOf)\\(\\s*${Q}`, `new\\s+(?:Set|Map)\\(\\s*\\[[^\\]]*${Q}`,
  `(?:===|!==|==|!=)\\s*${Q}`, `${Q}\\s*(?:===|!==|==|!=)`, `case\\s+${Q}\\s*:`,
];
const SQL_PATTERN = /(=|<>|\bIN\s*\()\s*'RL-\d+'/gi;
const PY_PATTERN = /\bin\s*[([{]\s*['"]RL-\d+['"]/g;
const CODE_FILE = /\.(js|cjs|mjs|ts|py|sql|json)$/;

/** Comments blanked, quotes respected: // and block comments for JavaScript, # for Python, -- for SQL. */
function stripComments(src, ext) {
  const line = { py: '#', sql: '--' }[ext] || '//';
  const re = new RegExp(`('(?:\\\\.|[^'\\\\\\n])*'|"(?:\\\\.|[^"\\\\\\n])*"|\`(?:\\\\.|[^\`\\\\])*\`)|${line}[^\\n]*${line === '//' ? '|\\/\\*[\\s\\S]*?\\*\\/' : ''}`, 'g');
  return src.replace(re, (m, quoted) => quoted || ' ');
}

function jsonKeys(value) {
  if (!value || typeof value !== 'object') return 0;
  const own = Array.isArray(value) ? 0 : Object.keys(value).filter((k) => /^RL-\d+$/.test(k)).length;
  return Object.values(value).reduce((n, v) => n + jsonKeys(v), own);
}

function keysIn(file, text) {
  const ext = file.split('.').pop();
  if (ext === 'json') { try { return jsonKeys(JSON.parse(text)); } catch { return 0; } }
  const code = stripComments(text, ext);
  const patterns = PATTERNS.map((p) => new RegExp(p, 'g'));
  if (ext === 'sql') patterns.push(SQL_PATTERN);
  if (ext === 'py') patterns.push(PY_PATTERN);
  return patterns.reduce((n, re) => n + (code.match(re) || []).length, 0);
}

const tracked = () => execFileSync('git', ['ls-files', '-z'], { cwd: ROOT, maxBuffer: 1 << 28 }).toString('utf8').split('\0')
  .filter((f) => CODE_FILE.test(f) && !/rule-code-keys\./.test(f) && fs.existsSync(path.join(ROOT, f)));
const registerOf = (text) => (text ? JSON.parse(text).counts : {});
const current = () => registerOf(fs.existsSync(REGISTER) ? fs.readFileSync(REGISTER, 'utf8') : '');

test('RL-127: no rule code is used as a key beyond the register', () => {
  const files = tracked();
  assert.ok(files.length > 0, 'the scan sees no file (fail-closed)');
  const live = {};
  for (const f of files) {
    const n = keysIn(f, fs.readFileSync(path.join(ROOT, f), 'utf8'));
    if (n > 0) live[f] = n;
  }
  assert.deepStrictEqual(live, current());
});

test('RL-127: the register only shrinks against the base branch', { skip: !process.env.RL127_BASE_REF }, () => {
  const base = process.env.RL127_BASE_REF;
  const git = (...a) => execFileSync('git', a, { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] }).toString('utf8');
  git('rev-parse', '--verify', base); // fail closed on an unreadable base
  const rel = path.relative(ROOT, REGISTER).split(path.sep).join('/');
  if (!git('ls-tree', '--name-only', base, rel)) return; // the register is introduced by this change
  const before = registerOf(git('show', `${base}:${rel}`));
  assert.deepStrictEqual(Object.entries(current()).filter(([f, n]) => n > (before[f] || 0)), []);
});

test('RL-127 planted: each key spelling is found, a label is not', () => {
  const c = 'RL-' + '12';
  for (const [file, bad] of [['a.js', `({ '${c}': 1 })`], ['a.js', `m['${c}']`], ['a.js', `m.get('${c}')`], ['a.js', `if (code === '${c}') f()`],
    ['a.py', `if code in ('${c}',): pass`], ['a.sql', `SELECT 1 WHERE rule_code = '${c}';`], ['a.json', `{ "${c}": 1 }`]]) {
    assert.ok(keysIn(file, bad) > 0, bad);
  }
  for (const [file, good] of [['a.js', `({ rule_code: '${c}' })`], ['a.js', `// m['${c}']`], ['a.py', `# x == '${c}'`], ['a.sql', `-- rule_code = '${c}'`]]) {
    assert.strictEqual(keysIn(file, good), 0, good);
  }
});
