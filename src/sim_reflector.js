/* SPDX-License-Identifier: MIT
 * CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
 */
/* ボリュームリフレクタ式回路のガスの粒シミュレーション（ブラウザ実行時）。Getinge（Maquet）Flow-i の構成を参考
 *
 * 上昇式ベローズ（sim_bellows.js）と同じ決まりで動く。違いは人工呼吸器の部分：
 *  - ためる場所は「部屋」ではなく、長い管 R（ボリュームリフレクタ、合流点 J → 奥の端 K）。押し出し流れなので
 *    J から入ったガスは J から出る（後入れ先出し）。両端のガスは混ざらない
 *  - 新鮮ガスは用手換気では一定、人工呼吸ではガスモジュールが主に吸気中に流す（1.3：吸気 fgI・呼気 fgE 粒/秒。arriveTime）。
 *    吸気中は管 A へ、呼気中は吸収装置（D）を逆向きに通ってリフレクタへ入る（2026-11-04 版 1.2.9：
 *    新鮮ガスの管にはガスをためる場所がなく、呼気中の回路内圧は PEEP 程度なので、圧の低い PEEP/APL 弁の側へ流れる。
 *    11-03〜1.2.8 は Flow-i にならって吸気中だけ入れ、呼気中に届いたガスを入口の手前に並べたり管の中で縮めたりしていた）
 *  - 吸気：奥の端 K からリフレクタガス（O2 の粒。灰）が VR 粒/秒で入り、R の中のガスを J 側へ押し出す。
 *    押し出されたガスは吸収装置（D）を通り、新鮮ガスと合わさって吸気弁から患者へ。患者に入る量は VT_P（新鮮ガスの量によらない。
 *    リフレクタが押し出すのは、吸気中に加わる新鮮ガスを引いた残り）
 *  - 呼気：呼気（C）と、吸収装置を逆向きに通ってきた新鮮ガスが J から R へ入る。そのぶん K から出たガス（O2 と最も古いガス）が
 *    PEEP/APL 弁を通って余剰ガス排出装置へ（S）
 *  - 定常状態では、呼吸ごとに新鮮ガスの量だけ境目が K 側へ戻るので、O2 は J まで届かない（届いた回数は reflLeak に数える）
 *  - 用手換気（geo.bag があるとき。2026-11-03）：呼吸バッグが奥の端 K につながり、リフレクタガスは止まる。新鮮ガスは一定。
 *    吸気は手で押したバッグのガスが K から R へ入って J 側へ押し出し、呼気は呼気と新鮮ガスが R へ入って K からバッグへ。
 *    バッグが満杯になると K から出た粒は PEEP/APL 弁（APL 弁として働く）から余剰ガス排出装置へ。決まりは sim_bellows.js の用手換気と同じ
 */
(function () {
  "use strict";

  const { pathLen, DT, SimBase } = window.CircleFlowSim;

  class ReflectorSim extends SimBase {
    constructor(geo, seed) {
      super(geo, seed, ["A", "B", "C", "D", "R", "M"]);       // M：リフレクタガス（O2）がガスモジュールから奥の端の手前まで下りる管（2026-11-05）
      this.phased = geo.FG_I !== undefined;                   // 人工呼吸（1.3）：主に吸気中に流す（吸気 FG_I、呼気 FG_E 粒/秒）。用手換気は一定
      this.fgI = this.phased ? geo.FG_I : this.FG; this.fgE = this.phased ? geo.FG_E : this.FG;
      this.nCyc = Math.round(this.FG * geo.CYC); this.nI = Math.round(this.fgI * geo.TI);   // 1 呼吸の新鮮ガスの粒の数と、そのうち吸気中に届く数
      this.uptake = geo.uptake || 0;                          // 患者の取り込み：1 呼吸に肺胞で血液へ消える粒（「不足」の場面。ほかは 0）
      this.supValve = geo.supValve;                           // 供給路でガスモジュールの弁までの長さ（1.3.1）
      // 1.3.1（本人の指摘：供給側の粒は一定に）：弁より上流は一定の流量・一定の速さで流し、吸気中に多く通す流量の変化は弁で作る。
      // 弁からの解放が上流からの到着より早くならないよう、上流の到着を supLead 秒だけ前へずらす（ガスごと。N2O は弁から合流点までが長いので別の値。
      // 共通の値にすると O2 の弁で常に 4〜5 粒が待ってしまう）
      this.supLead = [0, 0];
      if (this.phased) for (let k = 0; k < 4 * this.nCyc; k++) this.supLead[k & 1] = Math.max(this.supLead[k & 1], this.uArr0(k) - this.relTime(k));
      this.vr = geo.VR;                                       // リフレクタガス（用手換気では呼吸バッグ）が押し出す流量（粒/秒）
      this.manual = !!geo.bag;                                // 用手換気：呼吸バッグが奥の端 K につながり、リフレクタガスは止まる
      this.absTube = "D";
      this.stateKeys = [...this.stateKeys, "reflLeak", "uptaken"];
      this.releases = [this.lungRelease("e", () => this.takeUp())];   // 取り込みを引いてから、呼気で出る粒を予定する
      if (this.manual) {
        this.rooms.b = this.bagRoom([geo.nodes.K, geo.nodes.BAGM], "R", geo.NB_FULL);
        this.releases.push({ phase: "i", from: "e", at: this.CYC, store: "b", min: geo.NB_MIN, plan: (...a) => this.planSteady("R", this.vr, ...a) });
        this.releaseOrder = ["l", "b"];
      }
      this.reset();
    }

    /** 時刻 tc（周期内）の各管の流れの速さ（px/s、＋は管の向き）。R は J → K の向きが＋ */
    flows(tc) {                                                // 新鮮ガスは一定。吸気はリフレクタガス（用手換気では手で押したバッグ）が押し出す
      const s = this.spc;
      if (tc < this.TI) return { A: (this.vr + this.fgI) * s.A, B: (this.vr + this.fgI) * s.B, C: 0, D: this.vr * s.D, R: -this.vr * s.R, M: 0 };   // M は流れでは動かさない（送り出したぶんだけ詰める。stepM）
      const ex = this.exRate(tc - this.TI);
      return { A: 0, B: -ex * s.B, C: ex * s.C, D: -this.fgE * s.D, R: (ex + this.fgE) * s.R, M: 0 };   // 呼気中は新鮮ガスが D を逆向きに R へ
    }

    reset() {
      this.reflLeak = 0;                                            // リフレクタガスが J まで届いて回路に入った回数
      this.uptaken = 0;                                             // 患者に取り込まれて消えた粒の数（時刻 0 から）
      super.reset();
    }
    /** 管に粒を敷く。R は呼気の終わりの状態（患者側のガスで満たされ、O2 はない）から始める */
    seedParticles() {
      const g = this.g;
      const co2 = { A: () => false, B: () => true, C: () => true, R: () => true, D: s => s < g.absD[1], M: () => false };
      // 「不足」の場面（2026-11-05 著者の判断）：境目が患者側へ進み続ける場面なので、途中の状態から始める。J から O2_FROM 粒目より奥を
      // リフレクタガス（O2）で満たしておく（慣らしの 6 呼吸で 1 呼吸に約 1 粒ずつ進み、開始時には境目が J から約 6 粒目）
      const O2_FROM = this.uptake > 0 ? g.O2_FROM : Infinity;
      for (const nm of this.tubeNames) {
        const sp = this.spc[nm], n = Math.floor(this.tubes[nm].L / sp);
        const mt = nm === "M" ? this.mTargets(n) : null;      // M は止まる位置に置く
        for (let i = 0; i < n; i++) {
          const s = mt ? mt[i] : (i + 0.5) * sp;
          const isO2 = nm === "M" || (nm === "R" && i >= O2_FROM);
          this.add(isO2 ? { st: "tube", tube: nm, s, kind: "O2", refl: true, co2: false } : { st: "tube", tube: nm, s, co2: co2[nm](s) });
        }
      }
      this.seedRoom("l", g.LUNG_MIN);
      if (this.manual) this.seedRoom("b", g.NB_FULL, true);   // 呼吸バッグは満杯（呼気の終わり）から
    }

    // ---------- 供給路 ----------
    firstSupply(t) { return super.firstSupply(t) - this.nCyc - 2; }   // 到着は平均 k/FG。早めに始めても、着いているはずの粒は出さないだけ
    /** k 番目の新鮮ガスの粒が合流点 JFG に着く時刻。一定なら (k+phase)/FG。人工呼吸（1.3）では 1 呼吸 nCyc 粒のうち nI 粒が吸気中に
     *  等間隔（流量 fgI）で、残りが呼気中に等間隔（fgE）で届く。ガスモジュールが流量を作るので、上流の粒もこの間隔で進む */
    arriveTime(k) {
      const kk = k + (this.g.supplyPhase || 0);
      const c = Math.floor(kk / this.nCyc), r = kk - c * this.nCyc;
      return c * this.CYC + (r < this.nI ? (r + 0.5) / this.fgI : this.TI + (r - this.nI + 0.5) / this.fgE);
    }
    /** 弁への到着（上流は一定の流量）：k 番目の粒は (k+0.5)/FG − supLead 秒に弁に着く */
    uArr0(k) { return (k + 0.5 + (this.g.supplyPhase || 0)) / this.FG; }
    reachTime(k) { return this.uArr0(k) - this.supLead[k & 1]; }
    /** 弁からの解放：合流点 JFG に arriveTime(k) に着くよう、弁から先の長さぶん前 */
    relTime(k) { return this.arriveTime(k) - (this.supply[this.supIdx(k)].L - this.supValve) / this.g.SUP_V; }
    /** k 番目の新鮮ガスの粒を供給路の入口（配管端末器）に出す時刻 */
    spawnTime(k) {
      if (!this.phased) return super.spawnTime(k);            // 用手換気：一定
      return this.reachTime(k) - this.supValve / this.g.SUP_V;
    }
    /** 供給路での位置（1.3.1、人工呼吸）：弁まで一定の速さ、弁で解放まで待ち（同じ管で待つ粒は 7 px ずつ手前に並ぶ）、弁から先は一定の速さ */
    supPos(k, t) {
      if (!this.phased) return super.supPos(k, t);
      const V = this.g.SUP_V;
      const reach = this.reachTime(k);
      if (t < reach) return (t - this.spawnTime(k)) * V;
      const rel = this.relTime(k);
      if (t >= rel) return this.supValve + (t - rel) * V;
      let q = 0;
      for (let j = k - 2; j >= k - 2 * this.nCyc && this.relTime(j) > t; j -= 2) q++;
      return this.supValve - 7 * q;
    }
    /** 人工呼吸：位置は粒の番号と時刻だけで決まる（弁まで一定、弁で待ち、弁から先は一定） */
    advanceSupply(p, t) { if (this.phased) p.s = this.supPos(p.k, t + DT); else super.advanceSupply(p); }

    // ---------- リフレクタガス ----------
    afterMove(ph) { if (ph === "i" && !this.manual) { this.spawnReflGas(); this.stepM(); } }
    /** リフレクタガス（2026-11-05）：R の奥の端に空きができたら（移動中の O2 のぶんも数える）、モジュールの管 M のいちばん先の粒を
     *  奥の端 K へ送る。O2 は送った量だけ入るので、患者の取り込みで回路のガスが減ると、そのぶん多く入る（以前と同じ決まり）。
     *  管 M には O2 の配管の口から粒を足して、いつも満たしておく */
    spawnReflGas() {
      const L = this.tubes.R.L, sp = this.spc.R, F = this.flows(this.tc(this.t));
      let smax = -Infinity, pending = 0, front = null;
      for (const p of this.particles) {
        if (p.st === "tube" && p.tube === "R" && p.s > smax) smax = p.s;
        else if (p.st === "trans" && p.refl && p.dest && p.dest.tube === "R") pending++;
        else if (p.st === "tube" && p.tube === "M" && (!front || p.s > front.s)) front = p;
      }
      let path = null, speed = 0, tt = 0;
      if (front) {                                            // 管 M の残りの道と、分岐から K までの道（吸気の終わりまでに着く速さ）
        const pts = this.g.tubes.M;
        path = [this.tubes.M.xy(front.s)];
        let acc = 0;
        for (let i = 1; i < pts.length; i++) { acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (acc > front.s + 1e-6) path.push(pts[i]); }
        path.push(this.g.nodes.MJ, this.g.nodes.K);            // 分岐 → 奥の端 K
        const len = pathLen(path);
        speed = Math.max(Math.abs(F.R), 60, len / Math.max(this.TI - this.tc(this.t), 0.05));
        tt = len / speed;
      }
      // 着くときの空き（いまの空き＋移動中に R が進むぶん）が、移動中の粒のぶんも含めて 1 間隔あれば送り出す
      if (smax === -Infinity || (L - smax) + Math.abs(F.R) * tt >= sp * (1 + pending) - 1e-9) {
        if (front) {
          this.startTransit(front, path, speed, { type: "tube", tube: "R", far: true });
        } else {
          this.add({ st: "tube", tube: "R", s: smax === -Infinity ? L - 1e-6 : smax + sp, kind: "O2", refl: true, co2: false });
        }
      }
      let smin = Infinity;                                    // 管 M の始め（O2 の配管の口）に足す
      for (const p of this.particles) if (p.st === "tube" && p.tube === "M" && p.s < smin) smin = p.s;
      if (smin === Infinity) this.add({ st: "tube", tube: "M", s: 0, kind: "O2", refl: true, co2: false });
      else if (smin >= this.spc.M) this.add({ st: "tube", tube: "M", s: Math.max(0, smin - this.spc.M), kind: "O2", refl: true, co2: false });
    }

    /** 管 M で粒が止まる位置（先頭から）。電磁弁の鉄心（管 M の始めから 22 px の角）の前後にかからないように、そこに当たる粒は
     *  配管の口の側へ寄せる */
    mTargets(n) {
      const L = this.tubes.M.L, sp = this.spc.M, out = [];
      let pos = L - 1e-6;
      for (let i = 0; i < n; i++) { if (i > 0) pos -= sp; if (pos > 13 && pos < 35) pos = 12; out.push(Math.max(0, pos)); }
      return out;
    }
    /** 管 M の粒を、先頭から 1 間隔ずつの位置へ詰めて進める（電磁弁が開いている吸気中だけ） */
    stepM() {
      const arr = this.particles.filter(p => p.st === "tube" && p.tube === "M").sort((a, b) => b.s - a.s);
      const L = this.tubes.M.L, sp = this.spc.M, v = Math.max(80, 1.5 * Math.abs(this.flows(this.tc(this.t)).R)) * DT;
      const tg = this.mTargets(arr.length);
      arr.forEach((p, i) => { if (p.s < tg[i]) p.s = Math.min(tg[i], p.s + v); });
    }

    // ---------- 管のつながり ----------
    exitFar(p, over, F) {
      switch (p.tube) {
        case "A": this.enterTube(p, "B", over); break;
        case "B": this.enterRoom(p, "l", over, F.B); break;     // 肺へ。リフレクタガス（O₂）の印は肺胞の中では残し（届いたことが見える）、呼気で出るときに外す（2026-11-05 著者の判断）
        case "C": this.enterTube(p, "R", over); break;          // 呼気はリフレクタへ
        case "D": this.enterTube(p, "A", over); break;          // 回路の入口へ
        case "M": p.s = this.tubes.M.L - 1e-6; break;           // （M は流れでは動かないので通常は来ない）
        case "R":                                               // 奥の端 K：用手換気ではバッグへ（満杯なら PEEP/APL 弁から排出へ）。人工呼吸では PEEP/APL 弁から排出へ
          if (this.manual) this.enterRoom(p, "b", over, F.R); else this.scavenge(p, over, F.R);
          break;
      }
    }
    exitNear(p, over) {
      switch (p.tube) {
        case "B": this.enterTube(p, "C", over); break;
        case "D": this.enterTube(p, "R", over); break;          // 逆流してきた新鮮ガスはリフレクタへ
        case "R": if (p.refl) this.reflLeak++; this.enterTube(p, "D", over); break;   // 押し出されたガスは吸収装置へ
      }
    }
    supplyArrive(p, over, F, ph) {                              // 呼気中は吸収装置を逆向きに
      if (ph === "i") this.enterTube(p, "A", over); else this.enterTube(p, "D", this.tubes.D.L - over);
    }
    onLeave(p, store) { if (store === "l") p.refl = false; }    // 肺胞から出る呼気は患者のガス（リフレクタガスだった粒も CO₂ の色に）
    aging(ph) { return ph === "e" ? ["l", "b"] : []; }
    /** 患者の取り込み（「不足」の場面）：吸気の終わりに、肺胞の粒 uptake 個が血液へ取り込まれて消える。呼気はそのぶん少ない */
    takeUp() {
      for (let i = 0; i < this.uptake; i++) {
        const idx = this.pickExit("l");
        if (idx < 0) break;
        const p = this.byId.get(this.slots.l[idx]);
        this.slots.l[idx] = null;
        this.remove(p);
        if (this.n >= 0) this.uptaken++;
      }
    }

    /** リフレクタの中の O2 の粒の数と、O2 の境目が J から何粒目か（点検用） */
    reflStat() {
      const arr = this.particles.filter(p => p.st === "tube" && p.tube === "R").sort((a, b) => a.s - b.s);
      const n = arr.length, o2 = arr.filter(p => p.refl).length;
      const first = arr.findIndex(p => p.refl);
      return { total: n, o2, depth: first < 0 ? n : first };
    }

    /** リフレクタの中の、リフレクタガス（O2）と患者側のガスの境目の s（J からの道のり）。用手換気や、O2 がないときは null */
    boundaryS() {
      if (this.manual) return null;
      const arr = this.particles.filter(p => p.st === "tube" && p.tube === "R").sort((a, b) => a.s - b.s);
      const k = arr.findIndex(p => p.refl);
      if (k < 0) return null;
      return k === 0 ? Math.max(0, arr[0].s - this.spc.R / 2) : (arr[k - 1].s + arr[k].s) / 2;
    }
  }

  window.ReflectorSim = ReflectorSim;
})();
