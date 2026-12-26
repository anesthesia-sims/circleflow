// SPDX-License-Identifier: MIT
// ビルドのあとの検査をまとめて並行に動かす（./check.sh から呼ぶ）。Node.js の標準ライブラリだけ。
// 結果は、終わった順ではなくいつも同じ順に出す。1 つでも失敗したら終了コード 1
'use strict';
const { execFile } = require('node:child_process');
const os = require('node:os');
const path = require('node:path');
const { root, sceneNames } = require('./load.cjs');

const scenes = sceneNames();
if (scenes.length !== 17) { console.error(`場面が 17 そろっていない（${scenes.length}）。先に ./build.sh を実行する`); process.exit(1); }
const jobs = [
  ...scenes.map(name => ['tests/check.js', name]),
  ['tests/release.cjs'], ['tests/words.cjs'], ['tests/golden.cjs'], ['tests/model.cjs'], ['tools/blower_audit.cjs', '--inspiration'],
  ['tests/reference.cjs'], ['tests/precision.cjs'], ['tests/mixing.cjs'], ['tests/outlet.cjs'],
];
const run = ([file, ...args]) => new Promise(done =>
  execFile(process.execPath, [path.join(root, file), ...args], { cwd: root, maxBuffer: 1 << 26 },
    (err, out, errOut) => done({ failed: !!err, text: out + errOut, what: [file, ...args].join(' ') })));

(async () => {
  // 長くかかるものから始め、出力は jobs の順にそろえる
  const order = jobs.map((_, i) => i).sort((a, b) => (b >= scenes.length) - (a >= scenes.length) || a - b);
  const results = [];
  const worker = async () => { while (order.length) { const i = order.shift(); results[i] = await run(jobs[i]); } };
  await Promise.all(Array.from({ length: Math.max(1, Math.min(6, os.cpus().length - 2)) }, worker));
  for (const r of results) process.stdout.write(r.text);
  const bad = results.filter(r => r.failed);
  for (const r of bad) console.error('失敗：node ' + r.what);
  console.log(bad.length ? `${results.length} 件のうち ${bad.length} 件が失敗` : `${results.length} 件すべて合格`);
  process.exitCode = bad.length ? 1 : 0;
})();
