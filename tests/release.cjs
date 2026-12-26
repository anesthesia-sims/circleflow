// SPDX-License-Identifier: MIT
// 版の書き忘れを見つける：VERSION・CITATION.cff・4 言語のページ・README の更新記録がそろっていること
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { root } = require('./load.cjs');
const read = f => fs.readFileSync(path.join(root, f), 'utf8');

const version = read('VERSION').trim();
assert.match(version, /^\d+\.\d+\.\d+(-[\w.]+)?$/);
assert.equal(read('CITATION.cff').match(/^version: "(.+)"$/m)[1], version, 'CITATION.cff の version');
for (const page of ['index.html', 'en/index.html', 'zh/index.html', 'zh-tw/index.html'])
  assert(read(page).includes(`"softwareVersion": "${version}"`), page + ' を ./build.sh で作り直す');
const minor = version.split('.').slice(0, 2).join('.');
assert.equal(read('README.md').split('\n').filter(l => l.startsWith(`| ${minor} |`)).length, 4, `README の更新記録（4 言語）に ${minor} の行`);
console.log('PASS release ' + version);
