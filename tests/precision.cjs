// SPDX-License-Identifier: MIT
'use strict';
const fs=require('node:fs');
const assert=require('node:assert/strict');
const {compare}=require('../tools/blower_precision.cjs');
const [columns,...rows]=fs.readFileSync(__dirname+'/../docs/precision.csv','utf8').trim().split('\n');
const data=rows.map(row=>Object.fromEntries(columns.split(',').map((k,i)=>[k,i?Number(row.split(',')[i]):row.split(',')[i]])));
const ref=data.filter(row=>row.div===0);
assert.equal(ref.length,26);
assert.equal(new Set(ref.map(r=>[r.scene,r.C,r.H].join())).size,26);
let max=0;
for(const {scene,C,H,delta} of ref){
  const group=data.filter(r=>r.scene===scene && r.C===C && r.H===H);
  assert.deepEqual(group.map(r=>r.div),[0,1,16,128,256]);
  for(const r of group){
    assert(Math.abs((r.on-r.off)-r.delta)<1e-9);
    if(C===12 && H===5){
      const fresh=compare(scene,C,H,r.div);
      for(const k of ['on','off','delta'])assert(Math.abs(r[k]-fresh[k])<1e-7);
    }
    if(r.div===256) {
      max=Math.max(max,Math.abs(r.delta-delta));
      assert(r.delta*delta>0);
    }
  }
}
assert(max<0.2);
console.log('PASS 15呼吸の256分割と連続流近似',ref.length,'組、最大差',max.toFixed(3));
