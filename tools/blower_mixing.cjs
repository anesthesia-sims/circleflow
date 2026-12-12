// SPDX-License-Identifier: MIT
// ブロワ式の管容量・混合仮定と初期状態の影響。node tools/blower_mixing.cjs [--controls | --settled | --edge]
'use strict';
const {run}=require('./blower_reference.cjs');
const assert=require('node:assert/strict');
const scenes=['blower','blowerLow'];
const levels=[1,0.5,0];

// 固定した呼気波形から、管の列や混合計算を使わず通過時刻を求める。
// 袋が満杯になるのは吸気で引いた量が戻った時点。H の終末のガスは次の吸気で反転する。
function timing(g){
  const {TI,VT_P:vt,CYC,FG_RATE:fg,CIRC:c,tubeCapacity:{B,H},exhale:{tau,tEnd}}=g;
  const duration=CYC-TI;
  const expired=t=>vt*(1-Math.exp(-Math.min(t,tEnd)/tau))/(1-Math.exp(-tEnd/tau));
  const h=t=>expired(t)+fg*t;
  const cross=(fn,target)=>{
    let lo=0,hi=duration;
    assert(target>=0&&target<=fn(hi));
    for(let i=0;i<52;i++){
      const mid=(lo+hi)/2;
      if(fn(mid)<target) lo=mid; else hi=mid;
    }
    return hi;
  };
  const full=cross(h,vt-TI*fg);
  const dead=cross(expired,B);
  const end=cross(h,h(duration)-H);
  const start=cross(h,vt-TI*fg-H);
  const boundary=t=>h(t)+c*t;
  return {full,dead,start,end,threshold:boundary(end)-boundary(dead)};
}
function sample(scene,capacity,mix,hz=480,warm=6){
  const g=structuredClone(require('../build/ja/'+scene+'.json'));
  g.tubeCapacity.C=capacity;
  const {full,threshold}=timing(g);
  const r=run(g,{mix,hz,warm,mode:'continuous',diagnostics:true});
  assert(Math.abs(r.fullAt-full)<1e-5);
  assert(r.firstVentAt===null||r.firstVentAt>=full-1/hz);
  assert(Math.abs(r.generated-15*(g.VT_P-g.tubeCapacity.B))<1e-7);
  return {scene,capacity,mix,warm,threshold,...r};
}
module.exports={timing,sample};
if(require.main===module){
  let header=true;
  const controls=process.argv.includes('--controls');
  const settled=process.argv.includes('--settled'), edge=process.argv.includes('--edge');
  assert([controls,settled,edge].filter(Boolean).length<=1);
  function emit(r){
    const {ventProfile,...data}=r;
    if(!controls && !settled && !edge) ventProfile.forEach((v,i)=>data['bin'+i]=v);
    if(header){console.log(Object.keys(data).join(','));header=false;}
    console.log(Object.values(data).join(','));
  }
  for(const scene of scenes){
    if(edge){
      for(const cap of [11.60,11.625,11.635,11.64,11.645,11.65,11.675]){
        if(scene==='blower') emit(sample(scene,cap,1,3840));
      }
      continue;
    }
    const capacities=controls?[8,10,11.5,12,14,16]:Array.from({length:65},(_,i)=>8+i/8);
    for(const cap of capacities){
      for(const m of levels){
        if(controls){
          emit(sample(scene,cap,m,1920,6));
          emit(sample(scene,cap,m,480,60));
        }else emit(sample(scene,cap,m,480,settled ? 60 : 6));
      }
    }
  }
}
