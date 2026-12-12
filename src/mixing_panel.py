# SPDX-License-Identifier: MIT
"""呼気由来の量の行き先。アニメーションとは独立した参照計算。"""
from html import escape
import json
from pathlib import Path

TEXT = {
    'ja': (
        'ブロワ式で、呼気はどこへ向かう？',
        '呼気側の管の容量を変えると、バッグが満杯になる前後に通るガスが入れ替わります。準備運転の後の15呼吸で、呼気由来の量を粒数に換算して比べます。',
        '新鮮ガス', '多め', '低流量', '準備呼吸数', 'バッグ内の混合', '完全混合', '部分混合', '混合なし',
        '呼気側の管容量（粒）', '吸収装置側へ', '余剰ガスとして排出', '回路・バッグ内の増減',
        '吸収装置側へ進む量と管容量', '管容量（粒）', '呼気由来の排出量（粒/秒）', '呼気開始からの秒数',
        '破線はバッグが満杯になる時刻', '3通りの混ぜ方による吸収装置側の最大差',
        '準備呼吸数を6から60に変えて、差を比べてみましょう。増減がマイナスのときは、準備運転中に残ったガスも出ていきます。',
        '部分混合では呼気の終わりに各層の組成を全体の平均に半分近づけます。混合なしでは最後に入った層から取り出します。排出時刻の図は準備6呼吸後の15呼吸目です。人工呼吸の参照計算で、実測値やCO₂濃度ではありません。アニメーションの設定は変わりません。'),
    'en': (
        'Where does exhaled gas go in the blower model?',
        'Changing the expiratory tube volume changes which gas passes before and after the bag fills. Compare exhaled gas in particle equivalents over 15 breaths after warm-up.',
        'Fresh gas', 'Higher', 'Low', 'Warm-up breaths', 'Bag mixing', 'Complete', 'Partial', 'None',
        'Expiratory tube volume (particles)', 'To absorber', 'Vented', 'Change in circuit and bag',
        'Amount to absorber vs. tube volume', 'Tube volume (particles)', 'Exhaled gas vented (particles/s)', 'Seconds since exhalation began',
        'Dashed line shows when the bag fills', 'Range across mixing modes at the absorber',
        'Switch from 6 to 60 warm-up breaths and compare the range. A negative change means some gas left over from warm-up has also left the circuit.',
        'Partial mixing moves each layer halfway to the mean composition after each exhalation. Without mixing, the last layer in comes out first. Vent timing shows breath 15 after 6 warm-up breaths. This mechanical ventilation model gives no device measurements or CO₂ concentrations. The animation stays unchanged.'),
    'zh': (
        '鼓风机式回路中的呼出气去了哪里？',
        '改变呼气管的容积，会改变储气囊充满前后通过的气体成分。比较预运行后15次呼吸中的呼出气量，以粒子数表示。',
        '新鲜气体', '较多', '低流量', '预运行呼吸次数', '囊内混合', '完全混合', '部分混合', '不混合',
        '呼气管容积（粒）', '流向吸收器', '作为多余气体排出', '回路和囊内的变化量',
        '流向吸收器的量与管容积', '管容积（粒）', '呼出气的排出速率（粒/秒）', '从呼气开始经过的秒数',
        '虚线表示储气囊充满的时刻', '三种混合方式下流向吸收器的量的最大差值',
        '把预运行呼吸次数从6改为60，观察差值。变化量为负时，预运行期间残留的部分气体也已流出。',
        '部分混合时，每次呼气结束后各层成分向平均值靠近一半。不混合时，最后进入的气体最先流出。排出时间图显示预运行6次后第15次呼吸的结果。这是机械通气的参考计算，不代表实测值或CO₂浓度。动画设置保持不变。'),
    'tw': (
        '鼓風機式迴路中的呼出氣去了哪裡？',
        '改變呼氣管的容積，會改變呼吸袋充滿前後通過的氣體成分。比較預先運轉後15次呼吸中的呼出氣量，以粒子數表示。',
        '新鮮氣體', '較多', '低流量', '預先運轉呼吸次數', '袋內混合', '完全混合', '部分混合', '不混合',
        '呼氣管容積（粒）', '流向吸收器', '作為多餘氣體排出', '迴路和袋內的變化量',
        '流向吸收器的量與管容積', '管容積（粒）', '呼出氣的排出速率（粒/秒）', '從呼氣開始經過的秒數',
        '虛線表示呼吸袋充滿的時刻', '三種混合方式下流向吸收器的量的最大差值',
        '把預先運轉呼吸次數從6改為60，觀察差值。變化量為負時，預先運轉期間殘留的部分氣體也已流出。',
        '部分混合時，每次呼氣結束後各層成分向平均值靠近一半。不混合時，最後進入的氣體最先流出。排出時間圖顯示預先運轉6次後第15次呼吸的結果。這是機械通氣的參考計算，不代表實測值或CO₂濃度。動畫設定保持不變。'),
}

CSS = """
#mixBox {font-variant-numeric:tabular-nums}
#mixBox .mx-slider {display:block;margin:14px 0}
#mxCap {display:block;width:100%;margin:0;height:32px;accent-color:#116d77}
#mixBox .mx-values,#mixBox .mx-charts {display:grid;gap:8px;margin:10px 0;font-size:13px}
#mixBox .mx-values {grid-template-columns:repeat(auto-fit,minmax(min(100%,135px),1fr))}
#mixBox .mx-values div {background:#e3eff9;border-radius:6px;padding:6px 10px}
#mixBox .mx-values b {display:block;font-size:20px;line-height:1.3}
#mixBox .mx-charts {grid-template-columns:repeat(auto-fit,minmax(min(100%,254px),1fr));text-align:center}
#mixBox .mx-charts div {background:white;border:1px solid #d2dfed;padding:6px;border-radius:6px}
#mixBox svg {display:block;width:100%;height:auto;margin:0 auto;max-width:410px;font-size:13px;fill:#40526b}
#mixBox .rf-key {text-align:right}
"""

JS = """
(() => {
  const data=@@DATA@@;
  const el=id=>document.getElementById('mx'+id);
  const svg=(id,min,max,ticks,series)=>{
    const x=i=>32+272*i, y=v=>109-95*(v-min)/(max-min);
    const grid=[min,(min+max)/2,max].map(v=>
      `<path d="M32 ${y(v)}h272" stroke="#cedae6"/><text x="26" y="${y(v)+4}" text-anchor="end">${v}</text>`).join('');
    const axis=ticks.map((v,i)=>`<text x="${x(i/(ticks.length-1))}" y="128" text-anchor="middle">${v}</text>`).join('');
    el(id).innerHTML=grid+axis+series(x,y);
  };
  function update(){
    const r=data[el('Flow').value], i=(Number(el('Cap').value)-8)*8;
    const key=el('Warm').value+'/';
    const loads=r.load[key+el('Mode').value];
    const values=['1','0.5','0'].map(m=>r.load[key+m][i]);
    const net=135-loads[i]-r.vent[i];
    el('Volume').textContent=8+i/8;
    el('Load').textContent=loads[i].toFixed(3);
    el('Vent').textContent=r.vent[i].toFixed(3);
    el('Stock').textContent=(Math.abs(net)<0.0005?0:net).toFixed(3);
    el('Range').textContent=(Math.max(...values)-Math.min(...values)).toFixed(3);
    el('Time').textContent=r.full.toFixed(2)+' s';
    svg('Curve',50,140,[8,10,12,14,16],(x,y)=>
      `<polyline fill="none" stroke="#116d77" stroke-width="2.8" points="${loads.map((v,j)=>x(j/64)+','+y(v)).join(' ')}"/>
       <circle cx="${x(i/64)}" cy="${y(loads[i])}" r="5" stroke="white" stroke-width="1.5" fill="#184f95"/>`);
    svg('Rate',0,5,[0,1,2,3,4],(x,y)=>
      r.profile[i].map((v,j)=>`<rect x="${x(j/80)}" y="${y(v)}" width="3.4" height="${y(0)-y(v)}" fill="#69499a"/>`).join('')+
      `<path d="M${x(r.full/4)} 9v100" stroke="#1a2736" stroke-width="2" stroke-dasharray="5 3"/>`);
  }
  for(const id of ['Flow','Mode','Warm']) el(id).onchange=update;
  el('Cap').oninput=update;
  update();
})();
"""

def panel(lang, scenes=None):
    records = json.loads(Path(__file__).with_name('blower_mixing.json').read_text(encoding='utf-8'))
    for name, record in records.items():
        expected = record.pop('parameters')
        if scenes is not None:
            geo = json.loads(scenes[name][1])
            assert all(geo[k] == v for k, v in expected.items()) and not geo.get('inspCirc'), 'Update blower_mixing.json'
    (title, intro, flow, high, low, warm, mode, full, partial, none, volume, load, vent, stock,
     curve, cap, rate, sec, line, spread, tip, note) = map(escape, TEXT[lang])
    markup = f"""<details class="cf-ref" id="mixBox">
<summary>{title}</summary><p>{intro}</p>
<div class="rf-options">
<label>{flow}<select id="mxFlow"><option value="blower">{high}</option><option value="blowerLow">{low}</option></select></label>
<label>{warm}<select id="mxWarm"><option>6</option><option>60</option></select></label>
<label>{mode}<select id="mxMode"><option value="1">{full}</option><option value="0.5">{partial}</option><option value="0">{none}</option></select></label>
</div>
<label class="mx-slider">{volume} <b id="mxVolume"></b><input id="mxCap" type="range" min="8" max="16" step="0.125" value="12"></label>
<div aria-live="polite" aria-atomic="true">
<div class="mx-values"><div>{load}<b id="mxLoad"></b></div><div>{vent}<b id="mxVent"></b></div><div>{stock}<b id="mxStock"></b></div></div>
{spread} <b id="mxRange"></b></div>
<div class="mx-charts"><div><b>{curve}</b><svg id="mxCurve" viewBox="0 0 320 135" aria-hidden="true"></svg>{cap}</div>
<div><b>{rate}</b><svg id="mxRate" viewBox="0 0 320 135" aria-hidden="true"></svg>{sec}</div></div>
<div class="rf-key">{line} <b id="mxTime"></b></div>
<p>{tip}</p><p>{note}</p></details>"""
    return markup, JS.replace('@@DATA@@',json.dumps(records,separators=(',',':')))
