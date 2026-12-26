# SPDX-License-Identifier: MIT
"""排出分岐までの容積を変えた場合の感度分析。"""
import csv
import json
from pathlib import Path
from html import escape

TEXT = {
 'ja': (
    '余剰ガスはどこで分かれる？',
    'Perseus A500 の教材では、人工呼吸中は APL バイパス弁、用手換気中は APL 弁を経て、余剰ガスが排気逆止弁に向かいます。',
    '人工呼吸の計算で、吸収装置側の分岐からバッグまでを合計5粒相当に保ち、途中の排出分岐を動かしてみましょう。',
    '吸収装置側の分岐','バッグ','排出','排出分岐までの容量（粒）','新鮮ガス','吸収装置側','排出','回路内の増減','多め','低流量',
    '0 は吸収装置側の分岐と同じ位置、5 はバッグの入口です。アニメーションは5の仮定で動きます。実機での分岐までの容積は未確認です。',
    '準備6呼吸後の15呼吸に追跡した呼気由来の量（粒相当）。排出が0でも新鮮ガスは排出されます。管容量12、バッグは完全混合。圧による弁の制御は計算せず、満杯後の流入分を排出します。',
    'Dräger 製品教材で流路を見る'),
 'en': (
    'Where does excess gas branch off?',
    'In the Perseus A500 trainer, excess gas reaches the outlet check valve via the APL bypass during controlled ventilation and via the APL valve during manual ventilation.',
    'In this controlled ventilation model, move the outlet while keeping the total volume between the absorber junction and the bag at 5 particle equivalents.',
    'Absorber junction','Bag','Outlet','Volume to outlet (particles)','Fresh gas','To absorber','Vented','Net change in circuit','Higher','Low',
    'At 0 the outlet is at the junction. At 5 it is at the bag inlet, as assumed in the animation. The actual volume to the outlet is unknown.',
    'Exhaled gas in particle equivalents over 15 breaths after 6 warm-up breaths. Zero vented exhaled gas still allows fresh gas to escape. Expiratory tube volume 12, fully mixed bag. Incoming gas spills when the bag fills. Valve pressure control is omitted.',
    'View gas paths in the Dräger trainer'),
 'zh': (
    '多余气体在哪里分流？',
    '在 Perseus A500 教学演示中，多余气体在机械通气时经 APL 旁通阀，在手动通气时经 APL 阀，流向排气单向阀。',
    '在机械通气模型中，将吸收罐分支点到储气囊的总容积固定为5粒，移动排气分支点。',
    '吸收罐分支点','储气囊','排气','到排气分支点的容积（粒）','新鲜气体','流向吸收罐','排出','回路内的变化量','较多','低流量',
    '0 表示两个分支点重合，5 表示排气分支点位于储气囊入口。动画采用5，实际容积尚未确认。',
    '预运行6次后15次呼吸的呼出气量（粒）。呼出气排出量为0时仍有新鲜气体排出。呼气管容积12粒，囊内完全混合。囊满后排出流入的气体，未模拟阀门的压力控制。',
    '查看 Dräger 教学演示中的气路'),
 'tw': (
    '多餘氣體在哪裡分流？',
    '在 Perseus A500 教學示範中，多餘氣體在機械通氣時經 APL 旁通閥，在手動通氣時經 APL 閥，流向排氣單向閥。',
    '在機械通氣模型中，將吸收罐分支點到呼吸袋的總容積固定為5粒，移動排氣分支點。',
    '吸收罐分支點','呼吸袋','排氣','到排氣分支點的容積（粒）','新鮮氣體','流向吸收罐','排出','迴路內的變化量','較多','低流量',
    '0 表示兩個分支點重合，5 表示排氣分支點位於呼吸袋入口。動畫採用5，實際容積尚未確認。',
    '預先運轉6次後15次呼吸的呼出氣量（粒）。呼出氣排出量為0時仍有新鮮氣體排出。吐氣管容積12粒，袋內完全混合。袋滿後排出流入的氣體，未模擬閥門的壓力控制。',
    '查看 Dräger 教學示範中的氣路')
}

INSPIRATION = {
    'ja': ('呼気中だけ循環（標準）','吸気中も循環（比較）',
           '吸気中は約1.2 L/分がYピースから呼気側へ戻ると仮定します。どちらも呼気中は約0.6 L/分です。管容量・混合方法と粒の細分化の比較には標準設定を使っています。'),
    'en': ('Circulation on expiration only (default)','Circulation on both phases',
           'For comparison, about 1.2 L/min is assumed to return via the Y-piece during inspiration. Both cases use about 0.6 L/min during expiration. The separate mixing and resolution comparisons use the default setting.'),
    'zh': ('仅呼气时循环（默认）','吸气时也循环（对比）',
           '假设吸气时约 1.2 L/min 经 Y 形接头返回呼气支。两种设置下呼气时均约为 0.6 L/min。混合和粒子细分对比采用默认设置。'),
    'tw': ('僅吐氣時循環（預設）','吸氣時也循環（比較）',
           '假設吸氣時約 1.2 L/min 經 Y 形接頭返回吐氣支。兩種設定下吐氣時均約為 0.6 L/min。混合和粒子細分比較採用預設設定。')
}

CSS = """
#outBox {font-variant-numeric:tabular-nums}
#outBox .out-pipe {margin:10px 12px 4px;position:relative;height:44px;
  background:linear-gradient(to right,#116d77 var(--out),#96aabe var(--out)) left bottom/100% 7px no-repeat}
#outBox .out-pipe span {position:absolute;bottom:25px;white-space:nowrap;left:clamp(28px,var(--out),100% - 28px);transform:translateX(-50%);color:#603991;font-weight:700}
#outBox .out-pipe i {position:absolute;left:var(--out);transform:translateX(-50%);bottom:0;width:14px;height:14px;border-radius:50%;background:#603991}
#outBox .out-pipe i:after {content:'↑';position:absolute;left:50%;transform:translateX(-50%);bottom:12px;line-height:14px;color:#603991;font-style:normal}
#outBox #outAt {display:block;width:100%;height:34px;margin:0;accent-color:#603991}
#outBox .out-row {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));align-items:center;font-size:13px;text-align:right;border-bottom:1px solid #b7cee7;padding:6px 0;gap:4px}
#outBox .out-mode {display:block;margin-top:12px;background:#e3eff9;color:#184f95;padding:4px 8px;border-radius:4px}
#outBox .out-row span:first-child {text-align:left}
#outBox .out-row b {font-size:14px;color:#11616b}
#outBox a {color:#184f95}
"""

JS = """
(() => {
  const rows=@@DATA@@;
  const box=document.getElementById('outBox'), slider=document.getElementById('outAt');
  function update(){
    const v=Number(slider.value);
    box.style.setProperty('--out',v*20+'%');
    document.getElementById('outVol').textContent=v;
    box.querySelectorAll('.out-row b').forEach((b,i)=>b.textContent=rows[2*v][i].toFixed(2));
  }
  slider.oninput=update;
  update();
})();
"""

def read_rows(filename):
    with (Path(__file__).resolve().parents[1]/'docs'/filename).open(encoding='utf8') as f:
        data = {(r['scene'],float(r['spillAt'])): r for r in csv.DictReader(f)
                if r['hz']=='1920' and r['warm']=='6'}
    return [[float(data[scene,i/2][k]) for scene in ('blower','blowerLow')
             for k in ('load','ventLoad','stockDelta')] for i in range(11)]
def panel(lang, geos):
    rows = [a+b for a,b in zip(read_rows('outlet.csv'),read_rows('inspiration.csv'))]
    base, both, expl = map(escape, INSPIRATION[lang])
    (title,intro,tip,left,right,branch,volume,flow,load,vent,net,high,low,hint,note,link) = map(escape,TEXT[lang])
    html=f"""<details class="cf-ref" id="outBox"><summary>{title}</summary>
<p>{intro} <a href="https://draeger.fancyrabbit.co/perseus/E1100/" target="_blank" rel="noopener noreferrer">{link} ↗</a></p>
<p>{tip}</p>
<div class="rf-ticks"><span>{left}</span><span>{right}</span></div>
<div class="out-pipe" aria-hidden="true"><span>{branch}</span><i></i></div>
<input id="outAt" type="range" min="0" max="5" step="0.5" value="5">
<label for="outAt">{volume} <b id="outVol"></b></label>
<div aria-live="polite" aria-atomic="true">
<strong class="out-mode">{base}</strong>
<div class="out-row"><span>{flow}</span><span>{load}</span><span>{vent}</span><span>{net}</span></div>
<div class="out-row"><span>{high}</span><b></b><b></b><b></b></div>
<div class="out-row"><span>{low}</span><b></b><b></b><b></b></div>
<strong class="out-mode">{both}</strong>
<div class="out-row"><span>{flow}</span><span>{load}</span><span>{vent}</span><span>{net}</span></div>
<div class="out-row"><span>{high}</span><b></b><b></b><b></b></div>
<div class="out-row"><span>{low}</span><b></b><b></b><b></b></div></div>
<p>{hint}</p><p>{expl}</p><p>{note}</p></details>"""
    return html,JS.replace('@@DATA@@',json.dumps(rows,separators=(',',':')))
