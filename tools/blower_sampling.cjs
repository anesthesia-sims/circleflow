// SPDX-License-Identifier: MIT
// node tools/blower_sampling.cjs > docs/sampling.csv
// 限られた数の粒による表示と連続流近似で、同じ15呼吸の入口通過を比較する。
'use strict';
const assert=require('node:assert/strict');
global.window=global;
require('../src/sim_common.js');
require('../src/sim_blower.js');
const {run}=require('./blower_reference.cjs');
const geometries=[[12,5],[10,5],[14,5],[12,4],[12,6],[11,5],[13,5]];
const seeds=Array.from({length:12},(_,k)=>k+1);
let first=true;
for(const [C,H] of geometries) for(const scene of ['blower','blowerLow']) for(const insp of [0,1]){
  const g=structuredClone(require('../build/ja/'+scene+'.json'));
  Object.assign(g.tubeCapacity,{C,H});
  if(insp) g.inspCirc=g.inspCircOption;
  const r=run(g,{mode:'continuous',hz:480,diagnostics:true});
  for(const seed of C===12 && H===5 ? seeds : [7]){
    const s=new BlowerSim(g,seed);
    let lung=0,flow=0,vent=0;
    const exit=s.exitFar.bind(s);
    s.exitFar=(p,...args)=>{
      const source=p.tube;
      exit(p,...args);
      if(source==='B' && p.dest?.store==='l') lung++;
      if(source==='C' && p.tube==='F') flow++;
      if(source==='H' && p.st==='scav') vent++;
    };
    for(let b=1;b<=15;b++){
      s.seek(b*g.CYC);
      assert.equal(lung,b*g.VT_P);
      assert.equal(vent,b*g.CYC*g.FG_RATE);
      assert.equal(flow,Math.round(b*((g.inspCirc||0)*g.TI+g.CIRC*(g.CYC-g.TI))));
      assert(s.absUsed()<0.999);
    }
    const {bag,turn,direct}=s.routes;
    const row={scene,insp,C,H,seed,bag,turn,direct,load:bag+turn+direct,
      ref:r.load,bagRef:r.bagLoad,turnRef:r.turnLoad,directRef:r.directLoad,lung,flow,vent};
    if(first){console.log(Object.keys(row).join(','));first=false;}
    console.log(Object.values(row).join(','));
  }
}
