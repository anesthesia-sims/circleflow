// SPDX-License-Identifier: MIT
// 17 の場面（ブロワ式は吸気中の循環も）の粒の状態を、決めた時刻ごとに要約値で照合する。
// 中の作りを変えても動きが 1 粒も変わらないことを確かめるための検査。Node.js 標準ライブラリのみ。
// 使い方  node tests/golden.cjs（照合）  node tests/golden.cjs --write（動きを意図して変えたときに基準値を作り直す）
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { loadSims, readGeo, makeSim, sceneNames } = require('./load.cjs');
loadSims();
const file = path.join(__dirname, 'golden.json');

const num = v => typeof v === 'number' ? +v.toFixed(6) : v;
const canon = v => Array.isArray(v) ? v.map(canon) : v && typeof v === 'object'
  ? Object.fromEntries(Object.keys(v).sort().filter(k => v[k] !== undefined).map(k => [k, canon(v[k])])) : num(v);
// 内部の変数名によらない状態：粒とその位置、乱数、吸収剤、集計、弁の開き、札の文
const digest = s => createHash('sha256').update(JSON.stringify(canon({
  n: s.n, rng: s.rng.state, nextId: s.nextId, vtAct: s.vtAct, absUse: s.absUse, absorbed: s.absorbed,
  routes: s.routes, inspPassed: s.inspPassed, reflLeak: s.reflLeak, uptaken: s.uptaken, bypass: !!s.bypass,
  apl: s.aplLift(), inspCO2: s.inspCO2(), flows: s.flows(s.tc(s.t)), lung: s.lungCount(), trail: s.trail,
  particles: s.particles.map(p => [p, s.xy(p), s.describe(p)]),
}))).digest('hex').slice(0, 16);

const run = (name, option) => {
  const geo = readGeo(name);
  if (option === 'insp') geo.inspCirc = geo.inspCircOption;
  const s = makeSim(name, geo), out = [];
  const at = t => { s.seek(t); out.push(digest(s)); };
  if (option === 'bypass') s.scheduleBypass([[6, true], [18, false]]);
  for (const t of [0, 0.4, 1.9, 2, 2.1, 3.6, 5.7, 5.99, 6]) at(t);
  s.trackNear(...s.xy(s.particles[20]), 14);
  for (let t = 7.3; t < 40; t += 1.37) at(t);
  s.swapAbsorbent(); at(61.2); at(95.5);
  at(33.3); at(12); at(300);                    // 巻き戻しと、保存点をまたぐ早送り
  return out;
};
const cases = sceneNames().flatMap(n => [[n, ''], ...(readGeo(n).inspCircOption ? [[n, 'insp']] : []), ...(n === 'bellowsLow' ? [[n, 'bypass']] : [])]);
const now = Object.fromEntries(cases.map(([n, o]) => [o ? n + '+' + o : n, run(n, o)]));
if (process.argv.includes('--write')) {
  fs.writeFileSync(file, JSON.stringify(now, null, 1) + '\n');
  console.log('基準値を書き出しました', Object.keys(now).length);
} else {
  const want = JSON.parse(fs.readFileSync(file, 'utf8'));
  let bad = Object.keys(want).join() === Object.keys(now).join() ? 0 : 1;
  for (const k of Object.keys(want)) {
    const i = want[k].findIndex((h, j) => h !== now[k]?.[j]);
    if (i >= 0) { bad++; console.error('FAIL golden', k, '照合', i, '番目から異なる'); }
  }
  console.log(bad ? 'FAIL golden' : 'PASS golden ' + Object.keys(now).length + ' 組');
  process.exitCode = bad ? 1 : 0;
}
