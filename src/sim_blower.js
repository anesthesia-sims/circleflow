/* SPDX-License-Identifier: MIT
 * CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
 */
/* ブロワ（タービン）式回路（Dräger Perseus 型）のガスの粒シミュレーション（ブラウザ実行時。1.6.0、2026-11-05）
 *
 * ピストン式（sim_piston.js）の用手換気の枝と同じ決まりで動かす。違うのは回路のつながり：
 *  - 管：A 吸気側（新鮮ガスの入口 → 吸気弁 → Y）、B 気管（死腔）、C 呼気側（Y → 呼気弁 → PEEP/Pmax 弁 → 分岐 NX）、
 *        F 吸収装置側（NX → 吸収装置 → ブロワの入口）、W ブロワ（入口 → ファンの中 → 出口 → 新鮮ガスの入口）、
 *        H 呼吸バッグ側（NX → APL 弁の分岐）、S 余剰ガス
 *  - 部屋：呼吸バッグ（g）、肺胞（l）。「よく混ざる部屋」で、粒は固定の席に座る。シリンダーはない
 *  - 場面：吸気（0〜TI）ブロワ（用手換気では手）が呼吸バッグのガスを吸収装置とブロワを通して引き、新鮮ガスと合わさって患者へ。
 *    新鮮ガス・デカップリング弁がないので吸気中の新鮮ガスも患者へ届くが、実機は流量センサーで換気量を一定に保つので、
 *    バッグから引く量は VT_P から吸気中の新鮮ガスを引いた分（一定の速さ）。
 *    呼気（TI〜周期の終わり）PEEP/Pmax 弁が開き、呼気はバッグへ。呼気中の新鮮ガスの向きは下記のとおり。
 *    バッグが満杯（NG_FULL）になると、入ってきたガスは APL バイパス弁（用手換気では APL 弁）から余剰ガス排出装置へ
 *  - 循環流（1.6.1）：人工呼吸では呼気中もブロワがゆっくり回り、約 0.6 L/分（CIRC ≒ 0.26 粒/秒）を吸気弁から回路に一周させる。新鮮ガスは
 *    ブロワの下流で加わるので逆流せず、この流れに乗って吸気側の管 A から Y ピースへ進み、呼気と合流して C → 分岐 NX へ。NX では循環流のぶん
 *    だけが吸収装置（F）へ、残り（呼気＋新鮮ガス）がバッグ（H）へ（積算流量の端数を次の呼吸に持ち越す）。用手換気では低速回転を描くが循環流の計算は省き、
 *    新鮮ガスはブロワと吸収装置を逆に通ってバッグへ（1.6.0 までの形）
 *  - 部屋から出る粒の予定・吸収剤・圧の均し・新鮮ガスの到着のずらし（supplyPhase）・交換の記録はピストン式と同じ
 */
(function () {
  "use strict";

  const { mulberry32, Poly, along, pathLen, interp, hexRGB, DT, WARM_CYCLES, LEAD, MIN_TRIP, RELAX_MIN, RELAX_V, C_FRESH, C_CO2, simText, SimBase } = window.CircleFlowSim;
  const TUBES = ["A", "B", "C", "F", "W", "H"];

  class BlowerSim extends SimBase {
    constructor(geo, seed) {
      super();
      this.g = geo;
      this.seed = seed || 7;
      this.tubes = {};
      for (const k of Object.keys(geo.tubes)) this.tubes[k] = new Poly(geo.tubes[k]);
      this.supply = geo.supply.map(p => new Poly(p));
      this.CYC = geo.CYC; this.TI = geo.TI;
      this.SP = geo.SP;
      this.spc = {};
      for (const k of TUBES) this.spc[k] = geo.SP * ((geo.tubeSpacing || {})[k] || 1);
      this.FG = geo.FG_RATE;
      this.VT = geo.VT_P;
      this.manual = !!geo.manual;
      this.vbag = (this.VT - this.FG * this.TI) / this.TI;  // 吸気でバッグから引く量（粒/秒）
      this.inspCirc = geo.inspCirc || 0;                    // 「吸気中も循環」の比較用。標準では 0
      this.circ = geo.CIRC || 0;                              // 呼気中の循環流（粒/秒。用手換気は 0）
      this.STEPS_PER_CYC = Math.round(this.CYC / DT);
      this.gSlotDef = geo.bag.slots;
      this.lSlotDef = geo.lung.slots;
      this.hilum = geo.lung.hilum;
      this.tau = geo.exhale.tau; this.tEnd = geo.exhale.tEnd;
      this.exNorm = 1 - Math.exp(-this.tEnd / this.tau);
      const ab = geo.absorber;
      this.absRows = ab.rows; this.absCap = ab.cap; this.absSpread = ab.spread;
      this.absFresh = hexRGB(ab.fresh); this.absUsedC = hexRGB(ab.used);
      this.swaps = [];
      this.tracked = null;
      this.trail = [];
      this.reset();
    }

    // ---------- 時刻と場面 ----------
    get t() { return this.n * DT; }
    tc(t) { const c = this.CYC; return ((t % c) + c) % c; }
    phase(tc) { return tc < this.TI ? "i" : "e1"; }
    phaseStart(ph) { return { i: 0, e1: this.TI }[ph]; }

    exhFrac(dt) {
      if (dt <= 0) return 0;
      if (dt >= this.tEnd) return 1;
      return (1 - Math.exp(-dt / this.tau)) / this.exNorm;
    }
    exRate(dt) {
      if (dt < 0 || dt >= this.tEnd) return 0;
      return this.vtAct * Math.exp(-dt / this.tau) / (this.tau * this.exNorm);
    }
    lungScale(tc) {
      const L = this.g.lung;
      return L.s0 + (L.s1 - L.s0) * (this.lungVol(tc) - this.g.LUNG_MIN) / this.VT;
    }

    /** 各管の流れの速さ（px/s、＋は管の向き） */
    flows(tc) {
      const s = this.spc, FG = this.FG;
      if (this.phase(tc) === "i") {                           // 吸気：バッグ → 吸収装置 → ブロワ → 新鮮ガスと合流 → 患者
        const v = this.vbag, c = this.inspCirc;
        return { A: (v + FG + c) * s.A, B: (v + FG) * s.B, C: c * s.C, F: (v + c) * s.F, W: (v + c) * s.W, H: -v * s.H };
      }
      const ex = this.exRate(tc - this.TI), c = this.circ;
      if (!c) return { A: 0, B: -ex * s.B, C: ex * s.C, F: -FG * s.F, W: -FG * s.W, H: (ex + FG) * s.H };   // 用手換気：新鮮ガスはブロワと吸収装置を逆に通ってバッグへ
      // 人工呼吸：循環流 c がブロワ → 吸気弁 → Y → 呼気側と一周し、新鮮ガスはそれに乗って Y へ。NX で c だけが吸収装置へ戻り、呼気＋新鮮ガスはバッグへ
      return { A: (c + FG) * s.A, B: -ex * s.B, C: (ex + c + FG) * s.C, F: c * s.F, W: c * s.W, H: (ex + FG) * s.H };
    }

    // ---------- 席の位置 ----------
    bagScale(tc) { const b = this.g.bag; return interp(b.keyT, b.keyS, tc); }
    gSlotXY(idx, tc) {
      const [x, y] = this.gSlotDef[idx], [px, py] = this.g.bag.pivot;
      const sc = this.bagScale(tc === undefined ? this.tc(this.t) : tc);
      return [px + (x - px) * sc, py + (y - py) * sc];
    }
    lSlotXY(idx, tc) {
      const [x, y] = this.lSlotDef[idx], [hx, hy] = this.hilum;
      const sc = this.lungScale(tc === undefined ? this.tc(this.t) : tc);
      return [hx + (x - hx) * sc, hy + (y - hy) * sc];
    }
    slotXY(store, idx, tc) { return store === "g" ? this.gSlotXY(idx, tc) : this.lSlotXY(idx, tc); }

    // ---------- 初期化 ----------
    reset() {
      const g = this.g;
      this.rng = mulberry32(this.seed);
      this.particles = [];
      this.byId = new Map();
      this.nextId = 1;
      this.gSlots = new Array(this.gSlotDef.length).fill(null);
      this.lSlots = new Array(this.lSlotDef.length).fill(null);
      this.relL = []; this.relG = [];
      this.planned = { i: false, e1: false };
      this.vtAct = this.VT;
      this.absUse = new Array(this.absRows.length).fill(0);
      this.absorbed = 0;
      // 表示開始からの累計。吸収剤の交換には連動させない。用手換気は逆流するため対象外。
      this.inspPassed = 0;
      this.routes = this.manual ? null : { bag: 0, turn: 0, direct: 0 };
      this.routed = 0;
      this.lastPhase = null;
      this.aplStart = null;
      this.checkpoints = new Map();
      this.trail = [];
      const t0 = -WARM_CYCLES * this.CYC;
      this.n = Math.round(t0 / DT);
      const co2Init = { A: () => false, B: () => true, C: () => true, F: s => s < g.absD[0], W: () => false, H: () => true };
      for (const nm of TUBES) {
        const L = this.tubes[nm].L, sp = this.spc[nm], n = this.manual ? Math.floor(L / sp) : g.tubeCapacity[nm];
        for (let i = 0; i < n; i++) {
          const pos = (i + 0.5) * (this.manual ? sp : L / n);
          this.add({ st: "tube", tube: nm, s: pos, co2: co2Init[nm](pos) });
        }
      }
      for (let i = 0; i < Math.round(g.bag.keyN[0]); i++) {
        const idx = this.pickBagEntry();
        const p = this.add({ st: "slot", store: "g", slot: idx, co2: true }); this.gSlots[idx] = p.id;
      }
      for (let i = 0; i < g.LUNG_MIN; i++) {
        const idx = this.pickLungEntry();
        const p = this.add({ st: "slot", store: "l", slot: idx, co2: true }); this.lSlots[idx] = p.id;
      }
      const Lmax = Math.max(...this.supply.map(p => p.L));
      this.setNextKs((t0 - Lmax / g.SUP_V) * this.FG - (g.supplyPhase || 0));
      this.spawnSupply();
      while (this.n < 0) this.step();
      this.saveCheckpoint();
    }

    // ---------- 供給路（ピストン式と同じ） ----------
    spawnTime(k) {
      return (k + (this.g.supplyPhase || 0)) / this.FG - this.supply[(k & 1) ? 1 : 2].L / this.g.SUP_V;
    }
    spawnSupply() {
      const t = this.t;
      for (const par of [0, 1]) {
        while (this.spawnTime(this.nextKs[par]) <= t + 1e-9) {
          const k = this.nextKs[par]; this.nextKs[par] += 2;
          const path = this.supply[this.supIdx(k)];
          const s = (t - this.spawnTime(k)) * this.g.SUP_V;
          if (s < path.L) this.add({ st: "sup", sup: this.supIdx(k), s, k, kind: par ? "N2O" : "O2", co2: false });
        }
      }
    }
    supIdx(k) { return [0, 1, 2, 3, 2, 1][((k % 6) + 6) % 6]; }
    setNextKs(k0) { k0 = Math.ceil(k0); this.nextKs = [k0 + (k0 & 1), k0 + 1 - (k0 & 1)]; }

    // ---------- 席の選び方 ----------
    freeOf(slots) { const a = []; slots.forEach((v, i) => { if (v === null) a.push(i); }); return a; }
    seatedOf(slots) { const a = []; slots.forEach((v, i) => { if (v !== null && this.byId.get(v).st === "slot") a.push(i); }); return a; }
    bagMouthDist(i) { const [x, y] = this.gSlotDef[i], [mx, my] = this.g.nodes.BAGM; return Math.hypot(x - mx, y - my); }
    pickBagEntry() { const f = this.freeOf(this.gSlots); return f.length ? this.pickWeighted(f, i => 1 / (this.bagMouthDist(i) + 15)) : -1; }
    pickBagExit() { const o = this.seatedOf(this.gSlots); return o.length ? this.pickWeighted(o, i => 1 / (this.bagMouthDist(i) + 15)) : -1; }
    pickLungEntry() {
      const free = this.freeOf(this.lSlots), LG = this.g.nodes.LG;
      if (!free.length) return -1;
      return this.pickWeighted(free, i => { const [x, y] = this.lSlotXY(i); return 1 / Math.pow(Math.hypot(x - LG[0], y - LG[1]) + 8, 2); });
    }
    pickLungExit() {
      const occ = this.seatedOf(this.lSlots);
      if (!occ.length) return -1;
      return this.pickWeighted(occ, i => Math.pow(this.byId.get(this.lSlots[i]).age + 1, 2));
    }
    countOf(slots) { return slots.reduce((n, v) => n + (v !== null ? 1 : 0), 0); }
    bagCount() { return this.countOf(this.gSlots); }
    lungCount() { return this.countOf(this.lSlots); }

    // ---------- 管の出入り ----------
    enterTube(p, nm, s) {
      // 呼気側 C から H に入った粒は、バッグに届かず次の吸気で折り返すこともある。
      // F の入口で数える。色が変わる吸収剤の位置までの移動時間があるため、吸収数とは異なる。
      if (this.routes) {
        if (nm === "H") p.fromBag = p.st === "trans";
        if (nm === "F") {
          const route = p.tube === "C" ? "direct" : p.fromBag ? "bag" : "turn";
          if (this.n >= 0 && p.co2) this.routes[route]++;
          delete p.fromBag;
        }
      }
      p.st = "tube"; p.tube = nm; p.s = s;
      delete p.path; delete p.dest;
    }
    toRoom(p, store, idx, path, speed) {
      ({ g: this.gSlots, l: this.lSlots })[store][idx] = p.id;
      this.startTransit(p, path, speed, { type: "slot", store, slot: idx });
    }

    exitFar(p, over, F) {
      const g = this.g, nd = g.nodes, tc = this.tc(this.t);
      switch (p.tube) {
        case "A":
          // 吸気中に Y から呼気側へ分かれる粒だけを数える。C の出口を通るのは別の粒。
          if (F.B > 0 && F.side && this.n >= 0) this.inspPassed++;
          this.enterTube(p, F.B > 0 && !F.side ? "B" : "C", over);
          break;
        case "B": {                                                   // 肺胞へ
          const idx = this.pickLungEntry();
          if (idx < 0) { p.s = this.tubes.B.L; break; }
          p.co2 = true;
          this.toRoom(p, "l", idx, [nd.LG, this.lSlotXY(idx)], Math.max(Math.abs(F.B), 60));
          break;
        }
        case "C":  // 用手換気では常に H。人工呼吸では積算した循環流の分だけ F へ。
          this.enterTube(p, F.side ? "F" : "H", over); break;
        case "F": this.enterTube(p, "W", over); break;               // 吸収装置を抜けてブロワへ
        case "W": this.enterTube(p, "A", over); break;               // ブロワを抜けて吸気側へ（新鮮ガスの入口で合流）
        case "H": {                                                   // 呼吸バッグへ。満杯なら余剰ガス排出装置へ
          if (this.bagCount() < g.NG_FULL) {
            const idx = this.pickBagEntry();
            this.toRoom(p, "g", idx, [nd.APL, nd.BAGM, this.gSlotXY(idx, tc)], Math.max(Math.abs(F.H), 60));
          } else {
            this.startScavenging(p); p.s = over * (g.SCAV_V / Math.max(F.H, 1));
          }
          break;
        }
      }
    }
    exitNear(p, over) {
      switch (p.tube) {
        case "B": this.enterTube(p, "C", over); break;
        case "F": this.enterTube(p, "H", over); break;        // 逆流してきた新鮮ガスはバッグへ
        case "W": this.enterTube(p, "F", this.tubes.F.L - over); break;   // ブロワを逆に抜けて吸収装置へ
        case "H": this.enterTube(p, "F", over); break;        // バッグのガスは吸収装置へ
      }
    }

    // ---------- 部屋から出る粒の予定（ピストン式の用手換気と同じ） ----------
    farGapAt(nm, dt) {
      const v = this.flows(this.tc(this.t))[nm], L = this.tubes[nm].L;
      let smax = -Infinity, leaving = 0;
      for (const p of this.particles) if (p.st === "tube" && p.tube === nm) {
        const s = p.s + v * dt;
        if (s > L) leaving++; else if (s > smax) smax = s;
      }
      return { gap: smax === -Infinity ? Infinity : L - smax, leaving };
    }
    planCount(sp, D, gap0, nAvail) {
      const V1 = Math.max(0, sp - Math.min(gap0, sp));
      const nDisp = Math.floor((D - V1) / sp + 1e-9) + 1;
      return { V1, n: Math.max(0, Math.min(nAvail, nDisp)) };
    }
    planLung(tPhase, gap0, nIn) {
      const sp = this.spc.B, out = [];
      this.vtAct = Math.max(1, nIn);
      const D = this.vtAct * sp;
      const { V1, n } = this.planCount(sp, D, gap0, nIn);
      for (let k = 1; k <= n; k++) {
        const f = (V1 + (k - 1) * sp) / D;
        const dt = f >= 1 ? this.tEnd : -this.tau * Math.log(1 - f * this.exNorm);
        out.push(tPhase + dt + DT);
      }
      return out;
    }
    /** 吸気：ブロワ（用手換気では手）が呼吸バッグから一定の速さで引く */
    planBag(tPhase, gap0, nAvail) {
      const sp = this.spc.H, v = this.vbag * sp, out = [];
      const { V1, n } = this.planCount(sp, v * this.TI, gap0, nAvail);
      for (let k = 1; k <= n; k++) out.push(tPhase + (V1 + (k - 1) * sp) / v + DT);
      return out;
    }
    // 人工呼吸では管端を通る時刻を、呼吸相ごとの積算量が半整数になる点にそろえる。
    // 肺胞・バッグの中の粒は、その時刻に管の入口に着くよう先に動き出す。
    planAutomatic(ph, tPhase) {
      if (ph === 'i') {
        this.relL = Array.from({length: this.VT}, (_, j) =>
          tPhase + this.TI - this.tau * Math.log(1 - (j + 0.5) / this.VT * this.exNorm));
      }
      if (ph === 'e1' || this.lastPhase === null) {
        const start = ph === 'i' ? tPhase : tPhase + this.CYC - this.TI;
        this.relG = Array.from({length: Math.round(this.vbag * this.TI)}, (_, j) =>
          start + (j + 0.5) / this.vbag);
      }
    }
    planAhead(ph, tc) {
      const g = this.g;
      if (ph === "i" && !this.planned.e1 && tc >= this.TI - LEAD) {
        const dt = this.TI - tc, { gap, leaving } = this.farGapAt("B", dt);
        this.relL = this.planLung(this.t + dt, gap, Math.max(0, this.lungCount() + leaving - g.LUNG_MIN)); this.planned.e1 = true;
      }
      if (ph === "e1" && !this.planned.i && tc >= this.CYC - LEAD) {
        const dt = this.CYC - tc, { gap, leaving } = this.farGapAt("H", dt);
        this.relG = this.planBag(this.t + dt, gap, Math.max(0, Math.min(g.NG_FULL, this.bagCount() + leaving) - 1)); this.planned.i = true;
      }
    }
    scheduleReleases(ph, tPhase) {
      const g = this.g;
      if (ph === "i") {
        if (!this.planned.i) this.relG = this.planBag(tPhase, this.farGapAt("H", 0).gap, Math.max(0, this.bagCount() - 1));
        this.planned.i = false;
      } else {
        if (!this.planned.e1) this.relL = this.planLung(tPhase, this.farGapAt("B", 0).gap, Math.max(0, this.lungCount() - g.LUNG_MIN));
        this.planned.e1 = false;
      }
    }
    releaseFrom(store, tArr) {
      const nd = this.g.nodes, tc = this.tc(this.t);
      const slots = { g: this.gSlots, l: this.lSlots }[store];
      const idx = store === "g" ? this.pickBagExit() : this.pickLungExit();
      if (idx < 0) return false;
      const p = this.byId.get(slots[idx]);
      slots[idx] = null;
      const from = this.slotXY(store, idx, tc);
      const path = store === "g" ? [from, nd.BAGM, nd.APL] : [from, nd.LG];
      const tube = store === "g" ? "H" : "B";
      this.startTransit(p, path, pathLen(path) / Math.max(tArr - this.t, MIN_TRIP), { type: "tube", tube, far: true });
      return true;
    }

    // 人工呼吸：管の端の通過を決めるのは積算流量。位置や表示上の粒間隔から流量を逆算しない。
    // B と H は相ごとに整数粒ぶん往復。A・C・F・W の循環流のみ端数が残る。
    // 端数を呼吸番号から再現し、巻き戻しや長時間の加算で誤差を蓄積させない。
    transport(F, tc) {
      const cycle = Math.floor(this.n / this.STEPS_PER_CYC);
      const insp = tc < this.TI;
      const span = insp ? this.TI : this.CYC - this.TI;
      const t = tc - (insp ? 0 : this.TI);
      const c = insp ? this.inspCirc : this.circ;
      const qi = this.TI * this.inspCirc;
      const origin = cycle * (qi + this.circ * (this.CYC - this.TI)) + (insp ? 0 : qi);
      const carry = origin + 0.5 - Math.floor(origin + 0.5);
      const volume = dt => {
        const b = insp ? this.VT * dt / this.TI : this.VT * this.exhFrac(dt);
        const h = insp ? this.vbag * dt : b + this.FG * dt;
        const q = c * dt + carry;
        const w = insp ? h + q : q;
        return { A: (insp ? b : this.FG * dt) + q, B: b + 0.5, C: (insp ? 0 : h) + q,
                 H: h + 0.5, F: w, W: w, q };
      };
      const x = volume(t), y = volume(Math.min(span,t + DT));
      const whole = v => Math.floor(v + 1e-9);
      const pipes = { A: [], B: [], C: [], F: [], W: [], H: [] };
      for (const p of this.particles) if (p.st === "tube") pipes[p.tube].push(p);
      for (const nm of TUBES) {
        const dv = y[nm] - x[nm];
        if (dv <= 0) continue;
        const forward = F[nm] > 0, end = forward ? this.tubes[nm].L : 0;
        const line = pipes[nm].sort(forward ? (a,b)=>b.s-a.s : (a,b)=>a.s-b.s);
        // 先頭から順に、各粒が管端に達するまでに残る流量に比例して動かす。
        // 今の刻みで別の管に入った粒は、次の刻みから進む。
        const next = whole(x[nm]) + 1;
        for (let j = 0; j < line.length; j++) {
          const p = line[j];
          p.s += (end - p.s) * Math.min(1, dv / (next + j - x[nm]));
        }
        // 合流直後の重なりは表示上の位置だけで解消する。粒順・管端の通過時刻は変えない。
        if (nm === 'A' || nm === 'C') {
          for (let j = line.length - 2; j >= 0; j--) {
            const gap = line[j].s - line[j+1].s;
            const limit = j ? line[j-1].s : end;
            line[j].s += Math.max(0, Math.min(10 - gap, RELAX_V * DT, limit - line[j].s - 1));
          }
        }
        if (whole(y[nm]) < next) continue;
        const front = line[0];
        if (!front || whole(y[nm]) !== next) throw new Error('Blower flux: ' + nm);
        // 循環の粒数は相の終端までの積算量で決定。吸気は Y で分け、呼気は C 出口で分ける。
        F.side = false;
        if ((insp && nm === 'A') || (!insp && nm === 'C')) {
          const final = volume(span);
          const n = whole(final.q);
          if (insp) {
            const due = whole(next === whole(final[nm]) ? final.q : y.q);
            F.side = due > this.routed;
          } else if (this.routed < n) {
            // 1 呼気の循環は約 1 粒。毎回同じ時刻に分けると呼気と新鮮ガスの並びに同期する。
            // 一定の循環流に合わせ、呼気を n 等分し、各区間内の標本時刻を黄金比でずらす。
            // 負の準備呼吸も含めて呼吸番号だけで再現する。色や吸収剤の状態は使わない。
            const u = cycle * ((Math.sqrt(5) - 1) / 2) + 0.5;
            const t = span * (this.routed + (u - Math.floor(u))) / n;
            // 時刻を呼気側の積算流量で粒の順番に変換し、後続の区間にも 1 粒ずつ残す。
            const share = (volume(t).C - carry) / (final.C - carry);
            const total = whole(final.C);
            const slot = Math.floor(share * total) + 1;
            F.side = next >= Math.min(slot, total - (n - this.routed - 1));
          }
          if (F.side) this.routed++;
        } else if (insp && nm === 'C') F.side = true;
        if (forward) this.exitFar(front, 0, F);
        else this.exitNear(front, 0);
      }
    }

    // ---------- 1 刻み ----------
    step() {
      const g = this.g;
      const t = this.t;
      const tc = this.manual ? this.tc(t) : ((this.n % this.STEPS_PER_CYC + this.STEPS_PER_CYC) % this.STEPS_PER_CYC) * DT;
      const ph = this.phase(tc);
      const F = this.flows(tc);
      if (ph !== this.lastPhase) {
        const tPhase = t - (tc - this.phaseStart(ph));
        if (this.manual) this.scheduleReleases(ph, tPhase);
        else this.planAutomatic(ph, tPhase);
        const aging = { i: "g", e1: "l" }[ph];
        for (const p of this.particles) if (p.st === "slot" && p.store === aging) p.age++;
        this.routed = 0;
        this.lastPhase = ph;
      }
      if (this.manual) this.planAhead(ph, tc);
      const moving = this.particles.filter(p => this.manual || p.st !== "tube");
      if (!this.manual) this.transport(F, tc);
      for (const p of moving) {
        if (p.st === "tube") {
          const v = F[p.tube];
          if (!v) continue;
          p.s += v * DT;
          const L = this.tubes[p.tube].L;
          if (p.s > L) this.exitFar(p, p.s - L, F);
          else if (p.s < 0) this.exitNear(p, -p.s);
        } else if (p.st === "sup") {
          p.s += g.SUP_V * DT;
          const L = this.supply[p.sup].L;
          if (p.s > L) {
            const over = p.s - L;
            if (F.A > 0) this.enterTube(p, "A", over);                      // 吸気中はそのまま患者へ。人工呼吸の呼気中は循環流に乗って Y へ
            else this.enterTube(p, "W", this.tubes.W.L - over);           // 用手換気の呼気中：ブロワと吸収装置を逆に通ってバッグへ
          }
        } else if (p.st === "trans") {
          p.u += p.speed * DT;
          if (p.u >= p.pathL) {
            const d = p.dest;
            if (d.type === "slot") { p.st = "slot"; p.store = d.store; p.slot = d.slot; delete p.path; delete p.dest; }
            else this.enterTube(p, d.tube, d.far ? this.tubes[d.tube].L - 1e-6 : 0);
          }
        } else if (p.st === "scav") {
          p.s += g.SCAV_V * DT;
          if (p.s > this.tubes.S.L) this.remove(p);
        }
      }
      if (this.manual) for (const nm of TUBES) {                  // 用手換気：管の中の圧の均し
        const arr = this.particles.filter(p => p.st === "tube" && p.tube === nm).sort((a, b) => a.s - b.s);
        const dmin = RELAX_MIN * this.spc[nm], L = this.tubes[nm].L, mv = RELAX_V * DT;
        for (let i = 1; i < arr.length; i++) {
          const a = arr[i - 1], b = arr[i], d = b.s - a.s;
          if (d < dmin) { const m = Math.min(mv, (dmin - d) / 2); a.s = Math.max(0, a.s - m); b.s = Math.min(L, b.s + m); }
        }
      }
      while (this.relL.length && t >= this.relL[0] - LEAD) this.releaseFrom("l", this.relL.shift());
      while (this.relG.length && t >= this.relG[0] - LEAD) this.releaseFrom("g", this.relG.shift());
      const rows = this.absRows, sLo = rows[0][0], sHi = rows[rows.length - 1][1];   // 吸収装置
      for (const p of this.particles) {
        if (p.st !== "tube" || p.tube !== "F" || !p.co2 || p.s < sLo || p.s >= sHi) continue;
        const k = this.absUse.findIndex(u => u < 1 - 1e-9);
        if (k < 0) continue;
        p.co2 = false;
        if (this.n >= 0) this.absorb(k);
      }
      this.n++;
      if (this.swaps.includes(this.n)) this.absUse.fill(0);
      this.spawnSupply();
      if (this.tracked !== null) {
        const p = this.byId.get(this.tracked);
        if (p) { const [x, y] = this.xy(p); this.recordTrail(x, y); }
      }
      if (this.n >= 0 && this.n % this.STEPS_PER_CYC === 0) this.saveCheckpoint();
    }

    // ---------- 吸収剤 ----------
    absorb(k) {
      this.absorbed++;
      let carry = 0;
      for (let i = 0; k + i < this.absUse.length; i++) {
        const amt = (i < this.absSpread.length ? this.absSpread[i] : 0) / this.absCap + carry;
        if (amt <= 1e-12) break;
        const take = Math.min(1 - this.absUse[k + i], amt);
        this.absUse[k + i] += take;
        carry = amt - take;
      }
    }

    // ---------- 位置 ----------
    xy(p) {
      const tc = this.tc(this.t);
      switch (p.st) {
        case "tube": return this.tubes[p.tube].xy(p.s);
        case "sup": return this.supply[p.sup].xy(p.s);
        case "scav": return this.tubes.S.xy(this.scavPosition(p));
        case "slot": return this.slotXY(p.store, p.slot, tc);
        case "trans": {
          const path = p.path.slice();
          if (p.dest.type === "slot") path[path.length - 1] = this.slotXY(p.dest.store, p.dest.slot, tc);
          return along(path, p.u / p.pathL);
        }
      }
      return [0, 0];
    }

    // ---------- 保存と巻き戻し ----------
    snapshot() {
      return JSON.stringify({
        n: this.n, routed: this.routed, aplStart: this.aplStart, rng: this.rng.state, nextId: this.nextId, nextKs: this.nextKs,
        relL: this.relL, relG: this.relG, lastPhase: this.lastPhase, planned: this.planned, vtAct: this.vtAct,
        absUse: this.absUse, absorbed: this.absorbed, routes: this.routes, inspPassed: this.inspPassed,
        gSlots: this.gSlots, lSlots: this.lSlots, particles: this.particles,
      });
    }
    restore(snap) {
      const o = JSON.parse(snap);
      this.n = o.n; this.routed = o.routed; this.aplStart = o.aplStart; this.rng.state = o.rng; this.nextId = o.nextId; this.nextKs = o.nextKs;
      this.relL = o.relL; this.relG = o.relG; this.lastPhase = o.lastPhase; this.planned = o.planned; this.vtAct = o.vtAct;
      this.absUse = o.absUse; this.absorbed = o.absorbed; this.routes = o.routes; this.inspPassed = o.inspPassed;
      this.gSlots = o.gSlots; this.lSlots = o.lSlots;
      this.particles = o.particles;
      this.byId = new Map(this.particles.map(p => [p.id, p]));
    }


    // ---------- 描画（ピストン式と同じ） ----------
    render(layer) {
      if (!layer._pool) { layer._pool = []; layer._trail = null; layer._ring = null; }
      const pool = layer._pool;
      const ns = "http://www.w3.org/2000/svg";
      if (!layer._trail) {
        const pl = document.createElementNS(ns, "polyline");
        pl.setAttribute("fill", "none"); pl.setAttribute("stroke", "#d33"); pl.setAttribute("stroke-width", "2");
        pl.setAttribute("stroke-opacity", "0.6"); pl.setAttribute("stroke-linejoin", "round");
        layer.appendChild(pl); layer._trail = pl;
        const ring = document.createElementNS(ns, "circle");
        ring.setAttribute("r", "8"); ring.setAttribute("fill", "none"); ring.setAttribute("stroke", "#d33"); ring.setAttribute("stroke-width", "2.2");
        layer.appendChild(ring); layer._ring = ring;
      }
      let i = 0;
      for (const p of this.particles) {
        let c = pool[i];
        if (!c) {
          c = document.createElementNS(ns, "circle");
          c.setAttribute("r", "3.3"); c.setAttribute("stroke", "#fff"); c.setAttribute("stroke-width", "1");
          c.style.cursor = "pointer";
          layer.insertBefore(c, layer._trail);
          pool.push(c);
        }
        const [x, y] = this.xy(p);
        c.setAttribute("cx", x.toFixed(1)); c.setAttribute("cy", y.toFixed(1));
        c.setAttribute("fill", p.co2 ? C_CO2 : C_FRESH);
        c.dataset.id = p.id;
        c.style.display = "";
        i++;
      }
      for (; i < pool.length; i++) pool[i].style.display = "none";
      this.renderAbsorbent(layer);
      const tp = this.tracked !== null ? this.byId.get(this.tracked) : null;
      if (tp) {
        const [x, y] = this.xy(tp);
        layer._ring.style.display = ""; layer._ring.setAttribute("cx", x.toFixed(1)); layer._ring.setAttribute("cy", y.toFixed(1));
        const tNow = this.t, pts = this.trail.filter(q => tNow - q[0] <= this.CYC * 2);
        layer._trail.setAttribute("points", pts.map(q => q[1].toFixed(1) + "," + q[2].toFixed(1)).join(" "));
        layer._trail.style.display = "";
      } else {
        layer._ring.style.display = "none"; layer._trail.style.display = "none";
      }
    }
    renderAbsorbent(layer) {
      const svg = layer.ownerSVGElement;
      if (!svg) return;
      if (!layer._abs) {
        layer._abs = Array.from(svg.querySelectorAll("[data-absrow]")).map((el, i) => ({
          el, row: +el.getAttribute("data-absrow"), j: ((i * 0.6180339887) % 1 - 0.5) * 0.5, last: "",
        }));
      }
      const f = this.absFresh, u = this.absUsedC;
      for (const gr of layer._abs) {
        const a = this.absUse[gr.row];
        const v = Math.min(1, Math.max(0, a + gr.j * 4 * a * (1 - a)));
        const col = "rgb(" + [0, 1, 2].map(i => Math.round(f[i] + (u[i] - f[i]) * v)).join(",") + ")";
        if (col !== gr.last) { gr.el.setAttribute("fill", col); gr.last = col; }
      }
    }
    describe(p) {
      if (!p) return "";
      const inAbs = p.st === "tube" && p.tube === "F" && p.s >= this.g.absD[0] && p.s <= this.g.absD[1];
      const T = simText();
      const where = { tube: inAbs ? T.inAbs : { A: T.A, B: T.B, C: T.C, F: T.F, W: T.W, H: T.H }[p.tube],
        sup: T.sup, scav: T.scav, slot: { g: T.bag, l: T.lung }[p.store], trans: T.trans }[p.st];
      return T.fmt(p.kind === "O2" ? "O₂" : "N₂O", p.id, p.co2, where);
    }
  }

  window.BlowerSim = BlowerSim;
})();
