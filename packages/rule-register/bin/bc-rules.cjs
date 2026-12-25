#!/usr/bin/env node
'use strict';
// bc-rules check-header <message file>: exit 0 when the Rules: header holds, 1 when refused, 2 on a usage or read error.

const { readFileSync } = require('node:fs');
const { rulesHeaderProblem } = require('../index.cjs');

function main([command, file]) {
  if (command !== 'check-header' || !file) {
    process.stderr.write('usage: bc-rules check-header <message file>\n');
    return 2;
  }
  try {
    const problem = rulesHeaderProblem(readFileSync(file, 'utf8'));
    process.stdout.write(problem ? `REFUSED: ${problem}\n` : 'OK: the Rules: header holds\n');
    return problem ? 1 : 0;
  } catch (error) {
    process.stderr.write(`bc-rules: ${error.message}\n`);
    return 2;
  }
}

process.exitCode = main(process.argv.slice(2));
