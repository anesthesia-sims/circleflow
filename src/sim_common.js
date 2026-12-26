// SPDX-License-Identifier: MIT
// CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
/* 粒のシミュレーションの共通部分（方式ごとの sim_*.js の前に読み込む。描画は sim_view.js）。
 *  - 乱数（決まった種から同じ列。巻き戻しのため状態を取り出せる）、折れ線上の位置、キー列の補間
 *  - 刻みなどの定数と、粒の色
 *  - SimBase：4 つの方式で同じ決まり（モデルの説明は sim_bellows.js の先頭）
 * window.CircleFlowSim に置き、各シミュレーションの先頭で取り出す */
(function () {
  "use strict";

  function mulberry32(a) {
    return {
      next() {
        a |= 0; a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      },
      get state() { return a; },
      set state(v) { a = v | 0; },
    };
  }

  class Poly {
    constructor(pts) {
      this.pts = pts;
      this.cum = [0];
      for (let i = 1; i < pts.length; i++) {
        const [ax, ay] = pts[i - 1], [bx, by] = pts[i];
        this.cum.push(this.cum[i - 1] + Math.hypot(bx - ax, by - ay));
      }
      this.L = this.cum[this.cum.length - 1];
    }
    xy(s) {
      s = Math.min(Math.max(s, 0), this.L);
      const c = this.cum, p = this.pts;
      let i = 1;
      while (i < c.length - 1 && s > c[i]) i++;
      const seg = c[i] - c[i - 1];
      const r = seg ? (s - c[i - 1]) / seg : 0;
      let x = p[i - 1][0] + (p[i][0] - p[i - 1][0]) * r, y = p[i - 1][1] + (p[i][1] - p[i - 1][1]) * r;
      return [x, y];
    }
  }

  function along(pts, u) {
    const lens = [];
    let total = 0;
    for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); lens.push(l); total += l; }
    let d = Math.min(Math.max(u, 0), 1) * total;
    for (let i = 0; i < lens.length; i++) {
      if (d <= lens[i] || i === lens.length - 1) {
        const r = lens[i] ? Math.min(d / lens[i], 1) : 0;
        return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r];
      }
      d -= lens[i];
    }
    return pts[pts.length - 1];
  }
  /** 中心 c のまわりに点 p を k 倍した位置 */
  const about = (c, p, k) => [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k];
  function pathLen(pts) {
    let t = 0;
    for (let i = 1; i < pts.length; i++) t += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    return t;
  }

  const DT = 1 / 120;                      // シミュレーションの刻み（秒）
  // seek・相の判定・時刻バーで同じ刻みを使う。準備呼吸の負の時刻にも対応。
  const stepAt = seconds => Math.floor(seconds / DT + 1e-6);
  function breathTime(seconds, period) {
    const steps = Math.round(period / DT);
    return ((stepAt(seconds) % steps + steps) % steps) * DT;
  }
  const WARM_CYCLES = 6;                   // 開始前に回しておく周期の数（定常状態に近づける）
  const LEAD = 0.35;                       // 部屋から出る粒が、口に着く時刻より前に動き始める時間（秒）
  const MIN_TRIP = 0.12;                   // 部屋から口までの移動にかける最短時間（秒）
  const RELAX_MIN = 0.5;                   // 同じ管の粒がこれ×間隔より近いと、少しずつ離す
  const RELAX_V = 60;                      // 離す速さ（px/秒）
  const C_FRESH = "#2b2b2b", C_CO2 = "#e8590c";   // CO2 を含む粒はオレンジ（2026-11-02。旧：紫）
  function hexRGB(h) { return [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); }
  function interp(keyT, keyV, x) {
    for (let i = 0; i < keyT.length - 1; i++) {
      if (keyT[i] <= x && x <= keyT[i + 1]) {
        return keyT[i + 1] > keyT[i] ? keyV[i] + (keyV[i + 1] - keyV[i]) * (x - keyT[i]) / (keyT[i + 1] - keyT[i]) : keyV[i + 1];
      }
    }
    return keyV[keyV.length - 1];
  }

  // 粒の説明（追跡中の札）の文。英語版のページは window.SIM_TEXT で置き換える（2026-11-02）
  const SIM_TEXT_JA = {
    inAbs: "二酸化炭素吸収装置の中", A: "吸気側の管", B: "気管（死腔）", C: "呼気側の管", D: "吸収装置側の管",
    Ebag: "呼吸バッグ側の管", Event: "人工呼吸器側の管", F: "吸収装置側の管", G: "デカップリング弁側の管", P: "ピストンの口",
    H: "呼吸バッグ側の管", sup: "供給路", scav: "余剰ガス", bag: "呼吸バッグの中", bellows: "ベローズの中", lung: "肺胞の中",
    cyl: "ピストンのシリンダーの中", trans: "移動中", R: "ボリュームリフレクタの中", M: "ガスモジュールの管", reflGas: "リフレクタガス（O₂）", W: "ブロワの管",
    fmt: (gas, id, co2, where) => `${gas} として供給された粒 #${id}（${co2 ? "CO₂ を含む" : "CO₂ なし"}、${where}）`,
  };
  const simText = () => Object.assign({}, SIM_TEXT_JA, (typeof window !== "undefined" && window.SIM_TEXT) || {});

  /** 4 つの方式で同じ部分。粒は「管」を押し出し流れで進み、「部屋」（肺胞・ベローズ・シリンダー・呼吸バッグ）では席に座る。
   *  方式ごとのクラスは、回路のつながりだけを決める：
   *   - constructor で rooms（部屋）・releases（部屋から粒を出す予定）を加えて reset() を呼ぶ
   *   - flows(tc)：各管の流れ　exitFar・exitNear：管の端を越えた粒の行き先　seed()：始めの粒の置き方
   *   - supplyArrive：新鮮ガスの入口に着いた粒の行き先　phase・phaseStart・aging：呼吸相が 2 つでないとき
   *  状態のうち保存と巻き戻しに要るものは STATE に並べる（方式ごとの追加は stateKeys） */
  const STATE = ["n", "aplStart", "nextId", "nextKs", "rel", "lastPhase", "planned", "vtAct", "absUse", "absorbed", "slots", "particles"];

  class SimBase {
    constructor(geo, seed, tubeNames) {
      this.g = geo;
      this.seed = seed || 7;
      this.tubeNames = tubeNames;
      this.tubes = {};
      for (const k of Object.keys(geo.tubes)) this.tubes[k] = new Poly(geo.tubes[k]);
      this.supply = geo.supply.map(p => new Poly(p));
      this.CYC = geo.CYC; this.TI = geo.TI;
      this.STEPS_PER_CYC = Math.round(this.CYC / DT);
      this.spc = {};                                          // 管ごとの粒の間隔（係数は、経路の長さを変えても粒の数を保つため）
      for (const k of tubeNames) this.spc[k] = geo.SP * ((geo.tubeSpacing || {})[k] || 1);
      this.FG = geo.FG_RATE;                                  // 新鮮ガス（粒/秒）
      this.VT = geo.VT_P;                                     // 患者に入る量（粒）
      this.manual = false;                                    // 用手換気
      // 呼気は受動的：流量は呼気の始めに最大で、時定数 tau で減り、tEnd で吐き終える
      this.tau = geo.exhale.tau; this.tEnd = geo.exhale.tEnd;
      this.exNorm = 1 - Math.exp(-this.tEnd / this.tau);
      // 吸収剤の層（入口側から）と容量
      const ab = geo.absorber;
      this.absRows = ab.rows; this.absCap = ab.cap; this.absSpread = ab.spread;
      this.absFresh = hexRGB(ab.fresh); this.absUsedC = hexRGB(ab.used);
      this.absTube = "F";                                     // 吸収装置のある管
      this.swaps = [];                                        // 吸収剤を交換した時刻（刻みの番号）
      this.tracked = null;                                    // 追跡中の粒の id
      this.trail = [];                                        // 追跡中の粒の足跡 [t, x, y]
      this.stateKeys = STATE;
      this.tubeText = {};                                     // 札の文で、管の名前と違うキーを使うもの
      // 部屋：seats 席　mouth 管の端から部屋の口までの点　tube つながる管　full 満杯の数（超えた粒は余剰ガスへ）
      //       xy(席, 時刻) 席の位置　inWeight・outWeight 入る席・出る席の選びやすさ
      const LG = geo.nodes.LG;
      this.rooms = { l: {                                     // 肺胞：左右 2 葉。輪郭と一緒に気管分岐部を中心に伸縮する
        seats: geo.lung.slots, mouth: [LG], tube: "B", text: "lung",
        xy: (i, tc) => about(geo.lung.hilum, geo.lung.slots[i], this.lungScale(tc)),
        inWeight: i => { const [x, y] = this.slotXY("l", i); return 1 / Math.pow(Math.hypot(x - LG[0], y - LG[1]) + 8, 2); },
        outWeight: i => Math.pow(this.byId.get(this.slots.l[i]).age + 1, 2),   // 古い粒ほど出やすい
      } };
      this.releases = [this.lungRelease("e")];
      this.releaseOrder = ["l"];
    }
    /** 呼吸バッグの部屋：差し込み口を中心に、バッグの大きさに合わせて動く。口に近い席ほど出入りしやすい */
    bagRoom(mouth, tube, full) {
      const b = this.g.bag, [mx, my] = this.g.nodes.BAGM;
      const near = i => { const [x, y] = b.slots[i]; return 1 / (Math.hypot(x - mx, y - my) + 15); };
      return { seats: b.slots, mouth, tube, full, text: "bag", inWeight: near, outWeight: near,
               xy: (i, tc) => about(b.pivot, b.slots[i], interp(b.keyT, b.keyS, tc)) };
    }

    // ---------- 時刻 ----------
    get t() { return this.n * DT; }
    tc(t) { const c = this.CYC; return ((t % c) + c) % c; }
    /** step() で使う周期内の時刻 */
    stepTc() { return this.tc(this.t); }
    phase(tc) { return tc < this.TI ? "i" : "e"; }
    phaseStart(ph) { return ph === "i" ? 0 : this.TI; }

    /** 呼気開始から dt 秒で吐き出した割合（0〜1） */
    exhFrac(dt) {
      if (dt <= 0) return 0;
      if (dt >= this.tEnd) return 1;
      return (1 - Math.exp(-dt / this.tau)) / this.exNorm;
    }
    /** 呼気開始から dt 秒の呼気流量（粒/秒）。吐く量は、その呼吸で実際に肺胞へ入った粒の数（vtAct） */
    exRate(dt) {
      if (dt < 0 || dt >= this.tEnd) return 0;
      return this.vtAct * Math.exp(-dt / this.tau) / (this.tau * this.exNorm);
    }
    /** 時刻 tc（周期内）の肺胞の粒の数（連続値） */
    lungVol(tc) {
      return tc < this.TI ? this.g.LUNG_MIN + this.VT * tc / this.TI : this.g.LUNG_MIN + this.VT * (1 - this.exhFrac(tc - this.TI));
    }
    lungScale(tc) {
      const L = this.g.lung;
      return L.s0 + (L.s1 - L.s0) * (this.lungVol(tc) - this.g.LUNG_MIN) / this.VT;
    }

    // ---------- 粒の出し入れ ----------
    add(fields) {
      const p = Object.assign({ id: this.nextId++, kind: (this.nextId % 2) ? "O2" : "N2O", co2: false, age: 0 }, fields);
      this.particles.push(p);
      this.byId.set(p.id, p);
      return p;
    }
    remove(p) {
      const i = this.particles.indexOf(p);
      if (i >= 0) this.particles.splice(i, 1);
      this.byId.delete(p.id);
      if (this.tracked === p.id) { this.tracked = null; this.trail = []; }
    }

    // ---------- 初期化 ----------
    reset() {
      this.rng = mulberry32(this.seed);
      this.particles = [];
      this.byId = new Map();
      this.nextId = 1;
      this.slots = {}; this.rel = {};                         // 部屋ごとの、席にいる粒の id（または null）と、出る粒が口に着く予定時刻
      for (const [k, r] of Object.entries(this.rooms)) { this.slots[k] = new Array(r.seats.length).fill(null); this.rel[k] = []; }
      this.planned = {};                                      // 次の場面の予定を組み済みか
      for (const r of this.releases) this.planned[r.phase] = false;
      this.vtAct = this.VT;                                   // この呼吸で吐く量（粒）＝吸った量
      this.absUse = new Array(this.absRows.length).fill(0);   // 吸収剤の層ごとの使用率（0〜1）
      this.absorbed = 0;                                      // 時刻 0 から吸収した CO2 の粒の数
      this.lastPhase = null;
      this.aplStart = null;
      this.checkpoints = new Map();
      this.trail = [];
      const t0 = -WARM_CYCLES * this.CYC;
      this.n = Math.round(t0 / DT);
      this.seedParticles();
      // 供給路：開始時点で供給路の中にいる粒も含めて出す
      this.setNextKs(this.firstSupply(t0 - Math.max(...this.supply.map(p => p.L)) / this.g.SUP_V));
      this.spawnSupply();
      while (this.n < 0) this.step();                         // 開始時刻 0 まで回す
      this.saveCheckpoint();
    }
    /** 管に粒を間隔どおりに敷く。co2 は管ごとの、弧長 s の粒が CO2 を含むか */
    seedTubes(co2) {
      for (const nm of this.tubeNames) {
        const sp = this.spc[nm], n = Math.floor(this.tubes[nm].L / sp);
        for (let i = 0; i < n; i++) { const s = (i + 0.5) * sp; this.add({ st: "tube", tube: nm, s, co2: co2[nm](s) }); }
      }
    }
    /** 部屋に n 個の粒を座らせる。inOrder は席の番号順、でなければ入りやすい席から */
    seedRoom(store, n, inOrder = false, co2 = true) {
      for (let i = 0; i < n; i++) {
        const idx = inOrder ? i : this.pickEntry(store);
        this.slots[store][idx] = this.add({ st: "slot", store, slot: idx, co2 }).id;
      }
    }

    // ---------- 供給路 ----------
    /** k 番目の粒の出発時刻。そのガスのバイパスの経路の長さで決める（1.3.1：気化室を通る粒の経路は 44 px 長いが、その長さで出発を
     *  早めると、合流より手前の共有の管で粒の間隔が 44・88・132 px と乱れる。気化室を通る粒は合流点に 0.5 秒遅れて着く）。
     *  supplyPhase は到着時刻を流れの切り替わりからずらす */
    spawnTime(k) {
      return (k + (this.g.supplyPhase || 0)) / this.FG - this.supply[(k & 1) ? 1 : 2].L / this.g.SUP_V;
    }
    supPos(k, t) { return (t - this.spawnTime(k)) * this.g.SUP_V; }
    firstSupply(t) { return t * this.FG - (this.g.supplyPhase || 0); }
    /** 供給路の粒を出す。O2（偶数 k）と N2O（奇数 k）は経路の長さが違い、同じ到着時刻でも出発時刻が違うので、
     *  別々のカウンターで出す（2026-11-04：1 つのカウンターで交互に出していたため、N2O が O2 より 3 秒遅れて出発し、
     *  配管端末器から 230 px 上に現れていた） */
    spawnSupply() {
      const t = this.t;
      for (const par of [0, 1]) {
        while (this.spawnTime(this.nextKs[par]) <= t + 1e-9) {
          const k = this.nextKs[par]; this.nextKs[par] += 2;
          const sup = this.supIdx(k), s = this.supPos(k, t);
          if (s < this.supply[sup].L) this.add({ st: "sup", sup, s, k, kind: par ? "N2O" : "O2", co2: false });
        }
      }
    }
    /** k 番目の粒が通る供給路：偶数は O2・奇数は N2O の流量計から出て、合流管で混ざったあと 6 粒のうち 2 粒（O2 と N2O が 1 粒ずつ）が
     *  気化室を通り、残りはバイパスを通る（供給路 0：O2 → 気化室、1：N2O → バイパス、2：O2 → バイパス、3：N2O → 気化室。2026-11-04） */
    supIdx(k) { return [0, 1, 2, 3, 2, 1][((k % 6) + 6) % 6]; }
    /** 最初に出す k：k0 以降の最初の偶数と奇数 */
    setNextKs(k0) { k0 = Math.ceil(k0); this.nextKs = [k0 + (k0 & 1), k0 + 1 - (k0 & 1)]; }
    advanceSupply(p) { p.s += this.g.SUP_V * DT; }

    // ---------- 部屋の席（選び方は決定的な擬似乱数） ----------
    slotXY(store, idx, tc = this.tc(this.t)) { return this.rooms[store].xy(idx, tc); }
    countIn(store) { return this.slots[store].reduce((n, v) => n + (v !== null ? 1 : 0), 0); }
    lungCount() { return this.countIn("l"); }
    freeSeats(store) { const a = []; this.slots[store].forEach((v, i) => { if (v === null) a.push(i); }); return a; }
    takenSeats(store) { const a = []; this.slots[store].forEach((v, i) => { if (v !== null && this.byId.get(v).st === "slot") a.push(i); }); return a; }
    pickEntry(store) { const a = this.freeSeats(store); return a.length ? this.pickWeighted(a, this.rooms[store].inWeight) : -1; }
    pickExit(store) { const a = this.takenSeats(store); return a.length ? this.pickWeighted(a, this.rooms[store].outWeight) : -1; }
    pickWeighted(items, weightFn) {
      let total = 0;
      const ws = items.map(it => { const w = weightFn(it); total += w; return w; });
      let r = this.rng.next() * total;
      for (let i = 0; i < items.length; i++) { r -= ws[i]; if (r <= 0) return items[i]; }
      return items[items.length - 1];
    }

    // ---------- 管と部屋の出入り ----------
    startTransit(p, path, speed, dest) {
      p.st = "trans"; p.path = path; p.u = 0; p.speed = speed; p.dest = dest;
      p.pathL = pathLen(path);
    }
    /** 管 nm の弧長 s に入る。粒はいつも管の中心線の上（近すぎる粒は relaxTubes() で離れる） */
    enterTube(p, nm, s) {
      p.st = "tube"; p.tube = nm; p.s = s;
      delete p.path; delete p.dest;
    }
    toRoom(p, store, idx, path, speed) {
      this.slots[store][idx] = p.id;
      this.startTransit(p, path, speed, { type: "slot", store, slot: idx });
    }
    /** 管の端を over だけ越えた粒が部屋へ入る。満杯なら余剰ガス排出装置へ。flow はその管の流れの速さ */
    enterRoom(p, store, over, flow) {
      const r = this.rooms[store];
      if (r.full !== undefined && this.countIn(store) >= r.full) {
        this.scavenge(p, over, flow);
        return;
      }
      const idx = this.pickEntry(store);
      if (idx < 0) { p.s = this.tubes[p.tube].L; return; }
      if (store === "l") p.co2 = true;                        // 肺胞で CO2 を受け取る
      this.toRoom(p, store, idx, [...r.mouth, this.slotXY(store, idx)], Math.max(Math.abs(flow), 60));
    }
    /** 口に着く予定時刻 tArr に合わせて、部屋の粒を 1 個、口へ向かわせる（着く時刻から逆算した速さで動く） */
    releaseFrom(store, tArr) {
      const idx = this.pickExit(store);
      if (idx < 0) return false;
      const r = this.rooms[store], p = this.byId.get(this.slots[store][idx]);
      this.slots[store][idx] = null;
      this.onLeave(p, store);
      const path = [...r.mouth, this.slotXY(store, idx)].reverse();
      this.startTransit(p, path, pathLen(path) / Math.max(tArr - this.t, MIN_TRIP), { type: "tube", tube: r.tube, far: true });
      return true;
    }
    onLeave() {}

    // ---------- 部屋から出る粒の予定 ----------
    // releases の 1 件：呼吸相 phase に部屋 store から出す粒の予定を、手前の相 from の終わり（at 秒）の LEAD 秒前に組む。
    // min は部屋に残す数、max は数え上げの上限（なければ部屋の満杯の数）、plan(tPhase, gap, n) は口に着く時刻の列を返す
    lungRelease(phase, before) {
      return { phase, from: "i", at: this.TI, store: "l", min: this.g.LUNG_MIN, plan: (...a) => this.planLung(...a), before };
    }
    /** 管 nm の遠い端（s=L）の空き。いまの速さが dt 秒続くとして、そのときの最後の粒から端までの距離。
     *  端を越えて出ていく粒は除く。粒がなければ Infinity */
    farGapAt(nm, dt) {
      const v = this.flows(this.tc(this.t))[nm], L = this.tubes[nm].L;
      let smax = -Infinity, leaving = 0;
      for (const p of this.particles) if (p.st === "tube" && p.tube === nm) {
        const s = p.s + v * dt;
        if (s > L) leaving++; else if (s > smax) smax = s;
      }
      return { gap: smax === -Infinity ? Infinity : L - smax, leaving };
    }
    /** 最初の粒は管の遠い端の空き gap0 をちょうど埋める時刻に着き、あとは管の中の間隔ごと。
     *  放出の数は「その場面で管が進む距離 D に乗るスロットの数」で決める（部屋の個数ではなく）。
     *  流入の数え方（端を越えた瞬間）と同じ基準にして、部屋の収支がずれないようにする。nAvail は出せる上限 */
    planCount(sp, D, gap0, nAvail) {
      const V1 = Math.max(0, sp - Math.min(gap0, sp));
      const nDisp = Math.floor((D - V1) / sp + 1e-9) + 1;     // ちょうど端に着く粒も数える（吸気の流入の数え方と合わせ、収支を保つ）
      return { V1, n: Math.max(0, Math.min(nAvail, nDisp)) };
    }
    /** 吸気のあいだ一定の流量 rate（粒/秒）で管 nm へ送り出す（ベローズ・シリンダー・呼吸バッグ） */
    planSteady(nm, rate, tPhase, gap0, nAvail) {
      const sp = this.spc[nm], v = rate * sp, out = [];
      const { V1, n } = this.planCount(sp, v * this.TI, gap0, nAvail);
      for (let k = 1; k <= n; k++) out.push(tPhase + (V1 + (k - 1) * sp) / v + DT);
      return out;
    }
    /** 肺胞の放出：吐く量（管の進む距離）は、吸った粒の数 nIn × 間隔。吸った量をそのまま吐く（体積の保存） */
    planLung(tPhase, gap0, nIn) {
      const sp = this.spc.B, out = [];
      this.vtAct = Math.max(1, nIn);
      const D = this.vtAct * sp;
      const { V1, n } = this.planCount(sp, D, gap0, nIn);
      for (let k = 1; k <= n; k++) {
        const f = (V1 + (k - 1) * sp) / D;                    // 吐き出す量の割合
        const dt = f >= 1 ? this.tEnd : -this.tau * Math.log(1 - f * this.exNorm);
        out.push(tPhase + dt + DT);
      }
      return out;
    }
    /** 次の場面の放出の予定を先に組む（端の空きと部屋の個数は切り替わり時点の値を予測） */
    planAhead(ph, tc) {
      for (const r of this.releases) {
        if (ph !== r.from || this.planned[r.phase] || tc < r.at - (r.lead ?? LEAD)) continue;
        if (r.before) r.before();
        const dt = r.at - tc, room = this.rooms[r.store];
        const { gap, leaving } = this.farGapAt(room.tube, dt);   // 切り替わりまでに部屋へ入る粒も数える
        const n = Math.min(r.max ?? room.full ?? Infinity, this.countIn(r.store) + leaving) - r.min;
        this.rel[r.store] = r.plan(this.t + dt, gap, Math.max(0, n));
        this.planned[r.phase] = true;
      }
    }
    /** 場面の始め：予定が組まれていなければ（開始直後など）その場で組む */
    scheduleReleases(ph, tPhase) {
      const r = this.releases.find(r => r.phase === ph);
      if (!r) return;
      if (!this.planned[ph]) this.rel[r.store] = r.plan(tPhase, this.farGapAt(this.rooms[r.store].tube, 0).gap, Math.max(0, this.countIn(r.store) - r.min));
      this.planned[ph] = false;
    }

    // ---------- 1 刻み ----------
    step() {
      const g = this.g, t = this.t, tc = this.stepTc(), ph = this.phase(tc);
      const F = this.flows(tc);
      if (ph !== this.lastPhase) {                            // 場面の切り替わり
        this.scheduleReleases(ph, t - (tc - this.phaseStart(ph)));
        const aging = this.aging(ph);
        for (const p of this.particles) if (p.st === "slot" && aging.includes(p.store)) p.age++;
        this.lastPhase = ph;
      }
      this.planAhead(ph, tc);
      for (const p of this.moveFirst(F, tc)) {
        if (p.st === "tube") {                                // 流れに乗って進み、管の端を越えたら次へ
          const v = F[p.tube];
          if (!v) continue;
          p.s += v * DT;
          const L = this.tubes[p.tube].L;
          if (p.s > L) this.exitFar(p, p.s - L, F);
          else if (p.s < 0) this.exitNear(p, -p.s);
        } else if (p.st === "sup") {
          this.advanceSupply(p, t);
          const over = p.s - this.supply[p.sup].L;
          if (over > 0) this.supplyArrive(p, over, F, ph);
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
      this.afterMove(ph);
      this.relaxTubes();
      // 部屋から出る粒：予定時刻の LEAD 秒前に席を立ち、予定時刻に口に着く
      for (const store of this.releaseOrder) {
        const q = this.rel[store];
        while (q.length && t >= (q[0].t ?? q[0]) - (q[0].lead ?? LEAD)) { const r = q.shift(); this.releaseFrom(store, r.t ?? r); }
      }
      this.absorbCO2();
      this.n++;
      if (this.swaps.includes(this.n)) this.absUse.fill(0);
      this.timedEvents();
      this.spawnSupply();
      if (this.tracked !== null) {
        const p = this.byId.get(this.tracked);
        if (p) { const [x, y] = this.xy(p); this.recordTrail(x, y); }
      }
      if (this.n >= 0 && this.n % this.STEPS_PER_CYC === 0) this.saveCheckpoint();
    }
    /** 場面 ph の始めに 1 つ年をとる粒のいる部屋（これから粒を出す部屋） */
    aging(ph) { return this.releases.filter(r => r.phase === ph).map(r => r.store); }
    /** この刻みで 1 粒ずつ進める粒。管の粒を別の決まりで動かす方式は、ここで動かして残りを返す */
    moveFirst() { return this.particles.slice(); }
    afterMove() {}
    timedEvents() {}
    /** 管の中の圧の均し：流れが切り替わる瞬間に管の端で粒が重なると、その塊（並んだ 2〜3 個）は押し出し流れのまま回路を回り続ける。
     *  実際のガスは 1 か所だけ濃いままではいられないので、近すぎる粒どうしをゆっくり離す（管の端は越えない） */
    relaxTubes() {
      const byTube = {};
      for (const nm of this.tubeNames) byTube[nm] = [];
      for (const p of this.particles) if (p.st === "tube") byTube[p.tube].push(p);
      const mv = RELAX_V * DT;
      for (const nm of this.tubeNames) {
        const arr = byTube[nm].sort((a, b) => a.s - b.s), dmin = RELAX_MIN * this.spc[nm], L = this.tubes[nm].L;
        for (let i = 1; i < arr.length; i++) {
          const a = arr[i - 1], b = arr[i], d = b.s - a.s;
          if (d < dmin) { const m = Math.min(mv, (dmin - d) / 2); a.s = Math.max(0, a.s - m); b.s = Math.min(L, b.s + m); }
        }
      }
    }

    // ---------- 吸収剤 ----------
    /** CO2 を含む粒が吸収剤の層に入ると、まだ使える吸収剤があれば CO2 が除かれる。
     *  使われるのは、入口から数えて最初のまだ使える層（使用済みの層を抜けた先の吸収剤） */
    absorbCO2() {
      const rows = this.absRows, sLo = rows[0][0], sHi = rows[rows.length - 1][1];
      for (const p of this.particles) {
        if (p.st !== "tube" || p.tube !== this.absTube || !p.co2 || p.s < sLo || p.s >= sHi) continue;
        const k = this.absUse.findIndex(u => u < 1 - 1e-9);
        if (k < 0) return;                                    // 全層を使い切った：CO2 は除かれない
        p.co2 = false;
        if (this.n >= 0) this.absorb(k);                      // 開始前の慣らし運転では吸収剤を減らさない
      }
    }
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
    /** 吸収剤全体の使用率（0〜1） */
    absUsed() { return this.absUse.reduce((a, b) => a + b, 0) / this.absUse.length; }
    /** 吸気側の管（吸収装置の出口〜Y ピース）にいる、CO2 を含む粒の数 */
    inspCO2() { return this.particles.filter(p => p.st === "tube" && p.tube === "A" && p.co2).length; }
    /** いまの時刻で吸収剤を新しいものに交換する（巻き戻して再生しても同じ時刻に交換される） */
    swapAbsorbent() {
      const n = this.n;
      if (!this.swaps.includes(n)) this.swaps.push(n);
      this.absUse.fill(0);
      for (const k of [...this.checkpoints.keys()]) {
        if (k * this.STEPS_PER_CYC > n) this.checkpoints.delete(k);
        else if (k * this.STEPS_PER_CYC === n) this.checkpoints.set(k, this.snapshot());
      }
    }
    saveCheckpoint() {
      const k = Math.round(this.n / this.STEPS_PER_CYC);
      if (this.checkpoints.has(k)) return;
      this.checkpoints.set(k, this.snapshot());
      // 初期状態、直近32呼吸、16呼吸ごとの長期保存点32個まで。過去はイベントから再生できる。
      if (this.checkpoints.size > 65) {
        const keys = [...this.checkpoints.keys()].sort((a,b) => a - b);
        const recent = keys.slice(-32);
        const sparse = keys.filter(i => i % 16 === 0 && !recent.includes(i)).slice(-32);
        const keep = new Set([0, ...recent, ...sparse]);
        for (const i of keys) if (!keep.has(i)) this.checkpoints.delete(i);
      }
    }
    seek(T) {
      if (!Number.isFinite(T)) throw new RangeError("Non-finite simulation time");
      const target = stepAt(Math.max(0, T));
      if (target < this.n || target - this.n > this.STEPS_PER_CYC * 2) {
        let best = 0;
        for (const k of this.checkpoints.keys()) {
          if (k > best && k * this.STEPS_PER_CYC <= target) best = k;
        }
        if (target < this.n || best * this.STEPS_PER_CYC > this.n) {
          this.restore(this.checkpoints.get(best));
          this.trail = [];
        }
      }
      while (this.n < target) this.step();
    }
    recordTrail(x, y) {
      this.trail.push([this.t, x, y]);
      const limit = 2 * this.STEPS_PER_CYC + 1;
      if (this.trail.length > limit) this.trail.splice(0, this.trail.length - limit);
    }
    /** 管の端を over だけ越えた粒を余剰ガスの管へ（速さの違いのぶん位置を直す） */
    scavenge(p, over, flow) { this.startScavenging(p); p.s = over * (this.g.SCAV_V / Math.max(flow, 1)); }
    startScavenging(p) {
      p.st = "scav";
      if (!this.manual) return;
      p.ventAt = this.n;
      if (this.aplStart == null || this.n - this.aplStart > Math.round(this.tc(this.t) / DT)) this.aplStart = this.n;
    }
    // 用手換気の図では、排出経路へ入った最初の粒に合わせて弁板とばねを動かす。
    // 経路Sは1呼吸以内に粒が消える場合があるので、排出開始も保存する。
    aplLift() {
      if (!this.manual || this.aplStart == null) return 0;
      const tc = this.tc(this.t);
      if (tc < this.TI || this.n - this.aplStart > Math.round(tc / DT)) return 0;
      return Math.min(1, (this.n - this.aplStart) * DT / 0.06);
    }
    scavPosition(p) {
      if (p.ventAt == null) return p.s;
      // 呼気末の粒も弁が閉じるまでに弁座を通過させる。下流で通常の表示速度へ戻す。
      // 変えるのは排出後の描画座標だけ。回路内の流量・粒数には影響しない。
      const toExit = this.tubes.S.cum[this.g.kind === "reflector" ? 4 : 3];
      const remaining = this.CYC - this.tc(p.ventAt * DT);
      const normal = remaining * this.g.SCAV_V;
      if (normal >= toExit) return p.s;
      const progress = Math.min(1, (this.n - p.ventAt) * DT / remaining);
      const offset = (toExit - normal) * progress;
      const tail = Math.max(0, p.s - normal) / (this.tubes.S.L - normal);
      return p.s + offset * (1 - tail);
    }
    // ---------- 保存と巻き戻し ----------
    snapshot() {
      const o = { rng: this.rng.state };
      for (const k of this.stateKeys) o[k] = this[k];
      return JSON.stringify(o);
    }
    restore(snap) {
      const o = JSON.parse(snap);
      this.rng.state = o.rng;
      for (const k of this.stateKeys) this[k] = o[k];
      this.byId = new Map(this.particles.map(p => [p.id, p]));
    }

    // ---------- 位置と札の文 ----------
    xy(p) {
      switch (p.st) {
        case "tube": return this.tubes[p.tube].xy(p.s);
        case "sup": return this.supply[p.sup].xy(p.s);
        case "scav": return this.tubes.S.xy(this.scavPosition(p));
        case "slot": return this.slotXY(p.store, p.slot);
        case "trans": {
          const path = p.path.slice();
          if (p.dest.type === "slot") path[path.length - 1] = this.slotXY(p.dest.store, p.dest.slot);   // 席は部屋と一緒に動く
          return along(path, p.u / p.pathL);
        }
      }
      return [0, 0];
    }
    describe(p) {
      if (!p) return "";
      const T = simText(), g = this.g;
      const inAbs = p.st === "tube" && p.tube === this.absTube && p.s >= g.absD[0] && p.s <= g.absD[1];
      const where = { tube: inAbs ? T.inAbs : T[this.tubeText[p.tube] || p.tube], sup: T.sup, scav: T.scav,
                      slot: p.store && T[this.rooms[p.store].text], trans: T.trans }[p.st];
      return T.fmt(p.refl ? T.reflGas : p.kind === "O2" ? "O₂" : "N₂O", p.id, p.co2, where);
    }
    /** 図の座標 (x, y) にいちばん近い粒を追跡対象にする（遠ければ解除） */
    trackNear(x, y, maxDist) {
      let best = null, bd = (maxDist || 14);
      for (const p of this.particles) {
        const [px, py] = this.xy(p);
        const d = Math.hypot(px - x, py - y);
        if (d < bd) { bd = d; best = p; }
      }
      this.tracked = best ? best.id : null;
      this.trail = [];
      return best;
    }
  }

  window.CircleFlowSim = { breathTime, Poly, pathLen, interp, DT, LEAD, RELAX_V, C_FRESH, C_CO2, simText, SimBase };
})();
