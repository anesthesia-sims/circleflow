# SPDX-License-Identifier: MIT
"""ブロワ式の分解能検査。計算済みの範囲をオフラインで比較する。"""
import json
from html import escape
from pathlib import Path

TEXT = {
    'ja': (
        'ブロワ式で、粒を小さくすると何が変わる？',
        '最初の15呼吸で供給した新鮮ガスのうち、35呼吸目までに一度でも肺胞に届いた割合を比べます。帯は供給開始のタイミングを16通りに変えたときの最小値から最大値までを示します。',
        '新鮮ガス', '低流量', '多め', '1粒の分割数', '管内だけを細分化', '供給側も細分化',
        '連続流の計算値', '差 {n} ポイント',
        '分割数を1から256に変えてみましょう。供給側も細かくすると、ガスが入るタイミングの影響が小さくなります。',
        '人工呼吸の参照計算です。バッグ内は均一に混ざると仮定しています。画面の粒の動きは変わりません。実機の測定値やCO₂濃度、再呼吸率を示すものではありません。'),
    'en': (
        'Blower model · What changes with smaller particles?',
        'What fraction of the fresh gas supplied in the first 15 breaths reaches the alveoli at least once by breath 35? Each band spans the minimum and maximum across 16 supply start times.',
        'Fresh gas', 'Low flow', 'High', 'Parts per particle', 'Split in the circuit only', 'Split at the inlet too',
        'Continuous flow estimate', 'Spread {n} pp',
        'Try changing 1 to 256. Smaller pulses at the inlet reduce sensitivity to supply timing.',
        'This calculation assumes mechanical ventilation and uniform mixing in the bag. It leaves the animation unchanged. The values do not measure device performance, CO₂ concentration or rebreathing.'),
    'zh': (
        '鼓风机式 · 粒子越小，结果有何变化？',
        '前 15 次呼吸供应的新鲜气体中，到第 35 次呼吸结束时至少到达过肺泡一次的比例是多少？色带表示 16 种供气起始时间下的最小值和最大值之间的范围。',
        '新鲜气体', '低流量', '高流量', '每个粒子的细分数', '仅细分管路内的粒子', '同时细分供气端的粒子',
        '连续气流计算值', '相差 {n} 个百分点',
        '试着把细分数从 1 改为 256。供气端的粒子也变小时，供气时机对结果的影响会减小。',
        '参考计算采用机械通气，假设储气囊内气体混合均匀。动画不随此设置变化。数值不代表实际机器的测量值、CO₂ 浓度或重复吸入比例。'),
    'tw': (
        '鼓風機式 · 粒子越小，結果有何改變？',
        '前 15 次呼吸供應的新鮮氣體中，到第 35 次呼吸結束時至少到達過肺泡一次的比例是多少？色帶表示 16 種供氣起始時間下的最小值與最大值之間的範圍。',
        '新鮮氣體', '低流量', '高流量', '每個粒子的細分數', '只細分管路內的粒子', '同時細分供氣端的粒子',
        '連續氣流計算值', '相差 {n} 個百分點',
        '試著將細分數從 1 改為 256。供氣端的粒子也變小時，供氣時機對結果的影響會減小。',
        '參考計算採用機械通氣，假設呼吸袋內氣體混合均勻。動畫不隨此設定改變。數值不代表實際機器的測量值、CO₂ 濃度或重複吸入比例。'),
}

CSS = """
.cf-ref {clear:both; margin:14px 0; padding:12px 14px; border:1px solid #b7cee7; border-radius:10px;
  background:#f6f9fe; color:#192f4b; line-height:1.6; font-size:14px; overflow-wrap:anywhere}
.cf-ref summary {cursor:pointer;color:#184f95;font-weight:700}
.cf-ref p {margin:11px 0}
.cf-ref p:last-child {font-size:12px;color:#48586b;margin-bottom:0}
.cf-ref .rf-options, .cf-ref .rf-line {display:flex;align-items:center;flex-wrap:wrap;gap:6px 16px}
.cf-ref label {display:flex;align-items:center;flex-wrap:wrap;gap:6px}
.cf-ref select {font:inherit;min-height:36px;max-width:100%;border-radius:6px;padding:3px 6px;background:white;color:#184f95;border:1px solid #86a4cc}
.cf-ref .rf-out {font-variant-numeric:tabular-nums;margin:12px 0}
.cf-ref .rf-line {justify-content:space-between;margin:14px 0 4px;gap:2px 10px}
.cf-ref .rf-line span {font-size:13px}
.cf-ref .rf-track {background:repeating-linear-gradient(90deg,#c5d1de 0 1px,transparent 1px 25%),#e0e8f2;
  position:relative;height:16px;border-right:1px solid #c5d1de}
.cf-ref .rf-track i {position:absolute;inset-block:2px;background:#65409d;border-radius:3px;min-width:2px}
.cf-ref #rfFine i {background:#116d77}
.cf-ref .rf-track:after {content:"";position:absolute;left:var(--mark);top:-3px;height:22px;border-left:2px dashed #1a2736}
.cf-ref .rf-ticks {display:flex;justify-content:space-between;color:#46596e;font-size:12px;margin:4px 0}
.cf-ref .rf-key:before {content:"";display:inline-block;vertical-align:middle;height:15px;border-left:2px dashed #1a2736;margin-right:6px}
.cf-ref .rf-key {font-size:13px;margin:8px 0}
"""

JS = """
(() => {
  const data=@@DATA@@;
  const box=document.getElementById('rfBox');
  const flow=box.querySelector('#rfFlow'), div=box.querySelector('#rfDiv');
  const position=p=>(p-60)*2.5+'%';
  function update(){
    const record=data[flow.value];
    box.style.setProperty('--mark',position(record.continuous));
    box.querySelector('#rfValue').textContent=record.continuous.toFixed(2)+'%';
    record.ranges[div.value].forEach(([lo,hi],i)=>{
      const row=box.querySelector(i?'#rfFine':'#rfPulse');
      const range=lo.toFixed(2)+'–'+hi.toFixed(2)+'%';
      row.querySelector('span').textContent=range+'  ('+box.dataset.spread.replace('{n}',(hi-lo).toFixed(2))+')';
      const bar=row.querySelector('i');
      bar.style.left=position(lo); bar.style.width=position(hi-lo+60);
    });
  }
  flow.onchange=div.onchange=update;
  update();
})();
"""

def panel(lang, scenes=None):
    records = json.loads(Path(__file__).with_name('blower_reference.json').read_text(encoding='utf-8'))
    for name, record in records.items():
        expected = record.pop('parameters')
        if scenes is not None:
            geo = json.loads(scenes[name][1])
            assert all(geo[k] == v for k, v in expected.items()) and not geo.get('inspCirc'), 'Update blower_reference.json'
    title, intro, fg, low, high, unit, pulse, fine, ref, spread, hint, note = map(escape, TEXT[lang])
    options=''.join(f'<option{" selected" if k=="256" else ""}>{k}</option>' for k in records['blower']['ranges'])
    def row(key, name):
        return f'<div id="{key}"><div class="rf-line"><b>{name}</b><span></span></div><div class="rf-track" aria-hidden="true"><i></i></div></div>'
    markup=f"""<details class="cf-ref" id="rfBox" data-spread="{spread}">
<summary>{title}</summary>
<p>{intro}</p>
<div class="rf-options"><label>{fg}<select id="rfFlow"><option value="blowerLow">{low}</option><option value="blower">{high}</option></select></label>
<label>{unit}<select id="rfDiv">{options}</select></label></div>
<div class="rf-out" aria-live="polite" aria-atomic="true">
{row("rfPulse",pulse)}{row("rfFine",fine)}
<div class="rf-ticks" aria-hidden="true"><span>60%</span><span>70%</span><span>80%</span><span>90%</span><span>100%</span></div>
<div class="rf-key">{ref} <b id="rfValue"></b></div></div>
<p>{hint}</p><p>{note}</p></details>"""
    return markup, JS.replace('@@DATA@@',json.dumps(records,separators=(',',':')))
