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

  const { DT, RELAX_V, SimBase } = window.CircleFlowSim;

  class BlowerSim extends SimBase {
    constructor(geo, seed) {
      super(geo, seed, ["A", "B", "C", "F", "W", "H"]);
      this.manual = !!geo.manual;
      this.vbag = (this.VT - this.FG * this.TI) / this.TI;    // 吸気でバッグから引く量（粒/秒）
      this.inspCirc = geo.inspCirc || 0;                      // 「吸気中も循環」の比較用。標準では 0
      this.circ = geo.CIRC || 0;                              // 呼気中の循環流（粒/秒。用手換気は 0）
      this.stateKeys = [...this.stateKeys, "routed", "routes", "inspPassed"];
      this.rooms.g = this.bagRoom([geo.nodes.APL, geo.nodes.BAGM], "H", geo.NG_FULL);
      this.releases.push({ phase: "i", from: "e", at: this.CYC, store: "g", min: 1, plan: (...a) => this.planSteady("H", this.vbag, ...a) });   // 用手換気：手が呼吸バッグから一定の速さで押す
      this.releaseOrder = ["l", "g"];
      this.reset();
    }
    // 人工呼吸は管の端の通過を刻みの番号から決めるので、周期内の時刻も刻みの番号から作る
    stepTc() {
      const N = this.STEPS_PER_CYC;
      return this.manual ? super.stepTc() : ((this.n % N + N) % N) * DT;
    }

    /** 各管の流れの速さ（px/s、＋は管の向き） */
    flows(tc) {
      const s = this.spc, FG = this.FG;
      if (tc < this.TI) {                           // 吸気：バッグ → 吸収装置 → ブロワ → 新鮮ガスと合流 → 患者
        const v = this.vbag, c = this.inspCirc;
        return { A: (v + FG + c) * s.A, B: (v + FG) * s.B, C: c * s.C, F: (v + c) * s.F, W: (v + c) * s.W, H: -v * s.H };
      }
      const ex = this.exRate(tc - this.TI), c = this.circ;
      if (!c) return { A: 0, B: -ex * s.B, C: ex * s.C, F: -FG * s.F, W: -FG * s.W, H: (ex + FG) * s.H };   // 用手換気：新鮮ガスはブロワと吸収装置を逆に通ってバッグへ
      // 人工呼吸：循環流 c がブロワ → 吸気弁 → Y → 呼気側と一周し、新鮮ガスはそれに乗って Y へ。NX で c だけが吸収装置へ戻り、呼気＋新鮮ガスはバッグへ
      return { A: (c + FG) * s.A, B: -ex * s.B, C: (ex + c + FG) * s.C, F: c * s.F, W: c * s.W, H: (ex + FG) * s.H };
    }

    reset() {
      // 表示開始からの累計。吸収剤の交換には連動させない。用手換気は逆流するため対象外。
      this.inspPassed = 0;
      this.routes = this.manual ? null : { bag: 0, turn: 0, direct: 0 };
      this.routed = 0;
      super.reset();
    }
    seedParticles() {
      const g = this.g, co2 = { A: () => false, B: () => true, C: () => true, F: s => s < g.absD[0], W: () => false, H: () => true };
      if (this.manual) this.seedTubes(co2);
      else for (const nm of this.tubeNames) {                 // 人工呼吸：管ごとの粒の数を決めて等間隔に
        const L = this.tubes[nm].L, n = g.tubeCapacity[nm];
        for (let i = 0; i < n; i++) { const s = (i + 0.5) * (L / n); this.add({ st: "tube", tube: nm, s, co2: co2[nm](s) }); }
      }
      this.seedRoom("g", Math.round(g.bag.keyN[0]));
      this.seedRoom("l", g.LUNG_MIN);
    }

    // ---------- 管のつながり ----------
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
      super.enterTube(p, nm, s);
    }
    exitFar(p, over, F) {
      switch (p.tube) {
        case "A":
          // 吸気中に Y から呼気側へ分かれる粒だけを数える。C の出口を通るのは別の粒。
          if (F.B > 0 && F.side && this.n >= 0) this.inspPassed++;
          this.enterTube(p, F.B > 0 && !F.side ? "B" : "C", over);
          break;
        case "B": this.enterRoom(p, "l", over, F.B); break;          // 肺胞へ
        case "C":  // 用手換気では常に H。人工呼吸では積算した循環流の分だけ F へ。
          this.enterTube(p, F.side ? "F" : "H", over); break;
        case "F": this.enterTube(p, "W", over); break;               // 吸収装置を抜けてブロワへ
        case "W": this.enterTube(p, "A", over); break;               // ブロワを抜けて吸気側へ（新鮮ガスの入口で合流）
        case "H": this.enterRoom(p, "g", over, F.H); break;          // 呼吸バッグへ。満杯なら余剰ガス排出装置へ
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
    supplyArrive(p, over, F) {
      if (F.A > 0) this.enterTube(p, "A", over);              // 吸気中はそのまま患者へ。人工呼吸の呼気中は循環流に乗って Y へ
      else this.enterTube(p, "W", this.tubes.W.L - over);     // 用手換気の呼気中：ブロワと吸収装置を逆に通ってバッグへ
    }

    // ---------- 人工呼吸：部屋から出る粒の予定と、管の移送（用手換気は共通の決まりのまま） ----------
    scheduleReleases(ph, tPhase) {
      if (this.manual) super.scheduleReleases(ph, tPhase); else this.planAutomatic(ph, tPhase);
      this.routed = 0;
    }
    planAhead(ph, tc) { if (this.manual) super.planAhead(ph, tc); }
    moveFirst(F, tc) {
      if (this.manual) return super.moveFirst();
      const rest = this.particles.filter(p => p.st !== "tube");   // この刻みで管に入る粒は、次の刻みから進む
      this.transport(F, tc);
      return rest;
    }
    relaxTubes() { if (this.manual) super.relaxTubes(); }
    // 人工呼吸では管端を通る時刻を、呼吸相ごとの積算量が半整数になる点にそろえる。
    // 肺胞・バッグの中の粒は、その時刻に管の入口に着くよう先に動き出す。
    planAutomatic(ph, tPhase) {
      if (ph === 'i') {
        this.rel.l = Array.from({length: this.VT}, (_, j) =>
          tPhase + this.TI - this.tau * Math.log(1 - (j + 0.5) / this.VT * this.exNorm));
      }
      if (ph === 'e' || this.lastPhase === null) {
        const start = ph === 'i' ? tPhase : tPhase + this.CYC - this.TI;
        this.rel.g = Array.from({length: Math.round(this.vbag * this.TI)}, (_, j) =>
          start + (j + 0.5) / this.vbag);
      }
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
      for (const nm of this.tubeNames) {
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
  }

  window.BlowerSim = BlowerSim;
})();
