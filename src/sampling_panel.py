# SPDX-License-Identifier: MIT
"""ブロワ式の固定した観察期間を粒と連続流近似で比較する。"""
from pathlib import Path
import csv
from html import escape

TEXT = {
    'ja': ('256分割', '数値を比べるときは「256分割」と「連続流近似」を見比べてください。どちらもバッグ内は均一に混ざると仮定し、前者は1粒を256等分して計算します。画面ではバッグの口に近い粒が出やすく、粒の並びでも差が変わります。',
           '観察課題\u3000吸収剤メーターで経路別の累計を確認し、一時停止して吸収剤を交換します。使用率と累計のどちらがゼロに戻りますか？',
           '最初の15呼吸で比べる', '多め', '低流量', '吸気中の循環', 'なし', 'あり', '差',
           '画面の粒数', '連続流近似',
           '吸収装置側の入口を通った呼気由来の量です。画面の粒は整数、連続流近似は流量を細かく積算した粒相当の量です。',
           'バッグ内の粒の選び方を12通りに変えたときの差',
           '表は再生時刻によらず、標準の管容量での15呼吸分を示します。差は「あり」から「なし」を引いた値です。吸収剤の寿命や実機での測定値を表すものではありません。'),
    'en': ('256 parts', 'For a numerical comparison, use the 256-part and continuous estimates. Both assume a well-mixed bag. The first divides each particle into 256 parts. In the animation, particles near the bag opening exit more often and the result depends on their order.',
           'Exercise — Check the route totals on the absorbent meter, pause and replace the absorbent. Which resets to zero, the percentage used or the route totals?',
           'Compare the first 15 breaths', 'High flow', 'Low flow', 'Circulation on inspiration', 'Off', 'On', 'Change',
           'Particle count', 'Continuous flow',
           'Exhaled gas entering the path to the absorber. The animation counts whole particles. The continuous model integrates flow in particle equivalents.',
           'Range of changes across 12 variations of bag particle selection',
           'The table always covers the first 15 breaths at default tube volumes. Change is on minus off. These values do not measure device performance or absorbent life.'),
    'zh': ('256等分', '请对比256等分和连续流近似的数值。两者都假设储气囊内均匀混合，前者把每个粒子分为256等份。动画中靠近囊口的粒子更容易流出，粒子排列也会影响差值。',
           '观察练习\u3000查看吸收剂用量表中的各路径累计数，暂停并更换吸收剂。用量百分比和累计数中，哪一项会归零？',
           '比较前15次呼吸', '高流量', '低流量', '吸气循环', '关', '开', '差值', '画面粒子数', '连续流近似',
           '比较进入吸收罐通路的呼出气量。动画按完整粒子计数，连续流模型对流量积分并换算为粒子数。',
           '采用12种囊内粒子抽取顺序时的差值范围',
           '表中数值固定为默认管容积下前15次呼吸的结果。差值为开启时减去关闭时的值。这些数值不代表吸收剂寿命或实测值。'),
    'tw': ('256等分', '請比較256等分與連續流近似的數值。兩者都假設呼吸袋內均勻混合，前者把每個粒子分為256等份。動畫中靠近袋口的粒子較容易流出，粒子排列也會影響差值。',
           '觀察練習\u3000查看吸收劑用量表中的各路徑累計數，暫停並更換吸收劑。用量百分比與累計數中，哪一項會歸零？',
           '比較前15次呼吸', '高流量', '低流量', '吸氣循環', '關', '開', '差值', '畫面粒子數', '連續流近似',
           '比較進入吸收罐通路的呼出氣量。動畫按完整粒子計數，連續流模型對流量積分並換算為粒子數。',
           '採用12種袋內粒子抽取順序時的差值範圍',
           '表中數值固定為預設管容積下前15次呼吸的結果。差值為開啟時減去關閉時的值。這些數值不代表吸收劑壽命或實測值。')
}

CSS = """
#sampleBox {font-variant-numeric:tabular-nums}
#sampleBox table {width:100%;table-layout:fixed;border-collapse:collapse;margin:8px 0;font-size:14px}
#sampleBox caption {text-align:left;font-weight:bold;color:#184f95;margin-top:6px}
#sampleBox th,#sampleBox td {padding:5px 3px;text-align:right;border-bottom:1px solid #bfd4e6}
#sampleBox th:first-child {width:40%;text-align:left}
#sampleBox thead {background:#e3eff9}
#sampleBox td:last-child {color:#11616b;font-weight:bold}
#sampleBox .sampleSpan {font-size:13px}
#sampleBox .sampleTask {background:#fff;border-left:3px solid #17675e;padding:8px 12px}
#sampleBox th,#sampleBox td {min-width:0;overflow-wrap:normal}
@media(max-width:440px) {
  #sampleBox {padding:9px}
  #sampleBox table {font-size:12px}
  #sampleBox th:first-child {width:34%;overflow-wrap:anywhere}
  #sampleBox th,#sampleBox td {padding:5px 1px}
}
"""

def panel(lang, geos):
    refined, explanation, exercise, title, high, low, mode, off, on, delta, trace, fluid, caption, spread, note = map(escape,TEXT[lang])
    with (Path(__file__).resolve().parents[1]/'docs/sampling.csv').open(encoding='utf8') as f:
        data={(r['scene'],int(r['insp']),int(r['seed'])):r for r in csv.DictReader(f)
              if r['C']=='12' and r['H']=='5'}
    with (Path(__file__).resolve().parents[1]/'docs/precision.csv').open(encoding='utf8') as f:
        pairs={(r['scene'],int(r['div'])):r for r in csv.DictReader(f)
               if r['C']=='12' and r['H']=='5'}
    def table(key,label):
        def change(seed):
            return int(data[key,1,seed]['load'])-int(data[key,0,seed]['load'])
        values=[change(k) for k in range(1,13)]
        def row(name,div):
            if div is None:
                a,b=[int(data[key,i,7]['load']) for i in (0,1)]
                digits=0
            else:
                a,b=[float(pairs[key,div][k]) for k in ('off','on')]
                digits=2
            return f'<tr><th scope="row">{name}</th><td>{a:.{digits}f}</td><td>{b:.{digits}f}</td><td>{b-a:+.{digits}f}</td></tr>'
        return f"""<table><caption>{label}</caption>
<thead><tr><th scope="col">{mode}</th><th scope="col">{off}</th><th scope="col">{on}</th><th scope="col">{delta}</th></tr></thead>
<tbody>{row(refined,256)}{row(fluid,0)}{row(trace,None)}</tbody></table>
<div class="sampleSpan">{spread} <b>{min(values):+d} – {max(values):+d}</b></div>"""
    return f"""<details class="cf-ref" id="sampleBox"><summary>{title}</summary>
<p>{caption}</p><p>{explanation}</p>{table('blower',high)}{table('blowerLow',low)}<p class="sampleTask">{exercise}</p><p>{note}</p></details>""", ""
