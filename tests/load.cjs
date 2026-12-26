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
// 場面の一覧は src/scenes.py から build.py が書き出したもの：[名前, 方式]
const scenes = () => new Map(JSON.parse(fs.readFileSync(path.join(root, 'build', 'scenes.json'), 'utf8')));
const sceneNames = () => [...scenes().keys()];
const makeSim = (name, geo = readGeo(name), seed = 7) =>
  new { bellows: window.BellowsSim, piston: window.PistonSim, reflector: window.ReflectorSim, blower: window.BlowerSim }[scenes().get(name)](geo, seed);
module.exports = { root, KINDS, loadSims, readGeo, makeSim, sceneNames };
