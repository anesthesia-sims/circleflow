// SPDX-License-Identifier: MIT
// node tools/blower_precision.cjs > docs/precision.csv
// 粒の大きさだけを比較するため、両方の計算でバッグ内を完全混合とする。
'use strict';
const {run}=require('./blower_reference.cjs');
const assert=require('node:assert/strict');
function compare(scene,C,H,div,phase=0.5){
  const g=structuredClone(require('../build/ja/'+scene+'.json'));
  Object.assign(g.tubeCapacity,{C,H});
  const pair=[0,g.inspCircOption].map(inspCirc=>{
    const settings=div ? {mode:'fine',div,phase} : {mode:'continuous',hz:480};
    const r=run({...g,inspCirc},{...settings,stop:15});
    assert(r.maxVtError<1e-7 && r.maxStockError<1e-7);
    return r.load;
  });
  return {scene,C,H,div,off:pair[0],on:pair[1],delta:pair[1]-pair[0]};
}
module.exports={compare};
if(require.main===module){
  let first=true;
  for(const [C,H] of [[12,5],[10,4],[10,6],[14,4],[14,6],[11,4],[11,6],[13,4],[13,6],[9,3],[9,7],[15,3],[15,7]]){
    for(const scene of ['blower','blowerLow']){
      for(const div of [0,1,16,128,256]){
        const row=compare(scene,C,H,div);
        if(first){console.log(Object.keys(row).join(','));first=false;}
        console.log(Object.values(row).join(','));
      }
    }
  }
}
