// SPDX-License-Identifier: MIT
// CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
/* 粒のシミュレーションを SVG に描く（ブラウザだけで使う。計算は sim_common.js と方式ごとの sim_*.js）。
 * CircleFlowSim.render(sim, layer)：layer は図の中の粒の <g>。要素は使い回し、値が変わったときだけ書き込む */
(function () {
  "use strict";
  const { C_FRESH, C_CO2, simText } = window.CircleFlowSim;
  const NS = "http://www.w3.org/2000/svg";
  const C_REFL = "#7a7a7a";                               // リフレクタガス（O2）の粒：駆動ガスと同じ灰（押すためのガス）
  const SQ = 6.2;                                         // その四角の一辺

  const make = (tag, attrs) => {
    const el = document.createElementNS(NS, tag);
    for (const k of Object.keys(attrs)) el.setAttribute(k, attrs[k]);
    return el;
  };
  const show = (el, on) => { const v = on ? "" : "none"; if (el.style.display !== v) el.style.display = v; };

  function render(sim, layer) {
    if (!layer._pool) {
      layer._pool = []; layer._sq = [];
      layer._trail = make("polyline", { fill: "none", stroke: "#d33", "stroke-width": "2", "stroke-opacity": "0.6", "stroke-linejoin": "round" });
      layer._ring = make("circle", { r: "8", fill: "none", stroke: "#d33", "stroke-width": "2.2" });
      layer.appendChild(layer._trail); layer.appendChild(layer._ring);
    }
    // リフレクタガス（O2）の粒は四角（押すためのガス）、患者側のガスは丸。形で区別する（2026-11-05）
    let i = 0, j = 0;
    for (const p of sim.particles) {
      const [x, y] = sim.xy(p);
      if (p.refl) drawParticle(layer._sq[j++] || addTo(layer, layer._sq, "rect", { width: SQ, height: SQ, rx: "0.8", fill: C_REFL }), p, x - SQ / 2, y - SQ / 2, true);
      else drawParticle(layer._pool[i++] || addTo(layer, layer._pool, "circle", { r: "3.3" }), p, x, y, false);
    }
    for (; i < layer._pool.length; i++) show(layer._pool[i], false);
    for (; j < layer._sq.length; j++) show(layer._sq[j], false);
    if (sim.boundaryS) drawTint(sim, layer);
    drawAbsorbent(sim, layer);
    const tp = sim.tracked !== null ? sim.byId.get(sim.tracked) : null;
    show(layer._ring, tp); show(layer._trail, tp);
    if (tp) {
      const [x, y] = sim.xy(tp);
      layer._ring.setAttribute("cx", x.toFixed(1)); layer._ring.setAttribute("cy", y.toFixed(1));
      layer._trail.setAttribute("points", sim.trail.filter(q => sim.t - q[0] <= sim.CYC * 2).map(q => q[1].toFixed(1) + "," + q[2].toFixed(1)).join(" "));
    }
  }
  function addTo(layer, pool, tag, attrs) {
    const el = make(tag, { ...attrs, stroke: "#fff", "stroke-width": "1" });
    el.style.cursor = "pointer";
    layer.insertBefore(el, layer._trail);
    pool.push(el);
    return el;
  }
  // 粒の要素は再利用する。別の粒や巻き戻しにも対応するため、前回の表示値は要素ごとに覚える。
  function drawParticle(el, p, x, y, square) {
    const sx = x.toFixed(1), sy = y.toFixed(1);
    if (el._px !== sx) { el.setAttribute(square ? "x" : "cx", sx); el._px = sx; }
    if (el._py !== sy) { el.setAttribute(square ? "y" : "cy", sy); el._py = sy; }
    if (!square) {
      const color = p.co2 ? C_CO2 : C_FRESH;
      if (el._color !== color) { el.setAttribute("fill", color); el._color = color; }
    }
    if (el._pid !== p.id) { el.dataset.id = p.id; el._pid = p.id; }
    show(el, true);
  }
  /** リフレクタガス（O2）のいる範囲（境目から奥の端 K まで）の管腔を薄い灰で塗る（2026-11-05 著者と相談、案 A）。押すためのガスの部屋
   *  （上昇式ベローズのハウジング、ガスモジュールの下りの管）と同じ色。塗りの端がそのまま境目になる。名前は常には出さず、塗った範囲に
   *  ポインターを重ねたとき（スマートフォンでは触れたとき 1.5 秒）だけ出す。O2 がリフレクタにないときは塗らない */
  function drawTint(sim, layer) {
    if (!layer._tint) {
      const tint = document.createElementNS(NS, "polyline");
      tint.setAttribute("fill", "none"); tint.setAttribute("stroke", "#e6e6e6"); tint.setAttribute("stroke-width", "7");
      tint.setAttribute("stroke-linejoin", "round"); tint.setAttribute("pointer-events", "none");
      layer.insertBefore(tint, layer.firstChild);                  // 粒の下に敷く
      const hit = document.createElementNS(NS, "polyline");          // ポインターを受ける透明な太い線（粒の上。クリックは図の側で座標から扱う）
      hit.setAttribute("fill", "none"); hit.setAttribute("stroke", "#000"); hit.setAttribute("stroke-opacity", "0"); hit.setAttribute("stroke-width", "16");
      hit.setAttribute("stroke-linejoin", "round"); hit.setAttribute("pointer-events", "stroke");
      const tip = document.createElementNS(NS, "text");
      tip.setAttribute("font-size", "13"); tip.setAttribute("fill", "#333"); tip.setAttribute("pointer-events", "none");
      tip.setAttribute("stroke", "#fff"); tip.setAttribute("stroke-width", "3.5"); tip.setAttribute("paint-order", "stroke");
      tip.style.display = "none";
      layer.appendChild(hit); layer.appendChild(tip);
      const svg = layer.ownerSVGElement;
      const place = ev => {
        const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
        const q = pt.matrixTransform(svg.getScreenCTM().inverse());
        const T = simText(), name = T.reflGas.charAt(0).toUpperCase() + T.reflGas.slice(1);
        tip.textContent = name;
        tip.setAttribute("x", (q.x + 10).toFixed(1)); tip.setAttribute("y", (q.y - 12).toFixed(1));
        tip.style.display = "";
      };
      let timer = null;
      hit.addEventListener("pointermove", ev => { if (ev.pointerType === "mouse") place(ev); });
      hit.addEventListener("pointerleave", ev => { if (ev.pointerType === "mouse") tip.style.display = "none"; });
      hit.addEventListener("pointerdown", ev => {
        if (ev.pointerType === "mouse") return;
        place(ev); clearTimeout(timer); timer = setTimeout(() => { tip.style.display = "none"; }, 1500);
      });
      layer._tint = { tint, hit, tip };
    }
    const b = layer._tint, s = sim.boundaryS();
    if (s === null) { b.tint.style.display = "none"; b.hit.style.display = "none"; b.tip.style.display = "none"; return; }
    const R = sim.tubes.R, L = R.L, pts = [];
    for (let u = s; u < L; u += 4) pts.push(R.xy(u));
    pts.push(R.xy(L));
    const str = pts.map(q => q[0].toFixed(1) + "," + q[1].toFixed(1)).join(" ");
    b.tint.setAttribute("points", str); b.hit.setAttribute("points", str);
    b.tint.style.display = ""; b.hit.style.display = "";
  }
  /** 吸収剤の粒を使用率に合わせて塗る（未使用：白 → 使い切り：紫）。前線の層では粒ごとに少しずらす */
  function drawAbsorbent(sim, layer) {
    const svg = layer.ownerSVGElement;
    if (!svg) return;
    if (!layer._abs) {
      layer._abs = Array.from(svg.querySelectorAll("[data-absrow]")).map((el, i) => ({
        el, row: +el.getAttribute("data-absrow"), j: ((i * 0.6180339887) % 1 - 0.5) * 0.5, last: "",
      }));
    }
    const f = sim.absFresh, u = sim.absUsedC;
    for (const gr of layer._abs) {
      const a = sim.absUse[gr.row];
      const v = Math.min(1, Math.max(0, a + gr.j * 4 * a * (1 - a)));
      const col = "rgb(" + [0, 1, 2].map(i => Math.round(f[i] + (u[i] - f[i]) * v)).join(",") + ")";
      if (col !== gr.last) { gr.el.setAttribute("fill", col); gr.last = col; }
    }
  }

  window.CircleFlowSim.render = render;
})();
