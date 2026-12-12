// SPDX-License-Identifier: MIT
'use strict';
const assert=require('node:assert/strict');
const {timing,sample}=require('../tools/blower_mixing.cjs');
const tables=require('../src/blower_mixing.json');
for(const scene of ['blower','blowerLow']){
  const table=tables[scene], geo=require('../build/ja/'+scene+'.json');
  const t=timing(geo);
  assert(t.start<t.end && t.end<geo.CYC-geo.TI && t.end>t.dead);
  assert(Math.abs(t.threshold-(scene==='blower'?11.64:6.042))<0.001);
  assert(Math.abs(t.full-table.full)<1e-6);
  for(const warm of [6,60]){
    const loads=[];
    for(const mix of [1,0.5,0]){
      const r=sample(scene,12,mix,480,warm);
      assert(r.maxBalanceError<1e-7);
      assert(Math.abs(r.load-table.load[warm+'/'+mix][32])<1e-5);
      assert(Math.abs(r.ventLoad-table.vent[32])<1e-5);
      assert(r.ventProfile.every((v,i)=>Math.abs(20*v-table.profile[32][i])<=0.00051));
      loads.push(r.load);
    }
    const spread=Math.max(...loads)-Math.min(...loads);
    assert(warm===6?spread>0.5:spread<0.005);
  }
  for(const row of Object.values(table.load)){
    assert.equal(row.length,65);
    assert(row.every(v=>v>=50 && v<=140));
    if(scene==='blower') assert.equal(row.indexOf(Math.max(...row)),29);
  }
  console.log('PASS mixing',scene,'full (s)',t.full.toFixed(3),'threshold',t.threshold.toFixed(3));
}
