// RL-93 (RUL-b51e3d): no checked-in command, script or workflow runs a depth-limited fetch into a shared object store.
// A clone that creates its own object store is not one, unless it borrows or shares objects. Every tracked file is read.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const NOT_COMMANDS = /(\.(md|txt|tsv|csv|jsonl|log|svg|html|snap)$)/i; // prose and data; every .json is read, as a command configuration
const DEPTH = '--(depth|shallow-since|shallow-exclude|deepen)\\b';
const SHALLOW = new RegExp(`\\bgit\\b[^\\n;|&]*\\b(fetch|pull|submodule\\s+update)\\b[^\\n;|&]*${DEPTH}`);
const SHARED_CLONE = new RegExp(`\\bgit\\b(?=[^\\n;|&]*\\bclone\\b)(?=[^\\n;|&]*${DEPTH})[^\\n;|&]*--(reference|shared|separate-git-dir)\\b`);

/** The commands of one file: comment lines dropped, shell continuations joined, argument-list punctuation blanked. */
const commands = (source) => source.replace(/\\\r?\n/g, ' ').split('\n')
  .filter((l) => !/^\s*(#|\/\/|\/?\*)/.test(l))
  .map((l) => l.replace(/['"`,[\]()]/g, ' '));
/**
 * A JSON command configuration (.claude/launch.json, package.json scripts, a task file) holds a command as an executable and
 * its arguments in separate values. Each object of the document is read as one line: its text values and its lists of text,
 * in order. A file that is not JSON gives no line here and is read as text only.
 */
function jsonCommands(source) {
  let doc;
  try { doc = JSON.parse(source); } catch { return []; }
  const lines = [];
  const walk = (node) => {
    if (Array.isArray(node)) { node.forEach(walk); return; }
    if (!node || typeof node !== 'object') return;
    const words = [];
    for (const value of Object.values(node)) {
      if (typeof value === 'string') words.push(value);
      else if (Array.isArray(value) && value.every((v) => typeof v === 'string')) words.push(...value);
      else walk(value);
    }
    if (words.length) lines.push(words.join(' '));
  };
  walk(doc);
  return lines;
}
const isShallow = (source) => [...commands(source), ...jsonCommands(source)].some((l) => SHALLOW.test(l) || SHARED_CLONE.test(l));

function tracked() {
  const out = execFileSync('git', ['ls-files', '-z'], { cwd: ROOT, maxBuffer: 1 << 28 }).toString('utf8');
  return out.split('\0').filter((f) => f && f !== path.relative(ROOT, __filename) && (!NOT_COMMANDS.test(f) || /(^|\/)package\.json$/.test(f)));
}

function read(f) {
  const p = path.join(ROOT, f);
  const s = fs.lstatSync(p, { throwIfNoEntry: false });
  if (!s || !s.isFile() || s.size > 1024 * 1024) return '';
  const bytes = fs.readFileSync(p);
  return bytes.includes(0) ? '' : bytes.toString('utf8');
}

test('RL-93: no tracked command, script or workflow runs a depth-limited fetch into a shared object store', () => {
  const files = tracked();
  assert.ok(files.some((f) => f.startsWith('.github/workflows/')), 'the scan sees no workflow (fail-closed)');
  assert.deepStrictEqual(files.filter((f) => isShallow(read(f))), []);
});

test('RL-93 planted: every spelling of a depth-limited fetch is found', () => {
  for (const config of ['.claude/launch.json', 'package.json', '.vscode/tasks.json']) assert.ok(!NOT_COMMANDS.test(config), `${config} is read`);
  const d = '--depth';
  for (const bad of [
    `      - run: git fetch --no-tags ${d}=1 origin "$BASE"`,
    `git -C "$ROOT" pull ${d} 1`,
    `git fetch origin \\\n  ${d}=1 main`,
    `execFileSync('git', ['fetch', '${d}=1', 'origin', sha]);`,
    `subprocess.run(["git", "fetch", "${d}", "1"])`,
    `git submodule update --init ${d} 1`,
    `git fetch --shallow-since=2026-01-01`,
    `git clone ${d} 1 --reference "$MIRROR" "$URL"`,
    JSON.stringify({ configurations: [{ name: 'dev', runtimeExecutable: 'git', runtimeArgs: ['fetch', `${d}=1`, 'origin', 'main'] }] }, null, 2),
    JSON.stringify({ scripts: { sync: `git fetch ${d} 1 origin main` } }, null, 2),
  ]) assert.ok(isShallow(bad), bad);
  for (const good of [JSON.stringify({ runtimeExecutable: 'git', runtimeArgs: ['fetch', 'origin', 'main'] }, null, 2), `git fetch origin main`, `# never git fetch ${d}=1`, `git clone ${d} 1 "$URL" "$TMP"`, `git fetch --unshallow`, `tree ${d} 2`]) {
    assert.ok(!isShallow(good), good);
  }
});
