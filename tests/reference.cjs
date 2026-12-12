// SPDX-License-Identifier: MIT
'use strict';
const assert = require('node:assert/strict');
const {run}=require('../tools/blower_reference.cjs');
const tables=require('../src/blower_reference.json');
for(const name of ['blower','blowerLow']){
  const g=require('../build/ja/'+name+'.json'), table=tables[name];
  for(const [key,value] of Object.entries(table.parameters)) assert.deepEqual(g[key],value);
  const quick=run(g,{mode:'continuous',hz:240});
  const baseline=run(g,{mode:'continuous',hz:1920});
  assert(Math.abs(baseline.arrivalPct-table.continuous)<1e-6);
  assert(Math.abs(quick.arrivalPct-baseline.arrivalPct)<0.1);
  assert(Math.abs(quick.load-baseline.load)<0.01);
  for(const [d,[pulse,fine]] of Object.entries(table.ranges)){
    if(d==='1')assert.deepEqual(pulse,fine);
    if(d==='256'){
      assert(fine[1]-fine[0]<0.6);
      assert(fine[1]-fine[0]<(pulse[1]-pulse[0])/10);
      assert(Math.max(...fine.map(v=>Math.abs(v-table.continuous)))<0.35);
    }
  }
  const runs=Array.from({length:16},(_,i)=>run(g,{mode:'fine',div:4,phase:(i+.5)/16}).arrivalPct);
  assert.deepEqual([Math.min(...runs),Math.max(...runs)].map(x=>+x.toFixed(6)),table.ranges[4][1]);
  const fine=run(g,{mode:'fine',div:256,phase:0.03125});
  assert(Math.abs(fine.arrivalPct-baseline.arrivalPct)<0.35);
  assert(Math.abs(fine.load-baseline.load)<0.2);
  console.log('PASS reference',name,'arrival (%)',table.continuous);
}
