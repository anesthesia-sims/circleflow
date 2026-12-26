// SPDX-License-Identifier: MIT
// ブロワ式の粒の収支と感度分析。./build.sh の後 node tools/blower_audit.cjs [--sweep | --phases]
// 実機の濃度や流量の推定には使わない。教材と同じクラスを継承し、観測は外部の集合に記録する。
'use strict';
const assert = require('node:assert/strict');
global.window = global;
require('../src/sim_common.js');
require('../src/sim_blower.js');
const sweep = process.argv.includes('--sweep');
const phases = process.argv.includes('--phases');
assert(!(phases && sweep),'--sweep と --phases は別々に実行してください');
const variants = ['base','uniform','A80','A120','C80','C120','H80','H120','even','phase','insp'];
function audit(scene, variant, seed) {
  const geo = structuredClone(require('../build/ja/'+scene+'.json'));
  if (/^[ACH]\d+$/.test(variant)) {
    const key=variant[0];
    geo.tubeCapacity[key]=Math.round(geo.tubeCapacity[key]*Number(variant.slice(1))/100);
  }
  if (phases) geo.supplyPhase=variant;
  if (variant==='phase') geo.supplyPhase=(geo.supplyPhase+0.5)%1;
  if(variant==='insp') geo.inspCirc=geo.inspCircOption;
  const fresh = new Set(), fromBag = new Set();
  let joined=0, inspired=0, dumped=0, bagged=0, bagCO2=0, bagOut=0, bagOutCO2=0;
  let scav=0, scavCO2=0, viaBag=0, direct=0, viaH=0, vt=0, reCO2=0, full=null, used;
  let supplied=0, exhausted=0, toLung=0, fromLung=0, fromBagTube=0, toBagTube=0, circulated=0, toAirway=0;
  let inspY=0, inspReturn=0;
  let maxVtError=0, maxCircError=0;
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
    pickExit(store){
      if (variant!=='uniform' || store!=='g') return super.pickExit(store);
      const seats=this.takenSeats(store);
      return seats.length ? this.pickWeighted(seats,()=>1) : -1;
    }
    spawnTime(k){
      if(variant!=='even') return super.spawnTime(k);
      return (k+this.g.supplyPhase)/this.FG-this.supply[this.supIdx(k)].L/this.g.SUP_V;
    }
    enterTube(p,nm,s){
      if(this.n>=0){
        if(p.st==='sup') supplied++;
        if(this.n%this.STEPS_PER_CYC < this.STEPS_PER_CYC*this.TI/this.CYC && p.st==='tube'){
          if(p.tube==='A' && nm==='C') inspY++;
          if(p.tube==='C' && nm==='F') inspReturn++;
        }
        if(p.tube==='C' && p.st==='tube'){
          if(nm==='F') circulated++;
          else if(nm==='H') toBagTube++;
        }
        if(p.tube==='A' && nm==='B') toAirway++;
      }
      if(p.st==='sup' && this.watch){joined++;fresh.add(p.id);}
      if(p.st==='trans' && nm==='H' && this.watch){bagOut++;bagOutCO2+=+p.co2;}
      super.enterTube(p,nm,s);
    }
    toRoom(p,store,...args){
      if(store==='l'){
        if(this.n>=0) toLung++;
        if(fresh.delete(p.id)) inspired++;
        if(this.watch) vt++;
      } else {
        fromBag.add(p.id);
        if(this.watch){bagged++;bagCO2+=+p.co2;}
      }
      super.toRoom(p,store,...args);
    }
    startScavenging(p){
      if(this.n>=0) exhausted++;
      if(fresh.delete(p.id)) dumped++;
      if(this.watch){scav++;scavCO2+=+p.co2;}
      super.startScavenging(p);
    }
    exitFar(p,over,f){
      const tube=p.tube;
      super.exitFar(p,over,f);
      if(tube==='A' && p.tube==='B' && p.co2 && this.watch) reCO2++;
      if(tube==='C'){
        fromBag.delete(p.id);
        if(p.tube==='F' && p.co2 && this.watch) direct++;
      }
    }
    exitNear(p,over){
      if(this.n>=0){
        if(p.tube==='B') fromLung++;
        if(p.tube==='H') fromBagTube++;
      }
      if(p.tube==='H' && p.co2 && this.watch){
        if(fromBag.has(p.id)) viaBag++; else viaH++;
      }
      super.exitNear(p,over);
    }
  }
  const s=new Trace(geo,seed);
  const inventory=()=>s.particles.filter(p=>p.st!=='sup' && p.st!=='scav').length;
  const stock=inventory();
  for(let i=1;i<=35;i++){
    const previous=toLung;
    s.seek(i*s.CYC);
    const label=scene+' '+variant+' seed='+seed+' breath='+i;
    maxVtError=Math.max(maxVtError,Math.abs(toLung-previous-geo.VT_P));
    const expected=i*(geo.CIRC*(s.CYC-s.TI)+(geo.inspCirc||0)*s.TI);
    maxCircError=Math.max(maxCircError,Math.abs(circulated-expected));
    assert.equal(maxVtError,0,label+' 1回換気粒数');
    assert(maxCircError<=0.5+1e-8,label+' 循環の累積丸め誤差');
    assert.equal(inspY,s.inspPassed,label+' Y→C');
    assert.equal(inspY,inspReturn,label+' 吸気循環の入口・出口');
    if(i===25) assert.equal(inspY,Math.round((geo.inspCirc||0)*s.TI*i),label+' 25呼吸の吸気循環');
    assert.equal(fromLung,toLung,label+' 気管→呼気側');
    assert.equal(toAirway,toLung,label+' 吸気側→気管');
    assert.equal(fromBagTube,i*(geo.VT_P-geo.FG_RATE*s.TI),label+' H→F');
    assert.equal(toBagTube,i*(geo.VT_P+geo.FG_RATE*(s.CYC-s.TI)),label+' C→H');
    assert.equal(inventory(),stock+supplied-exhausted,label+' 在庫');
    assert.equal(s.byId.size,s.particles.length,label+' 粒のID');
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
  return {scene,variant,seed,joined,inspired,dumped,pending:fresh.size,vt,bagged,bagCO2,bagOut,bagOutCO2,scav,scavCO2,viaBag,viaH,direct,used,full,maxVtError,maxCircError:+maxCircError.toFixed(8),circulated,supplied,exhausted,inspY,inspReturn};
}
const cases = process.argv.includes('--inspiration') ? ['base','insp'] : phases ? Array.from({length:16},(_,k)=>(k+0.5)/16) : sweep ? variants : ['base'];
const seeds = sweep ? Array.from({length:12},(_,i)=>i+1) : [7];
let header=true;
for(const variant of cases){
  for(const scene of ['blower','blowerLow']){
    for(const seed of seeds){
      const row=audit(scene,variant,seed);
      if(header){console.log(Object.keys(row).join(','));header=false;}
      console.log(Object.values(row).join(','));
    }
  }
}
