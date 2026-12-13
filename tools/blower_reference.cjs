// SPDX-License-Identifier: MIT
// ブロワ式の分解能検査。Node.js のみ。図を動かすクラスから独立した体積収支。
// 体積の単位は表示上の1粒。管には濃度（供給ラベルと呼気由来の2成分）と体積を格納する。
'use strict';
const assert = require('node:assert/strict');
const {floor,round,min,abs,exp} = Math;
const clean = {tag:0,co2:0}, label = {tag:1,co2:0}, exhaled = {tag:0,co2:1};
function blend(a,va,b,vb) {
  if(!vb) return a;
  if(!va) return b;
  return {tag:(a.tag*va+b.tag*vb)/(va+vb),co2:(a.co2*va+b.co2*vb)/(va+vb)};
}
// 両端から出し入れする押し出し流れ。B・H は相が変わると流れが反転する。
class Tube {
  constructor(size, initial) {
    this.q=[{v:size,gas:initial}];
    this.head=0;
  }
  put(v,gas,reverse=false) {
    if(v<=0) return;
    const last=reverse?this.q[this.head]:this.q.at(-1);
    if(last && last.gas===gas) last.v+=v;
    else if(!reverse) this.q.push({v,gas});
    else if(this.head) this.q[--this.head]={v,gas};
    else {
      // 逆向きの流れで入口に層を大量に積む場合に、毎回配列全体を移動しない。
      this.head=Math.max(32,this.q.length);
      this.q=new Array(this.head).concat(this.q);
      this.q[--this.head]={v,gas};
    }
  }
  take(v,reverse=false) {
    if(!v) return clean;
    let total=0, gas=clean;
    while(v-total>1e-11) {
      if(this.head===this.q.length) throw Error('empty tube');
      const item=reverse?this.q.at(-1):this.q[this.head];
      const d=min(v-total,item.v);
      gas=blend(gas,total,item.gas,d); total+=d; item.v-=d;
      if(item.v<1e-12) {
        if(reverse) this.q.pop();
        else this.head++;
      }
    }
    if(this.head>4096 && this.head*2>this.q.length){
      this.q=this.q.slice(this.head); this.head=0;
    }
    return gas;
  }
  sum(k) {
    let n=0;
    for(let i=this.head;i<this.q.length;i++) n+=this.q[i].v*(k?this.q[i].gas[k]:1);
    return n;
  }
}
const near=(a,b,label)=>{if(abs(a-b)>1e-7) throw Error(label+' '+a+' != '+b);};
function run(g,{div=1,phase=0.5,mode='fine',hz=120,watch=15,stop=35,warm=6,mix=1,diagnostics=false,spillAt=g.tubeCapacity.H}={}) {
  assert(g.kind==='blower' && !g.manual && g.CIRC>0);
  // 吸気の循環分は Y で分け、呼気側 C から全量を F へ戻す。細分計算でも、吸気から呼気へ端数を持ち越す。
  const ci=g.inspCirc??0;
  assert(Number.isFinite(ci) && ci>=0 && (ci===0 || mode!=='pulse'));
  assert(['fine','pulse','continuous'].includes(mode));
  assert(Number.isInteger(div)&&div>0&&Number.isInteger(hz)&&hz>0&&phase>=0&&phase<1);
  assert(stop>=watch&&watch>0 && [warm,stop,watch].every(Number.isInteger) && warm>=0);
  assert(mix>=0 && mix<=1 && (mode==='continuous'||(mix===1&&!diagnostics)));
  const {VT_P:vt,FG_RATE:fg,TI:ti,CYC:cyc,CIRC:c,tubeCapacity:cap}=g;
  const {tEnd,tau}=g.exhale, norm=1-exp(-tEnd/tau);
  const cont=mode==='continuous', pulse=mode==='pulse';
  const dt=1/(hz*(cont?1:div)), nI=round(ti/dt), nE=round((cyc-ti)/dt);
  const tubes=Object.fromEntries(Object.entries(cap).map(([key,n])=>[key,new Tube(n,'BCH'.includes(key)?exhaled:clean)]));
  // H のうち、吸収装置側の分岐から排出分岐までが spillAt。残りはバッグ専用の往復区間。
  assert(spillAt>=0 && spillAt<=cap.H && (spillAt===cap.H || cont));
  const {A,B,C,F,W}=tubes;
  const H=spillAt ? new Tube(spillAt,exhaled) : null;
  const distal=spillAt<cap.H ? new Tube(cap.H-spillAt,exhaled) : null;
  const capacities={...cap,H:spillAt};
  if(H) tubes.H=H; else delete tubes.H;
  if(distal){ tubes.distal=distal; capacities.distal=cap.H-spillAt; }
  let bagV=g.NG_FULL, bag=exhaled;
  // バッグの口は配列の末尾。mix は呼気終了時に全体の平均に近づける割合。
  // 1 は従来と同じ完全混合、0 は入口側から逆順に引く非混合の極限。
  const layers=mix===1 ? null : new Tube(bagV,bag);
  const bagMass=k=>layers?layers.sum(k):bagV*bag[k];
  const expiredStock=()=>Object.values(tubes).reduce((s,t)=>s+t.sum('co2'),0)+bagMass('co2');
  const stats={inspLoad:0,bagLoad:0,turnLoad:0,directLoad:0,ventLoad:0,generated:0,stockDelta:0,
               lastLoad:0,lastVent:0,peakVentAt:0,fullAt:0,maxBalanceError:0,
               ventProfile:Array(80).fill(0),firstVentAt:null,lastVentAt:null};
  if(diagnostics) assert(vt-fg*ti>cap.H && vt>cap.B && g.NG_FULL>=vt-fg*ti);
  const stock=()=>Object.values(tubes).reduce((s,t)=>s+t.sum(),0)+bagV;
  const stock0=stock();
  let supplied=0, joined=0, inspired=0, dumped=0, scav=0, load=0, circulation=0;
  let caseVt=0, maxVtError=0, maxStockError=0;
  // 細分時は供給間隔と時間刻みも同率で縮小。pulse は管だけを細分し、入口では1粒ずつ入れる対照。
  const srcScale=pulse?1:div;
  // 位相0は同じ周期境界で二重に供給しないよう、右端に含める。
  const shift=phase===0 ? 1 : phase;
  const count=(v,r=0.5)=>cont?v:floor(v*div+r+1e-9)/div;
  for(let breath=-warm;breath<stop;breath++){
    const startMass=diagnostics?expiredStock():0;
    let delivered=0, removed=0, spill=0, peak=-1, filled=false;
    const observe=breath>=0&&breath<watch;
    const offset=breath*(ci*ti+c*(cyc-ti))*div+0.5;
    let supplyN=0, lung=0, vented=0, returned=0;
    for(const insp of [true,false]){
      let prevB=0, prevH=0, prevA=0, prevC=0, prevF=0, routed=0;
      const steps=insp?nI:nE;
      const start=offset+(insp?0:ci*ti*div);
      const carry=start-floor(start);
      const lastA=count(vt+ci*ti,carry);
      const lastC=count(vt+(fg+c)*(cyc-ti),carry);
      for(let i=1;i<=steps;i++){
        const t=i*dt, time=insp?t:ti+t;
        const volB=insp?vt*t/ti:vt*(1-exp(-min(t,tEnd)/tau))/norm;
        const volH=insp?(vt/ti-fg)*t:volB+fg*t;
        const volQ=(insp?ci:c)*t;
        const b=count(volB), h=count(volH);
        const a=count((insp?volB:fg*t)+volQ,carry);
        const cc=insp?count(volQ,carry):count(volH+volQ,carry);
        const f=count(insp?volH+volQ:volQ,carry);
        const src=cont?fg*time:floor(time*fg*srcScale+1-shift+1e-10)/srcScale;
        const ds=src-supplyN, db=b-prevB, dh=h-prevH, da=a-prevA, dc=cc-prevC, df=f-prevF;
        prevB=b;prevH=h;prevA=a;prevC=cc;prevF=f;supplyN=src;
        if(!(ds||db||dh||da||dc||df)) continue;
        // 同じ刻みで管を二度通さないよう全出口を先に確定。
        const ax=A.take(da), bx=B.take(db,!insp), cx=C.take(dc);
        const hx=H ? H.take(dh,insp) : (insp ? distal.take(dh,true) : cx);
        const fx=F.take(df), wx=W.take(df);
        if(observe) joined+=ds;
        if(cont) A.put(df+ds,blend(wx,df,observe?label:clean,ds));
        else { A.put(df,wx); A.put(ds,observe?label:clean); }
        W.put(df,fx);
        if(insp){
          // 連続流では同時、細分した粒では A の出口を通った時点で Y の分岐を決める。
          // C の出口は C 自身の積算流量で進める。相の端で双方の通過量を照合する。
          let side=0;
          if(ci){
            if(cont){
              near(da,db+dc,'吸気 Y 分岐');
              near(df,dh+dc,'吸気 F 合流');
              side=dc;
            } else {
              const due=a===lastA?count(ci*ti,carry):cc;
              if(da && due>routed+1e-9) side=da;
            }
            C.put(side,ax);
            routed+=side;
          }
          B.put(da-side,ax);
          lung+=db;
          inspired+=db*bx.tag;
          // 肺胞への初回流入でラベルを回収。呼気はすべて CO₂ ありとして戻す。
          const fromBag=layers?layers.take(dh,true):bag;
          if(H) H.put(dh,distal?distal.take(dh,true):fromBag,true);
          if(distal) distal.put(dh,fromBag,true);
          bagV-=dh;
          if(diagnostics){
            // H に最初から残る分だけが、バッグに入らずに折り返す。
            const turn=Math.min(dh,Math.max(0,cap.H-(h-dh)));
            delivered+=db*bx.co2;
            removed+=dh*hx.co2+dc*cx.co2;
            if(observe){
              stats.inspLoad+=dc*cx.co2;
              stats.directLoad+=dc*cx.co2;
            }
            if(observe){
              stats.turnLoad+=turn*hx.co2;
              stats.bagLoad+=(dh-turn)*hx.co2;
            }
          }
          if(observe) load+=dh*hx.co2+dc*cx.co2;
          const inlet=ci?blend(hx,dh,cx,dc):hx;
          F.put(dh+dc,{tag:inlet.tag,co2:0});
        } else {
          B.put(db,exhaled,true);
          if(cont) C.put(da+db,blend(ax,da,bx,db));
          else { C.put(da,ax); C.put(db,bx); }
          let side=df;
          if(!cont) {
            const due=cc===lastC?count(c*(cyc-ti),carry):f;
            side=dc && due>routed+1e-9?dc:0;
          }
          routed+=side;
          if(observe) load+=side*cx.co2;
          F.put(side,{tag:cx.tag,co2:0});
          if(H) H.put(dc-side,cx);
          const fill=min(dh,Math.max(0,g.NG_FULL-bagV));
          // 満杯後はバッグ側の区間に流れない。排出するのは分岐に届いた hx。
          const incoming=distal?distal.take(fill):hx;
          if(distal) distal.put(fill,hx);
          if(layers) layers.put(fill,incoming);
          else bag=blend(bag,bagV,incoming,fill);
          bagV+=fill;
          if(diagnostics){
            removed+=side*cx.co2;
            spill+=(dh-fill)*hx.co2;
            if(observe) stats.directLoad+=side*cx.co2;
            if(breath===watch-1){
              if(!filled && bagV>=g.NG_FULL-1e-9){
                stats.fullAt=t-dt+dt*fill/dh; filled=true;
              }
              const rate=(dh-fill)*hx.co2/dt;
              stats.ventProfile[Math.floor((i-1)*80/steps)]+=(dh-fill)*hx.co2;
              if(rate>1e-8){
                if(stats.firstVentAt===null) stats.firstVentAt=Math.max(stats.fullAt,t-dt);
                stats.lastVentAt=t;
              }
              if(rate>peak){peak=rate;stats.peakVentAt=t-dt/2;}
            }
          }
          dumped+=(dh-fill)*hx.tag; vented+=dh-fill;
          returned+=db;
        }
      }
      const expected=count(insp?ci*ti:c*(cyc-ti),carry);
      near(routed,expected,'相別循環量');
      if(insp) {
        near(routed,prevC,'吸気 C 出口');
        near(prevA,prevB+routed,'吸気 Y 総量');
        near(prevF,prevH+prevC,'吸気 F 総量');
      }
      circulation+=routed;
    }
    if(layers){
      near(layers.sum(),bagV,'バッグ層の総量');
      if(mix>0){
        const avg={tag:layers.sum('tag')/bagV,co2:layers.sum('co2')/bagV};
        for(let j=layers.head;j<layers.q.length;j++){
          const item=layers.q[j];
          item.gas=blend(item.gas,1-mix,avg,mix);
        }
      }
    }
    if(diagnostics){
      const change=expiredStock()-startMass;
      const generated=returned-delivered;
      near(generated,removed+spill+change,'呼気由来量の収支');
      stats.maxBalanceError=Math.max(stats.maxBalanceError,abs(generated-removed-spill-change));
      if(observe){
        stats.generated+=generated; stats.ventLoad+=spill; stats.stockDelta+=change;
        stats.lastLoad=removed; stats.lastVent=spill;
      }
    }
    near(lung,vt,'肺胞流入'); near(returned,vt,'呼気'); near(supplyN,fg*cyc,'供給');
    near(vented,supplyN,'排出'); near(bagV,g.NG_FULL,'バッグ');
    maxStockError=Math.max(maxStockError,abs(stock()-stock0));
    near(stock(),stock0,'総量');
    for(const [key,t] of Object.entries(tubes)) near(t.sum(),capacities[key],key);
    if(breath>=0){
      maxVtError=Math.max(maxVtError,abs(lung-vt));
      supplied+=supplyN; scav+=vented; caseVt+=lung;
    }
  }
  const pending=Object.values(tubes).reduce((sum,t)=>sum+t.sum('tag'),0)+bagMass('tag');
  near(joined,watch*cyc*fg,'ラベル供給');near(joined,inspired+dumped+pending,'ラベル収支');
  near(scav,supplied,'排出総数');near(caseVt,stop*vt,'換気総数');
  if(diagnostics){
    near(stats.lastVent,stats.ventProfile.reduce((a,b)=>a+b,0),'排出時刻の内訳');
    near(load,stats.bagLoad+stats.turnLoad+stats.directLoad,'吸収装置への経路');
    near(stats.generated,load+stats.ventLoad+stats.stockDelta,'観察期間の収支');
  }
  const circ=(stop+warm)*(ci*ti+c*(cyc-ti));
  assert(abs(circulation-circ)<=(cont?1e-7:1/div+1e-7));
  return {mode,div:cont?0:div,hz:1/dt,phase:cont?'':phase,joined,inspired,dumped,pending,
    arrivalPct:100*inspired/joined,load,maxVtError,maxStockError,...(diagnostics?stats:{})};
}
module.exports={run};

if(require.main===module) {
  let head=true;
  for(const scene of ['blower','blowerLow']){
    const geo=require('../build/ja/'+scene+'.json');
    const emit=options=>{
      const row={scene, ...run(geo,options)};
      if(head){ console.log(Object.keys(row).join(',')); head=false; }
      console.log(Object.values(row).join(','));
    };
    for(const hz of [120,240,480,960,1920]) emit({mode:'continuous',hz});
    for(const div of [1,2,4,8,16,32,64,128,256]){
      for(const mode of ['fine','pulse']){
        for(let i=0;i<16;i++) emit({mode,div,phase:(i+0.5)/16});
      }
    }
  }
}
