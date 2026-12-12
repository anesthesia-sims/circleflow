// SPDX-License-Identifier: MIT
// ブロワ式の粒の収支と感度分析。./build.sh の後 node tools/blower_audit.cjs [--sweep]
// 実機の濃度や流量の推定には使わない。教材と同じクラスを継承し、観測は外部の集合に記録する。
'use strict';
const assert = require('node:assert/strict');
global.window = global;
require('../src/sim_common.js');
require('../src/sim_blower.js');
const sweep = process.argv.includes('--sweep');
const variants = ['base','uniform','A80','A120','C80','C120','H80','H120','even','phase','insp'];
function audit(scene, variant, seed) {
  const geo = structuredClone(require('../build/ja/'+scene+'.json'));
  if (/^[ACH]\d+$/.test(variant)) geo.tubeSpacing[variant[0]] /= Number(variant.slice(1))/100;
  if (variant==='phase') geo.supplyPhase=(geo.supplyPhase+0.5)%1;
  const fresh = new Set(), fromBag = new Set();
  let joined=0, inspired=0, dumped=0, bagged=0, bagCO2=0, bagOut=0, bagOutCO2=0;
  let scav=0, scavCO2=0, viaBag=0, direct=0, viaH=0, vt=0, reCO2=0, full=null, used;
  // 1〜15 呼吸を観測。対象の新鮮ガスはさらに 20 呼吸追う。
  const stop=geo.CYC*15;
  class Trace extends BlowerSim {
    get watch(){return this.n>=0 && this.t<stop;}
    add(fields){
      const p=super.add(fields);
      // 準備運転の開始時からバッグ内にいる粒には toRoom の履歴がない。
      if(p.st==='slot' && p.store==='g') fromBag.add(p.id);
      return p;
    }
    pickBagExit(){
      if (variant!=='uniform') return super.pickBagExit();
      const seats=this.seatedOf(this.gSlots);
      return seats.length ? this.pickWeighted(seats,()=>1) : -1;
    }
    spawnTime(k){
      if(variant!=='even') return super.spawnTime(k);
      return (k+this.g.supplyPhase)/this.FG-this.supply[this.supIdx(k)].L/this.g.SUP_V;
    }
    // 探索用。吸気でも Y から呼気側・NX へ戻す仮定。追加分はバッグへ流さない。
    flows(tc) {
      const f=super.flows(tc);
      if(variant==='insp' && tc<this.TI){
        for(const k of ['A','C','F','W']) f[k]+=2*this.circ*this.spc[k];
      }
      return f;
    }
    enterTube(p,nm,s){
      if(p.st==='sup' && this.watch){joined++;fresh.add(p.id);}
      if(p.st==='trans' && nm==='H' && this.watch){bagOut++;bagOutCO2+=+p.co2;}
      super.enterTube(p,nm,s);
    }
    toRoom(p,store,...args){
      if(store==='l'){
        if(fresh.delete(p.id)) inspired++;
        if(this.watch) vt++;
      } else {
        fromBag.add(p.id);
        if(this.watch){bagged++;bagCO2+=+p.co2;}
      }
      super.toRoom(p,store,...args);
    }
    startScavenging(p){
      if(fresh.delete(p.id)) dumped++;
      if(this.watch){scav++;scavCO2+=+p.co2;}
      super.startScavenging(p);
    }
    exitFar(p,over,f){
      const tube=p.tube;
      if(variant==='insp' && f.B>0){
        if(tube==='C'){
          fromBag.delete(p.id);
          if(p.co2 && this.watch) direct++;
          return this.enterTube(p,'F',over);
        }
        if(tube==='A' && this.rng.next()<1-(f.B/this.spc.B)/(f.A/this.spc.A))
          return this.enterTube(p,'C',over);
      }
      super.exitFar(p,over,f);
      if(tube==='A' && p.tube==='B' && p.co2 && this.watch) reCO2++;
      if(tube==='C'){
        fromBag.delete(p.id);
        if(p.tube==='F' && p.co2 && this.watch) direct++;
      }
    }
    exitNear(p,over){
      if(p.tube==='H' && p.co2 && this.watch){
        if(fromBag.has(p.id)) viaBag++; else viaH++;
      }
      super.exitNear(p,over);
    }
  }
  const s=new Trace(geo,seed);
  for(let i=1;i<=35;i++){
    s.seek(i*s.CYC);
    if(i===15){
      used=s.absorbed;
      assert.deepEqual(s.routes,{bag:viaBag,turn:viaH,direct},'表示と独立集計の不一致');
    }
    if(s.absUsed()>=0.999) full??=i;
  }
  assert.equal(joined,geo.FG_RATE*stop,'供給粒数');
  assert.equal(joined,inspired+dumped+fresh.size,'新鮮ガスの収支');
  for(const id of fresh) assert(s.byId.has(id),'行先不明の粒');
  assert.equal(reCO2,0,'最初の15呼吸で吸気側にCO₂粒が通過');
  return {scene,variant,seed,joined,inspired,dumped,pending:fresh.size,vt,bagged,bagCO2,bagOut,bagOutCO2,scav,scavCO2,viaBag,viaH,direct,used,full};
}
for(const variant of sweep?variants:['base']){
  for(const scene of ['blower','blowerLow']){
    for(const seed of sweep?Array.from({length:12},(_,i)=>i+1):[7]){
      const row=audit(scene,variant,seed);

      if(variant==='base' && scene==='blower' && seed===(sweep?1:7)) console.log(Object.keys(row).join(','));
      console.log(Object.values(row).join(','));
    }
  }
}
