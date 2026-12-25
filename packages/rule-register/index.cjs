'use strict';
// The check of a landing's Rules: header (RL-100), the same form the gen- publisher holds: one 'Rules:' line in the
// first 15 lines, naming rule uids of the register, or 'Rules: none'. It fails closed on an unreadable or empty register.
// register.json is written by bc-docs scripts/docs-control/assemble_rules.py; it holds no rule text.

const { readFileSync } = require('node:fs');
const { join } = require('node:path');

const FORM = "'Rules: RUL-xxxxxx[, RUL-yyyyyy]' or 'Rules: none'";
const VALUE = /^RUL-[0-9a-f]{6}(, RUL-[0-9a-f]{6})*$/;

function loadRegister(file = join(__dirname, 'register.json')) {
  const register = JSON.parse(readFileSync(file, 'utf8'));
  if (!Array.isArray(register.rules) || register.rules.length === 0) {
    throw new Error('the rule register holds no rules');
  }
  return register;
}

// Returns null when the header holds, else the reason it is refused.
function rulesHeaderProblem(message, register = loadRegister()) {
  const lines = String(message).split('\n').slice(0, 15).filter((line) => line.startsWith('Rules:'));
  if (lines.length !== 1) {
    return `header 'Rules:' must appear exactly once in the first 15 lines (found ${lines.length}): ${FORM}`;
  }
  const value = lines[0].startsWith('Rules: ') ? lines[0].slice('Rules: '.length) : '';
  if (value === 'none') return null;
  if (!VALUE.test(value)) return `'Rules: ${value}' is not a list of rule uids: ${FORM}`;
  const known = new Set(register.rules.map((rule) => rule.uid));
  const unknown = value.split(', ').filter((uid) => !known.has(uid));
  return unknown.length === 0 ? null : `not in the rule register: ${unknown.join(', ')}`;
}

module.exports = { loadRegister, rulesHeaderProblem };
