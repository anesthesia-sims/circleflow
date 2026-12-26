/* SPDX-License-Identifier: MIT
 * CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
 */
/* ピストン式回路（Dräger Fabius 型）のガスの粒シミュレーション（ブラウザ実行時）
 *
 * 上昇式ベローズ版（sim_bellows.js）と同じ決まりで動かす。違うのは回路のつながりと部屋：
 *  - 管：A 吸気側（ピストンの口 → 吸気弁 → Y）、B 気管（死腔）、C 呼気側（Y → 呼気弁 → PEEP/Pmax 弁 → 分岐 NX）、
 *        F 吸収装置側（NX → 吸収装置 → 新鮮ガスの入口）、G デカップリング弁側（新鮮ガスの入口 → ピストンの口）、
 *        P ピストンの口（分岐 → シリンダー）、H 呼吸バッグ側（NX → APL 弁の分岐）、S 余剰ガス
 *  - 部屋：シリンダー（c）、呼吸バッグ（g）、肺胞（l）。どれも「よく混ざる部屋」で、粒は固定の席に座る
 *  - 場面：吸気（0〜TI）ピストンが押し上がり、シリンダーのガスを患者へ。デカップリング弁は閉じ、新鮮ガスは
 *    吸収装置を逆に通って呼吸バッグへ。呼気①（TI〜T2）呼気がバッグへ。呼気②（T2〜T3）ピストンが下がり、
 *    バッグのガス（吸収装置を通る）と新鮮ガスをデカップリング弁から吸い込む。T3〜周期の終わりはピストンが止まり、
 *    新鮮ガスはまたバッグへ。バッグが満杯（NG_FULL）になると、入ってきたガスは APL バイパス弁（用手換気では APL 弁）から余剰ガス排出装置へ
 *  - 患者に入る量はピストンが送る量（VT_P）で、新鮮ガスの量によらない（新鮮ガス・デカップリング）
 *  - 部屋から出る粒は、管の遠い端の空きを埋める時刻から間隔ごとに口に着くよう予定を組む（上昇式ベローズ版と同じ）。
 *    バッグから出る量は、ピストンが吸い込む量から新鮮ガスと呼気の残りを引いた分で、呼気の曲線に合わせて変わる
 *  - 吸収剤・圧の均し・新鮮ガスの到着のずらし（supplyPhase）・交換の記録も上昇式ベローズ版と同じ
 *  - 用手換気（geo.manual。2026-11-02）：ピストンは上で止まり、シリンダーは空。吸気（0〜TI）は手で押した呼吸バッグの
 *    ガスが APL 弁の分岐 → 吸収装置 → 新鮮ガスの入口（新鮮ガスと合わさる）→ デカップリング弁 → 吸気弁 → 患者へ。
 *    呼気（TI〜周期の終わり）は呼気と、吸収装置を逆に通った新鮮ガスがバッグへ戻り、満杯になると APL 弁から排出。
 *    バッグから出る量は VT_P から吸気中の新鮮ガスを引いた分（一定の速さ）
 */
(function () {
  "use strict";

  const { pathLen, interp, DT, LEAD, SimBase } = window.CircleFlowSim;
  const BAG_EXIT_RATIO = 2;                 // 呼気②でバッグから出る粒の速さ：管 H の流れの何倍まで（2026-11-04）
  const BAG_EXIT_MAX_LEAD = 1.2;            // そのために出発を早める時間の上限（秒）

  class PistonSim extends SimBase {
    constructor(geo, seed) {
      super(geo, seed, ["A", "B", "C", "F", "G", "P", "H"]);
      this.T2 = geo.T2; this.T3 = geo.T3;
      this.vp = this.VT / this.TI;                          // 吸気のピストンの送り出し（粒/秒）
      this.vd = this.VT / (this.T3 - this.T2);              // 呼気②のピストンの吸い込み（粒/秒）
      this.manual = !!geo.manual;                           // 用手換気
      this.vbag = (this.VT - this.FG * this.TI) / this.TI;  // 用手換気の吸気でバッグから押し出す量（粒/秒）
      this.rooms.g = this.bagRoom([geo.nodes.APL, geo.nodes.BAGM], "H", geo.NG_FULL);
      this.rooms.c = this.cylinderRoom();
      this.releases = [this.lungRelease("e1"), ...(this.manual ? [
        { phase: "i", from: "e1", at: this.CYC, store: "g", min: 1, plan: (...a) => this.planSteady("H", this.vbag, ...a) },   // 呼吸バッグを一定の速さで押す
      ] : [
        { phase: "e2", from: "e1", at: this.T2, store: "g", min: 1, plan: (...a) => this.planBag(...a) },
        { phase: "i", from: "e3", at: this.CYC, lead: Infinity, store: "c", min: geo.NC_MIN, max: geo.NC_FULL,   // ピストンが止まってから組む（口の管 P は止まっている）
          plan: (...a) => this.planSteady("P", this.vp, ...a) },
      ])];
      this.releaseOrder = ["c", "l", "g"];
      this.reset();
    }
    /** シリンダーの席：3 列 × 5 段（段 0 が口に近い上） */
    cylinderRoom() {
      const cy = this.g.cylinder, top = cy.top + 1, seats = [];
      for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) seats.push([c, r]);
      const near = i => 1 / (seats[i][1] + 1);
      return { seats, mouth: [this.g.nodes.CYLM], tube: "P", text: "cyl", inWeight: near, outWeight: near,
               xy: (i, tc) => {
                 const [c, r] = seats[i], h = Math.max(0, interp(cy.keyT, cy.keyY, tc) - 3 - top);
                 return [cy.x + (c - 1) * 12, top + h * (r + 0.5) / 5];
               } };
    }

    // ---------- 時刻と場面 ----------
    phase(tc) {
      // 3.6 秒が剰余で 3.599999… になってもバーと同じ刻みで呼気②へ移る。
      // 流速の連続関数や粒の位置に渡す時刻は丸めない。
      const c = window.CircleFlowSim.breathTime(tc, this.CYC);
      return c < this.TI ? "i" : this.manual || c < this.T2 ? "e1" : c < this.T3 ? "e2" : "e3";
    }
    phaseStart(ph) { return { i: 0, e1: this.TI, e2: this.T2, e3: this.T3 }[ph]; }

    /** 各管の流れの速さ（px/s、＋は管の向き） */
    flows(tc) {
      const s = this.spc, FG = this.FG, ph = this.phase(tc);
      if (this.manual && ph === "i") {                      // 用手換気の吸気：バッグ → 吸収装置 → デカップリング弁 → 患者
        const v = this.vbag;
        return { A: (v + FG) * s.A, B: (v + FG) * s.B, C: 0, F: v * s.F, G: (v + FG) * s.G, P: 0, H: -v * s.H };
      }
      if (ph === "i") return { A: this.vp * s.A, B: this.vp * s.B, C: 0, F: -FG * s.F, G: 0, P: -this.vp * s.P, H: FG * s.H };
      const ex = this.exRate(tc - this.TI);
      if (ph === "e2") {
        return { A: 0, B: -ex * s.B, C: ex * s.C, F: (this.vd - FG) * s.F, G: this.vd * s.G, P: this.vd * s.P,
                 H: (ex - (this.vd - FG)) * s.H };
      }
      return { A: 0, B: -ex * s.B, C: ex * s.C, F: -FG * s.F, G: 0, P: 0, H: (ex + FG) * s.H };
    }

    seedParticles() {
      const g = this.g;
      this.seedTubes({ A: () => false, B: () => true, C: () => true, F: s => s < g.absD[0], G: () => false, P: () => false, H: () => true });
      if (!this.manual) this.seedRoom("c", g.NC_FULL, true, false);   // 用手換気ではシリンダーは空
      this.seedRoom("g", Math.round(g.bag.keyN[0]));
      this.seedRoom("l", g.LUNG_MIN);
    }

    // ---------- 管のつながり ----------
    exitFar(p, over, F) {
      switch (p.tube) {
        case "A": this.enterTube(p, "B", over); break;
        case "B": this.enterRoom(p, "l", over, F.B); break;              // 肺胞へ
        case "C": this.enterTube(p, F.F > 0 ? "F" : "H", over); break;   // 呼気②は吸収装置へ、ほかはバッグ側へ
        case "F": this.enterTube(p, "G", over); break;                   // 吸収装置を抜けてデカップリング弁へ
        case "G": this.enterTube(p, this.manual ? "A" : "P", over); break;   // 用手換気ではそのまま吸気側へ
        case "P": this.enterRoom(p, "c", over, F.P); break;              // シリンダーへ
        case "H": this.enterRoom(p, "g", over, F.H); break;              // 呼吸バッグへ。満杯なら余剰ガス排出装置へ
      }
    }
    exitNear(p, over) {
      switch (p.tube) {
        case "B": this.enterTube(p, "C", over); break;
        case "F": this.enterTube(p, "H", over); break;        // 逆流してきた新鮮ガスはバッグへ
        case "H": this.enterTube(p, "F", over); break;        // バッグのガスは吸収装置へ
        case "P": this.enterTube(p, "A", over); break;        // シリンダーのガスは吸気側へ
      }
    }
    supplyArrive(p, over, F) {
      if (F.G > 0) this.enterTube(p, "G", over);              // ピストンが吸い込むときはデカップリング弁へ
      else this.enterTube(p, "F", this.tubes.F.L - over);     // ほかは吸収装置を逆に通ってバッグへ
    }

    // ---------- 部屋から出る粒の予定 ----------
    /** 呼吸バッグ：呼気②のあいだ、ピストンが吸い込む量のうち新鮮ガスと呼気で足りない分を出す（速さは呼気の曲線で変わる） */
    planBag(tPhase, gap0, nAvail) {
      const sp = this.spc.H, h = 0.002, dur = this.T3 - this.T2;
      const speed = u => Math.max(0, this.vd - this.FG - this.exRate(this.T2 - this.TI + u)) * sp;   // 管 H の流れ（px/秒）
      let D = 0;
      for (let u = 0; u < dur; u += h) D += speed(u + h / 2) * h;
      const { V1, n } = this.planCount(sp, D, gap0, nAvail), out = [];
      let X = 0, u = 0;
      for (let k = 1; k <= n; k++) {
        const target = V1 + (k - 1) * sp;
        while (X < target - 1e-9 && u < dur) { X += speed(u + h / 2) * h; u += h; }
        const tArr = tPhase + Math.min(u, dur) + DT;
        // 出発を早める時間：管 H の流れが遅いときは、バッグから口までの道のりを流れの BAG_EXIT_RATIO 倍の速さで進める時間だけ前に出る
        // （上限 BAG_EXIT_MAX_LEAD 秒。呼気②の始まる LEAD 秒前より早くは出ない）。到着時刻は変えないので、粒の数の収支は変わらない（2026-11-04）
        const lead = Math.min(Math.max(LEAD, this.bagExitLen() / (BAG_EXIT_RATIO * Math.max(speed(Math.min(u, dur)), 1))), BAG_EXIT_MAX_LEAD, tArr - (tPhase - LEAD));
        out.push({ t: tArr, lead });
      }
      return out;
    }
    /** 呼吸バッグの席から口（BAGM）を通って APL の分岐までの道のりの平均（px） */
    bagExitLen() {
      const nd = this.g.nodes, tc = this.T2;
      let s = 0; for (let i = 0; i < this.rooms.g.seats.length; i++) s += pathLen([this.slotXY("g", i, tc), nd.BAGM, nd.APL]);
      return s / Math.max(1, this.rooms.g.seats.length);
    }
  }

  window.PistonSim = PistonSim;
})();
