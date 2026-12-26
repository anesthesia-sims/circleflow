/* SPDX-License-Identifier: MIT
 * CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
 */
/* 上昇式ベローズ回路のガスの粒シミュレーション（ブラウザ実行時）
 *
 * モデル
 *  - 粒 1 個 ＝ 一定体積のガス。1 本の流れの中では、粒は間隔 SP（px）で並ぶ。どの管も同じ断面とみなす
 *    （tubeSpacing で管ごとに係数を変えられる。係数 >1 は細い管）
 *  - 管（A〜E・余剰ガス S・供給路）は「押し出し流れ」。粒は弧長 s で表し、場面ごとの流量（粒/秒）×間隔 の
 *    速さで進む。管の端を越えた分は次の管に持ち越すので、合流点で止まらない
 *  - 粒はいつも管の中心線の上を動く（行き先を目で追いやすくするため）。合流点で 2 つの流れが同じ管に
 *    入って粒が近づきすぎたときは、管の中の均し（RELAX_*）で前後に離れる。
 *    以前は管の幅の中で左右に 2.4 px ずらす「レーン」を使っていたが、粒の直径（約 8.6 px）より小さく
 *    重なりはほとんど防げず、管の中心から外れた粒が目立つだけだったのでやめた（2026-11-02）
 *  - ためる場所（ベローズ・肺）は「よく混ざる部屋」。粒は固定の席に座り、出るときは選ばれた粒だけが
 *    口へ向かう。ほかの粒は動かない。選び方は決定的な擬似乱数（seed 固定）で、ベローズは底に近い席を、
 *    肺は古い粒を選びやすい。出る時刻は等間隔で、口に着いた粒はそのまま管の流れに乗る
 *  - 色：肺に入ると CO2 を含む（オレンジ）、吸収装置で CO2 が除かれる（黒）
 *  - 吸収剤：入口（下）から 9 層。CO2 を含む粒が吸収剤の層に入ると CO2 が除かれ、入口から数えて最初の
 *    まだ使える層とその上の 2 層が少しずつ使われる（0.6・0.3・0.1 の割合）。使用済みの帯（指示薬の紫）は
 *    入口から出口へ進む。全層を使い切ると CO2 は除かれない。押し出し流れの粒は吸収装置の入口付近で
 *    行き来するだけなので、除去の位置は層の入口にまとめ、使われる吸収剤の位置で前線を表す。
 *    容量は実際の数時間を数分に縮めた値。交換は時刻つきの出来事として記録し、巻き戻しても再現する
 *  - 時刻は固定刻み（DT）で進め、周期ごとに状態を保存する。巻き戻しは保存点から計算し直すので、
 *    どの時刻でも同じ状態になる（動画のコマ撮りにも使える）
 *  - 用手換気（geo.bag があるとき。2026-11-02）：切替弁を用手に倒した回路。ベローズの代わりに呼吸バッグが
 *    回路のガスをためる。流れの決まりはベローズと同じ（吸気は手で押したバッグから、呼気はバッグへ戻り、
 *    満杯になると APL 弁から余剰ガス排出装置へ）。管 E は合流点 → 切替弁 → APL 弁の分岐（VP）で、バッグの席は
 *    差し込み口を中心にバッグと一緒にふくらみ・しぼむ
 */
(function () {
  "use strict";

  const { Poly, DT, SimBase } = window.CircleFlowSim;

  class BellowsSim extends SimBase {
    constructor(geo, seed) {
      super(geo, seed, ["A", "B", "C", "D", "E"]);
      this.vb = geo.VT_B / geo.TI;                            // ベローズが送り出す流量（粒/秒）
      this.manual = !!geo.bag;
      this.absTube = "D";
      this.tubeText = { E: this.manual ? "Ebag" : "Event" };
      this.rooms.b = this.manual ? this.bagRoom([geo.nodes.VP, geo.nodes.BAGM], "E", geo.NB_FULL) : this.bellowsRoom();
      this.releases.push({ phase: "i", from: "e", at: this.CYC, store: "b", min: geo.NB_MIN, plan: (...a) => this.planSteady("E", this.vb, ...a) });
      this.releaseOrder = ["b", "l"];
      // 吸収装置のバイパス（1.7.0）：開くと管 D の道が吸収装置を迂回する道（geo.bypass）に替わり、CO2 は除かれない。
      // 1.7.1：常設のボタンはなく、見どころの段だけで開閉する（1.7.4）
      // 開閉は刻みの番号で記録し（bypEvents）、巻き戻して再生しても同じ時刻に開閉する
      this.tubeD = { normal: this.tubes.D, bypass: geo.bypass ? new Poly(geo.bypass) : null };
      this.spcD0 = this.spc.D;
      this.bypEvents = []; this.bypass = false;
      this.reset();
    }
    /** ベローズの席：3 列 × 5 段のうち 14（最上段の中央は使わない）。底に近い席ほど出入りしやすい */
    bellowsRoom() {
      const { HXc, BBOT } = this.g.bellows, seats = [];
      for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) if (!(r === 4 && c === 1)) seats.push([c, r]);
      const low = i => 1 / (seats[i][1] + 1);
      return { seats, mouth: [this.g.nodes.VP, [HXc, BBOT - 3]], tube: "E", full: this.g.NB_FULL, text: "bellows", inWeight: low, outWeight: low,
               xy: (i, tc) => {
                 const [c, r] = seats[i], h = Math.max(0, (BBOT - 5) - (this.plateTop(tc) + 6));
                 return [HXc + (c - 1) * 12, (BBOT - 5) - h * (r + 0.5) / 5];
               } };
    }

    /** 時刻 tc（周期内）の各管の流れの速さ（px/s、＋は管の向き）＝ 流量（粒/秒）× その管の粒の間隔 */
    flows(tc) {
      const s = this.spc, FG = this.FG, vb = this.vb;
      if (tc < this.TI) {
        return { A: (vb + FG) * s.A, B: (vb + FG) * s.B, C: 0, D: vb * s.D, E: -vb * s.E };
      }
      const ex = this.exRate(tc - this.TI);
      return { A: 0, B: -ex * s.B, C: ex * s.C, D: -FG * s.D, E: (ex + FG) * s.E };
    }

    plateTop(tc) {
      const { keyT, keyS, BBOT, BTOP } = this.g.bellows;
      for (let i = 0; i < keyT.length - 1; i++) {
        if (keyT[i] <= tc && tc <= keyT[i + 1]) {
          const v = keyT[i + 1] > keyT[i] ? keyS[i] + (keyS[i + 1] - keyS[i]) * (tc - keyT[i]) / (keyT[i + 1] - keyT[i]) : keyS[i + 1];
          return BBOT - v * (BBOT - BTOP);
        }
      }
      return BTOP;
    }

    seedParticles() {
      const g = this.g;
      this.seedTubes({ A: () => false, B: () => true, C: () => true, E: () => true, D: s => s < g.absD[1] });   // B（気管）は吸気の始めには呼気が残っている
      this.seedRoom("b", g.NB_FULL, true);
      this.seedRoom("l", g.LUNG_MIN);
    }

    // ---------- 管のつながり ----------
    exitFar(p, over, F) {
      switch (p.tube) {
        case "A": this.enterTube(p, "B", over); break;
        case "B": this.enterRoom(p, "l", over, F.B); break;     // 肺へ
        case "C": this.enterTube(p, "E", over); break;          // 呼気の流れ
        case "D": this.enterTube(p, "A", over); break;          // 回路の入口へ
        case "E": this.enterRoom(p, "b", over, F.E); break;     // 人工呼吸器の口：ベローズへ、満杯なら余剰ガス弁へ
      }
    }
    exitNear(p, over) {
      switch (p.tube) {
        case "B": this.enterTube(p, "C", over); break;
        case "D": this.enterTube(p, "E", over); break;          // 逆流してきた新鮮ガス
        case "E": this.enterTube(p, "D", over); break;          // 吸収装置へ
      }
    }
    supplyArrive(p, over, F, ph) {
      if (ph === "i") this.enterTube(p, "A", over);             // 新鮮ガス
      else this.enterTube(p, "D", this.tubes.D.L - over);       // 呼気中は吸収装置側へ逆流
    }

    // ---------- 吸収装置のバイパス（1.7.0） ----------
    /** いまの時刻でバイパスを開く／閉じる（記録して、巻き戻し後の再生でも同じ時刻に開閉する） */
    setBypass(on) {
      if (!this.tubeD.bypass || on === this.bypass) return;
      this.bypEvents = this.bypEvents.filter(e => e.n !== this.n + 1);
      this.bypEvents.push({ n: this.n + 1, on });      // 次の刻みで切り替える（step の中で applyBypass が呼ばれる）
      for (const k of [...this.checkpoints.keys()]) if (k * this.STEPS_PER_CYC > this.n) this.checkpoints.delete(k);
    }
    /** 管 D の道を切り替える。rescale のときは D の粒の位置を道の長さの比で合わせる（復元のときは粒の位置がその道のものなので合わせない） */
    applyBypass(on, rescale) {
      const to = on ? this.tubeD.bypass : this.tubeD.normal;
      if (!to) return;
      if (rescale && to !== this.tubes.D) { const k = to.L / this.tubes.D.L; for (const p of this.particles) if (p.st === "tube" && p.tube === "D") p.s *= k; }
      this.tubes.D = to; this.spc.D = this.spcD0 * to.L / this.tubeD.normal.L; this.bypass = on;
    }
    /** 刻み n の時点でバイパスが開いているか（記録から） */
    bypassAt(n) { let on = false; for (const e of this.bypEvents) if (e.n <= n) on = e.on; return on; }
    /** 刻み n0 より後の保存点を捨て、いまが n0 以降ならその前の保存点に戻す（次の seek で記録どおりに進め直す） */
    _resetFrom(n0) {
      for (const k of [...this.checkpoints.keys()]) if (k * this.STEPS_PER_CYC >= n0) this.checkpoints.delete(k);
      if (this.n < n0) return;
      let kk = null;
      for (const k of this.checkpoints.keys()) if (k * this.STEPS_PER_CYC < n0 && (kk === null || k > kk)) kk = k;
      if (kk !== null) { this.restore(this.checkpoints.get(kk)); this.trail = []; }
    }
    /** 時刻（秒）を決めて開閉を予約する（1.7.4、見どころの段）。plan = [[時刻, 開くか], ...]。一時停止・速さ・巻き戻しに関係なく同じ時刻に開閉する */
    scheduleBypass(plan) {
      if (!this.tubeD.bypass) return;
      this.clearBypass();
      this.bypEvents = plan.map(([T, on]) => ({ n: Math.floor(T / DT + 1e-6) + 1, on }));
      this._resetFrom(Math.min(...this.bypEvents.map(e => e.n)));
    }
    /** 開閉の記録をすべて消して、閉じた回路に戻す */
    clearBypass() {
      if (!this.bypEvents.length) return;
      const n0 = Math.min(...this.bypEvents.map(e => e.n));
      this.bypEvents = [];
      this._resetFrom(n0);
      this.applyBypass(false, false);
    }
    absorbCO2() { if (!this.bypass) super.absorbCO2(); }        // バイパス中：粒は吸収剤を通らない
    timedEvents() { for (const e of this.bypEvents) if (e.n === this.n) this.applyBypass(e.on, true); }   // 記録した時刻でバイパスを開閉（再生時）
    restore(snap) {
      super.restore(snap);
      this.applyBypass(this.bypassAt(this.n), false);           // その時刻の道に戻す
    }
  }

  window.BellowsSim = BellowsSim;
})();
