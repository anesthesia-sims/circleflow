// SPDX-License-Identifier: MIT
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {calculate}=require('../tools/blower_outlet.cjs');
for(const inspiration of [false,true]){
  const file=inspiration?'inspiration':'outlet';
  const [keys,...lines]=fs.readFileSync(__dirname+'/../docs/'+file+'.csv','utf8').trim().split('\n').map(s=>s.split(','));
  const rows=new Map();
  for(const line of lines){
    const r=Object.fromEntries(keys.map((k,i)=>[k,k==='scene'?line[i]:Number(line[i])]));
    const id=[r.scene,r.spillAt,r.warm,r.hz].join('/');
    assert(!rows.has(id));
    rows.set(id,r);
    if(inspiration){
      assert.equal(r.inspCirc,0.52);
      assert(r.inspLoad>0 && r.inspLoad<=15*2*r.inspCirc);
    }
    assert.equal(r.spillAt+r.distal,5);
    assert(Math.abs(r.load+r.ventLoad+r.stockDelta-135)<1e-7);
    assert(r.maxBalanceError<1e-7);
  }
  assert.equal(rows.size,88);
  for(const scene of ['blower','blowerLow']){
    for(const warm of [6,60]){
      for(let pos=0;pos<=5;pos+=0.5){
        const get=hz=>rows.get([scene,pos,warm,hz].join('/'));
        assert(Math.abs(get(480).load-get(1920).load)<0.001);
        if(pos===0||pos===2.5||pos===5){
          const actual=calculate(scene,pos,warm,480,inspiration);
          for(const k of ['load','ventLoad','stockDelta','fullAt','arrivalPct'])
            assert(Math.abs(actual[k]-get(480)[k])<1e-6,k);
        }
      }
    }
    for(const lang of ['ja','en','zh','tw']){
      const svg=fs.readFileSync(__dirname+'/../build/'+lang+'/'+scene+'Man.svg','utf8');
      assert.match(svg,/cf-blower-rotor"><animateTransform [^>]*values="0 [\d. ]+;360 [\d. ]+"/);
      assert.doesNotMatch(svg,/ブロワが止|blower stops|stopped blower|piston stops|鼓[風风]机停止|鼓風機停止/);
    }
    console.log('PASS outlet',scene,file);
  }
}
