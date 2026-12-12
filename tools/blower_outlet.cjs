// SPDX-License-Identifier: MIT
// node tools/blower_outlet.cjs > outlet.csv
// node tools/blower_outlet.cjs --inspiration > inspiration.csv
'use strict';
const {run}=require('./blower_reference.cjs');
const assert=require('node:assert/strict');
function calculate(scene,spillAt,warm,hz,inspiration=false){
  const g=structuredClone(require('../build/ja/'+scene+'.json'));
  if(inspiration){
    assert(g.inspCircOption>0);
    g.inspCirc=g.inspCircOption;
  }
  const r=run(g,{hz,mode:'continuous',warm,spillAt,diagnostics:true});
  assert(r.maxBalanceError<1e-7);
  assert(Math.abs(r.generated-135)<1e-7);
  const {load,ventLoad,stockDelta,arrivalPct,fullAt,maxBalanceError}=r;
  return {...(inspiration?{inspCirc:g.inspCirc,inspLoad:r.inspLoad}:{}),scene,spillAt,distal:g.tubeCapacity.H-spillAt,warm,hz,load,ventLoad,stockDelta,arrivalPct,fullAt,maxBalanceError};
}
module.exports={calculate};
if(require.main===module){
  let first=true;
  for(const scene of ['blower','blowerLow']) for(const warm of [6,60]){
    for(const hz of [480,1920]) for(let i=0;i<=10;i++){
      const row=calculate(scene,i/2,warm,hz,process.argv.includes('--inspiration'));
      if(first){console.log(Object.keys(row).join(','));first=false;}
      console.log(Object.values(row).join(','));
    }
  }
}
