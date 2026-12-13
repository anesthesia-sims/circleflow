// SPDX-License-Identifier: MIT
// CircleFlow のモデル回帰検査。Node.js 標準ライブラリのみ。ファイルの変更・通信なし。
// 使い方  ./build.sh を実行済みの信頼できるソースを指定して node tests/model.cjs
// 対象リポジトリの JS を実行する。期待値は seed=7 の教材の基準値で、臨床上の規格ではない。
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(process.argv[2] || path.join(__dirname,'..'));
const read = (...parts) => fs.readFileSync(path.join(root, ...parts), 'utf8');
global.window = global;
for (const kind of ['common', 'bellows', 'piston', 'reflector', 'blower']) {
  require(path.join(root, 'src', 'sim_' + kind + '.js'));
}
const classes = {bellows: BellowsSim, piston: PistonSim, blower: BlowerSim, reflector: ReflectorSim};
// 30 呼吸平均（粒）、使い切りの呼吸（null はこの検査の 55 呼吸以内に使い切らない）
const baseline = {
  bellows: [13,null], bellowsLow: [13.20,23], bellowsMan: [13,null], bellowsLowMan: [13.20,23],
  piston: [13,36], pistonLow: [13.03,19], pistonMan: [13,null], pistonLowMan: [13,25],
  blower: [13,22], blowerLow: [13,21], blowerMan: [12.93,null], blowerLowMan: [12.97,24],
  reflector: [13,null], reflectorLow: [12.90,23], reflectorMan: [13,null], reflectorLowMan: [12.97,23],
  reflectorShort: [12.70,33]
};
console.log('CircleFlow',read('VERSION').trim(),'seed=7');
let errors = 0;
function test(name, fn) {
  try { fn(); } catch (e) { console.error('FAIL', name, e.message.slice(0,300)); errors++; }
}
const make = (name, geo) => new classes[name.match(/^[a-z]+/)[0]](geo,7);
for (const lang of ['ja','en','zh','tw']) test(lang, () => {
  const names = fs.readdirSync(path.join(root,'build',lang)).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5));
  assert.deepEqual(names.sort(),Object.keys(baseline).sort(), '場面の一覧が異なる');
});
for (const [name,[mean,full]] of Object.entries(baseline)) test(name, () => {
  const file = name + '.json';
  const geo = JSON.parse(read('build','ja',file));
  for (const lang of ['en','zh','tw']) assert.deepEqual(JSON.parse(read('build',lang,file)),geo,lang+' 経路データ差分');
  const s = make(name,geo);
  const original = s.exitFar.bind(s);
  let lung=0, gray=0, firstGray=null, rebreathing=0, exhausted=null;
  s.exitFar = (p,...args) => {
    const from=p.tube, co2=p.co2, refl=p.refl;
    original(p,...args);
    if(from==='B' && p.st==='trans' && p.dest?.store==='l') {
      lung++;
      if(refl) { gray++; firstGray ??= s.t; }
    }
    if(from==='A' && p.st==='tube' && p.tube==='B' && co2) rebreathing++;
  };
  let vt, gray30;
  const dt = 0.1;
  for(let i=1;i<=55*60;i++){
    s.seek(i*dt);
    if(i%60===0){
      assert.equal(s.particles.length,s.byId.size,'粒 ID の重複');
      assert(s.particles.every(p=>s.byId.get(p.id)===p && s.xy(p).every(Number.isFinite)),'位置または ID が不正');
    }
    if(s.absUsed()>=0.999) exhausted ??= Math.ceil(i/60);
    if(i===30*60){
      vt = Number((lung/30).toFixed(2)); gray30=gray;
      if(name==='reflectorShort') {
        assert.equal(s.uptaken,120,'取り込み');
        assert(gray>0 && s.reflLeak>0,'不足時の回路・肺への到達');
      } else if(name.startsWith('reflector')) {
        assert.equal(gray,0,'通常場面の肺への到達');
        assert.equal(s.reflLeak,0,'通常場面の回路への到達');
      }
    }
  }
  assert.equal(vt,mean,'平均換気粒数');
  assert.equal(exhausted,full,'使い切り呼吸');
  if(full!==null) assert(rebreathing>0,'55 呼吸以内の CO₂ 含有粒の吸気側から気管への通過');
  // 保存点を先に作り、途中に交換を追加してから、過去に戻って別の刻みで再生する。
  s.seek(68.9); s.swapAbsorbent(); assert.equal(s.absUsed(),0);
  s.seek(95.5); const reference=s.snapshot();
  s.seek(60);
  for(let t=61;t<=95;t++) s.seek(t);
  s.seek(95.5);
  assert(s.snapshot()===reference,'交換を含む巻き戻しで状態が異なる');
  console.log('PASS',name,'VT',vt,'使い切り',exhausted??'55呼吸超','灰色の肺流入(30呼吸)',gray30,
    firstGray===null?'':'初回 '+firstGray.toFixed(2)+'秒');
});
test('ピストン式の呼吸相とピストン行程',()=>{
  const g=JSON.parse(read('build','ja','pistonLow.json'));
  const s=make('pistonLow',g), {DT,breathTime}=CircleFlowSim;
  for(const cycle of [-6,-1,0,1,2,9,100,599]){
    const start=cycle*g.CYC;
    for(const [time,prev,next] of [[2,'i','e1'],[3.6,'e1','e2'],[5.7,'e2','e3'],[6,'e3','i']]){
      for(const step of [-1,0,1]){
        const t=start+time+step*DT;
        assert.equal(s.phase(s.tc(t)),step<0?prev:next);
        assert.equal(s.phase(breathTime(t,g.CYC)),step<0?prev:next);
      }
    }
    let drawn=0,delivered=0;
    for(let i=0;i<s.STEPS_PER_CYC;i++){
      const v=s.flows(s.tc(start+i*DT)).P/s.spc.P;
      drawn+=Math.max(0,v)*DT;
      delivered+=Math.max(0,-v)*DT;
    }
    assert(Math.abs(drawn-g.VT_P)<1e-9 && Math.abs(delivered-g.VT_P)<1e-9);
  }
  console.log('PASS ピストンの呼吸相境界と吸引・送出量');
});
test('バイパス',()=>{
  const geo=JSON.parse(read('build','ja','bellowsLow.json'));
  const s=make('bellowsLow',geo), reference=make('bellowsLow',geo);
  s.scheduleBypass([[6,true],[18,false]]);
  s.seek(6.01); assert(s.bypass); const used=s.absUsed();
  s.seek(12); assert(s.inspCO2()>0);
  s.seek(17.99); assert.equal(s.absUsed(),used);
  s.seek(18.01); assert(!s.bypass);
  s.seek(25); s.clearBypass(); s.seek(25); reference.seek(25);
  assert(s.snapshot()===reference.snapshot(),'終了後の復元に失敗');
  console.log('PASS バイパスの作動と解除');
});
for (const name of Object.keys(baseline).filter(n=>n.endsWith('Man'))) test('APL '+name,()=>{
  const s=make(name, JSON.parse(read('build','ja',name+'.json')));
  let opens=0;
  const seat=s.tubes.S.cum[s.g.kind==='reflector'?2:1];
  for(let i=0;i<10*720;i++){
    s.seek(i/120);
    const lift=s.aplLift();
    if(i%720<240) assert.equal(lift,0,'吸気中の開弁');
    if(lift===1) opens++;
    for(const p of s.particles) if(p.st==='scav'){
      const d=s.scavPosition(p);
      if(d>=seat-3 && d<=seat+12) assert(lift>0.9,'閉鎖中の通過 '+s.t+' '+lift);
    }
  }
  assert(opens>0);
  console.log('PASS APL',name);
});
test('履歴の上限と復元',()=>{
  const geo=JSON.parse(read('build','ja','bellowsLow.json'));
  const s=make('bellowsLow',geo);
  s.seek(68.9);s.swapAbsorbent();s.seek(131.2);
  const previous=s.snapshot();
  s.seek(600);const later=s.snapshot();
  assert(s.checkpoints.size<=65 && s.checkpoints.has(0));
  s.seek(131.2);assert(s.snapshot()===previous);
  s.seek(600);assert(s.snapshot()===later);
});
test('表示の15呼吸集計と吸気循環の効果',()=>{
  const [fields,...rows]=read('docs','sampling.csv').trim().split('\n').map(l=>l.split(','));
  const data=rows.map(row=>Object.fromEntries(fields.map((k,i)=>[k,i?Number(row[i]):row[i]])));
  for(const scene of ['blower','blowerLow']){
    const base=data.filter(r=>r.scene===scene && r.C===12 && r.H===5);
    for(let seed=1;seed<=12;seed++){
      const [off,on]=[0,1].map(v=>base.find(r=>r.insp===v && r.seed===seed));
      assert(on.load>off.load && on.ref>off.ref,'循環の有無で増減が逆転');
      for(const r of [off,on]){
        assert.equal(r.load,r.bag+r.turn+r.direct);
        assert.equal(r.lung,195);
        if(seed===7){
          const g=JSON.parse(read('build','ja',scene+'.json'));
          if(r.insp)g.inspCirc=g.inspCircOption;
          const s=make(scene,g);s.seek(90);
          assert.deepEqual(s.routes,{bag:r.bag,turn:r.turn,direct:r.direct});
        }
      }
    }
  }
});
test('ブロワ式の経路内訳',()=>{
  for (const [name, expected] of Object.entries({
    blower:{bag:35,turn:51,direct:6}, blowerLow:{bag:89,turn:11,direct:5}
  })) {
    const s=make(name,JSON.parse(read('build','ja',name+'.json')));
    assert.deepEqual(s.routes,{bag:0,turn:0,direct:0});
    s.seek(90); assert.deepEqual(s.routes,expected);
    s.swapAbsorbent(); assert.deepEqual(s.routes,expected);
    s.seek(160); const later=s.snapshot();
    s.seek(89); s.seek(90); assert.deepEqual(s.routes,expected);
    s.seek(160); assert.equal(s.snapshot(),later);
    s.reset(); assert.deepEqual(s.routes,{bag:0,turn:0,direct:0});
  }
  console.log('PASS ブロワ式の経路内訳と交換・巻き戻し');
});
test('吸気中の循環と巻き戻し',()=>{
  for (const [name,expected] of Object.entries({
    blower:{bag:37,turn:54,direct:13}, blowerLow:{bag:88,turn:2,direct:17}
  })) {
    const g=JSON.parse(read('build','ja',name+'.json'));
    assert.equal(g.inspCircOption,0.52);
    const s=make(name,{...g,inspCirc:g.inspCircOption});
    assert.equal(s.inspPassed,0);
    s.seek(90); assert.deepEqual(s.routes,expected);
    s.swapAbsorbent();
    s.seek(150); assert.equal(s.inspPassed,26);
    const later=s.snapshot();
    s.seek(0); assert.equal(s.inspPassed,0);
    s.seek(150); assert.equal(s.snapshot(),later);
  }
  console.log('PASS 吸気中の循環・経路・交換・巻き戻し');
});
test('ブロワ式の容量変更と積算流量',()=>{
  for (const name of ['blower','blowerLow']) {
    const geo=JSON.parse(read('build','ja',name+'.json'));
    // 図の長さを変えても経路の粒数・通過数は変わらない。
    const scaled=structuredClone(geo);
    scaled.tubes.A=geo.tubes.A.map(([x,y])=>[1.25*x,y]);
    const ref=make(name,geo), moved=make(name,scaled);
    ref.seek(90); moved.seek(90);
    assert.deepEqual(moved.routes,ref.routes);
    assert.equal(moved.absorbed,ref.absorbed);
    for (const [a,c,h] of [[7,14,4],[11,10,6]]) {
      const testGeo=structuredClone(geo);
      Object.assign(testGeo.tubeCapacity,{A:a,C:c,H:h});
      const s=make(name,testGeo);
      let lung=0, circ=0, scav=0;
      const emit=s.exitFar.bind(s);
      s.exitFar=(p,...args)=>{
        const tube=p.tube;
        emit(p,...args);
        if(tube==='B' && p.dest?.store==='l') lung++;
        if(tube==='C' && p.tube==='F') circ++;
        if(tube==='H' && p.st==='scav') scav++;
      };
      for(let i=1;i<=25;i++){
        s.seek(i*s.CYC);
        assert.equal(lung,i*geo.VT_P);
        assert.equal(circ,Math.round(i*geo.CIRC*(s.CYC-s.TI)));
        assert.equal(scav,i*s.CYC*geo.FG_RATE);
      }
    }
  }
  console.log('PASS ブロワ式の容量変更・循環流・排出');
});
console.log('失敗',errors);
process.exitCode=errors?1:0;
