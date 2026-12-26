// SPDX-License-Identifier: MIT
// 訳し忘れを見つける：できあがった 4 言語のページで、画面の文（L）・部品の解説（TERMS）・授業用の操作（LESSON）・粒の説明（SIM_TEXT）の
// 項目がそろっていて、日本語版以外に日本語が残っていないこと。HTML の文と比較表は、ビルド（build_page.py の page_words）が調べる
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { root } = require('./load.cjs');

const between = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); assert(i >= 0 && j >= 0, `ページに ${a} がない`); return s.slice(i, j); };
const simTextJa = between(fs.readFileSync(path.join(root, 'src/sim_common.js'), 'utf8'), 'const SIM_TEXT_JA = {', 'const simText');
const words = dir => {
  const html = fs.readFileSync(path.join(root, dir, 'index.html'), 'utf8');
  const w = Function(between(html, 'const TERMS = {', 'const LESSON = ') + between(html, 'const LESSON = ', '\n') + '\nreturn {TERMS, L, LESSON};')();
  const sim = dir ? 'const window = {};' + between(html, 'window.SIM_TEXT = ', '</script>') + '\nreturn window.SIM_TEXT;' : simTextJa + '\nreturn SIM_TEXT_JA;';
  return { ...w, SIM_TEXT: Function(sim)() };
};
// 文を「場所 → 中身」に平らにする。rect（拡大する範囲）は言語で違ってよいので除く
const flat = (v, at = '', out = {}) => {
  if (v && typeof v === 'object') for (const k of Object.keys(v)) { if (k !== 'rect') flat(v[k], at + '.' + k, out); }
  else out[at] = v;
  return out;
};
const ja = flat(words(''));
for (const dir of ['en', 'zh', 'zh-tw']) {
  const own = flat(words(dir));
  assert.deepEqual(Object.keys(own).sort(), Object.keys(ja).sort(), dir + ' の文の項目が日本語版と違う');
  const foreign = dir === 'en' ? /[\u3040-\u9fff]/ : /[\u3040-\u30fa\u30fc-\u30ff]/;      // 中国語版は漢字だけでは見分けられない
  const left = Object.keys(own).filter(k => foreign.test(String(own[k])));
  assert.deepEqual(left, [], dir + ' に日本語が残っている');
  for (const k of Object.keys(ja)) assert.equal(typeof own[k], typeof ja[k], dir + k);
}
console.log(`PASS words ${Object.keys(ja).length} 項目 × 4 言語`);
