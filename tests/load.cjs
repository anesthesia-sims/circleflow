// SPDX-License-Identifier: MIT
// テストと集計の道具で共通：シミュレーションの読み込み、場面の一覧、経路データ（./build.sh のあとで使う）
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const KINDS = ['bellows', 'piston', 'reflector', 'blower'];

function loadSims(dir = root) {
  global.window = global;
  for (const k of ['common', ...KINDS]) require(path.join(dir, 'src', 'sim_' + k + '.js'));
}
const readGeo = (name, lang = 'ja', dir = root) => JSON.parse(fs.readFileSync(path.join(dir, 'build', lang, name + '.json'), 'utf8'));
const kindOf = name => name.match(/^[a-z]+/)[0];
const makeSim = (name, geo = readGeo(name), seed = 7) =>
  new { bellows: window.BellowsSim, piston: window.PistonSim, reflector: window.ReflectorSim, blower: window.BlowerSim }[kindOf(name)](geo, seed);
const sceneNames = () => KINDS.flatMap(k => ['', 'Low', 'Short', 'Man', 'LowMan'].map(s => k + s))
  .filter(n => fs.existsSync(path.join(root, 'build', 'ja', n + '.json')));
module.exports = { root, KINDS, loadSims, readGeo, kindOf, makeSim, sceneNames };
