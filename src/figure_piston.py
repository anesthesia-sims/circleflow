# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
"""麻酔器・呼吸回路の模式図（ピストン式）実行時シミュレーション用の土台 SVG。
弁・ピストン・呼吸バッグ・肺の動きは SMIL、ガスの粒はブラウザ側の JS（sim_piston.js）が描く。
管の経路や部屋の位置は JSON（argv[3]）に書き出す。make_anim_piston.py（SMIL で粒を流す旧版）から作った。

使い方: python3 figure_piston.py out.svg color out_geo.json [low] [manual] [en]
  low を付けると低流量の場面（新鮮ガスを 1/4 に減らす。ピストンの 1 回換気量は変わらない）
"""
import json
import sys

import gas_supply
import palette
import svg
from breath import LUNG_MIN, LUNG_S0, LUNG_S1, TAU, T_EXH, bag_keys, ex_rate
from gas_supply import CGO_X, CHK_Y, CUT_Y, FLUSH_Y, FM_B, GASES, MAN_Y, OUT_Y, REG_Y, VB
from geometry import cum, plen, qpts, unit
from palette import *   # noqa: F401,F403  色と字体（K・B・METAL・GLASS など）
from parts import apl_plate, breathing_bag, check_valve, hose, one_way_valve, port, squeeze_mark, valve_detour
from patient import absorber, absorber_rows, airway, lung_slots, pressure_gauge, y_piece
from svg import CYC, GAS_W, TI, add, anim, arrow, dashed, flush_pipes, gate_win, label, leader, out, pipe, rect, text


MODE = sys.argv[2] if len(sys.argv) > 2 else "2c"
EXP_C, EXP_ARROW = (palette.by_mode(MODE)[k] for k in ("EXP_C", "EXP_ARROW"))
W, H = 1340, 860           # 患者（気管・肺胞）を描くため旧版より 40 px 広い
T2 = 3.6                   # 呼気①（2〜3.6 秒：呼気がバッグへ）と呼気②（3.6〜6 秒：ピストンが吸い込む）
T3 = CYC - 0.3             # ピストンが下がりきる時刻（5.7〜6 秒は止まっている）
_FLAGS = set(sys.argv[4:])
LOW_FLOW = "low" in _FLAGS
MANUAL = "manual" in _FLAGS               # 用手換気の場面（ピストンは止まり、呼吸バッグを手で押して換気する。2026-11-02）
LANG = "en" if "en" in _FLAGS else "zh" if "zh" in _FLAGS else "tw" if "tw" in _FLAGS else "ja"       # en：図の中の文字を英語にする（labels_en.py。2026-11-02）
svg.configure(LANG, "p")
FG_RATE = 0.5 if LOW_FLOW else 2.0     # 新鮮ガス（粒/秒）。上昇式ベローズの図と同じ値
VT_P = 13                  # ピストンが送る量＝患者に入る量（粒）。デカップリング弁があるので新鮮ガスの量によらない
NC_FULL, NC_MIN = 15, 2    # シリンダーの中の粒（ピストンが下・上）
NG_FULL = 18               # 呼吸バッグが満杯の粒。これを超える分は余剰ガス排出装置へ
VP_IN = VT_P / TI          # 吸気のピストンの送り出し（粒/秒）
V_DRAW = VT_P / (T3 - T2)  # 呼気②のピストンの吸い込み（粒/秒）


VB_MAN = (VT_P - FG_RATE * TI) / TI    # 用手換気の吸気でバッグから押し出す量（粒/秒）。吸気中の新鮮ガスと合わせて VT_P


def bag_inflow(t):
    """呼吸バッグへ入る量（粒/秒、満杯で逃がす前）。吸気と 5.7 秒以降は新鮮ガスが吸収装置を逆に通って入り、
    呼気では呼気も入る。呼気②はピストンが吸い込む分（新鮮ガスで足りない分）が出ていく。
    用手換気では、吸気で手で押した分が出ていき、呼気で呼気と新鮮ガスが入る"""
    ex = ex_rate(t - TI, VT_P) if t >= TI else 0.0
    if MANUAL:
        return -VB_MAN if t < TI else ex + FG_RATE
    if t < TI:
        return FG_RATE
    if t < T2:
        return ex + FG_RATE
    if t < T3:
        return ex - (V_DRAW - FG_RATE)
    return ex + FG_RATE


BAG_KT, BAG_N, BAG_FULL_AT = bag_keys(bag_inflow, NG_FULL)
BAG_S = [0.75 + 0.42 * n / NG_FULL for n in BAG_N]        # 呼吸バッグの大きさ（満杯で 1.17 倍）
PH_LO, PH_HI = 226, 162                                   # ピストンの頭（下・上）
HEAD_KT = [0.0, TI, T2, T3, CYC]
HEAD_Y = [PH_HI] * 5 if MANUAL else [PH_LO, PH_HI, PH_HI, PH_LO, PH_LO]   # 用手換気ではピストンは上で止まっている
ABS_CAP = 15.0             # 吸収剤 1 層の容量（上昇式ベローズの図と同じ）


# ================= 配置の基準 =================
# 左：ガス供給機構・気化器（x 12〜680）、右：呼吸回路（x 692〜1188）

AX = 790                          # 二酸化炭素吸収装置
CT, CB = 300, 440
EXP_Y = 480                       # 呼気側の横の管
SX, SY = 900, 580                 # 切替弁
IV_X = 1058                       # 吸気弁（2026-11-02：回路内圧計に近すぎたので 28 px 右へ）
EV_X = 1110                       # 呼気弁
YX, YY = 1190, 290                # Y ピース

# ================= 土台 =================
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')
add('<defs><pattern id="gasdots" width="11" height="11" patternUnits="userSpaceOnUse">'
    '<circle cx="3" cy="3" r="1.6" fill="#a8a8a8"/><circle cx="8.5" cy="8.5" r="1.6" fill="#a8a8a8"/></pattern></defs>')
gas_supply.frame()
PIPE_MARK = len(out)

# ================= ガス供給（下 → 上） =================
for name, x in GASES:
    gas_supply.wall_and_cylinder(name, x, MODE, FM_B + 20)
    gas_supply.flowmeter(name, x, LOW_FLOW)


# 2026-11-02：ガスの流れの向きを示す三角形の矢印はやめた（粒の動きで分かるため。著者の指摘）。弁の開閉は弁板の動きで示す
gas_supply.n2o_cutoff()
gas_supply.o2_flush(MODE)

gas_supply.vaporizers(MODE)
gas_supply.common_gas_outlet()

# ================= 呼吸回路（ピストン式） =================
# Dräger Fabius 型の構成（Miller's Anesthesia 10th ed., Ch.20 の記述に基づく）。
# 吸収装置 → [新鮮ガスの入口] → 新鮮ガス・デカップリング弁 → ピストン → 吸気弁 → 患者
# → 呼気弁 → PEEP/Pmax 弁 → 呼吸バッグ（換気中もリザーバー）・APL 弁 → 吸収装置
INSP, EXP = INSP_C, EXP_C
FG_Y = 282                                  # 新鮮ガスが回路に入る高さ（吸収装置の出口のすぐ上）
DV_X = 850                                  # 新鮮ガス・デカップリング弁
PS_X = 940                                  # ピストンの取り付け位置
pipe([(CGO_X + 20, MAN_Y), (720, MAN_Y), (720, FG_Y), (AX - 6, FG_Y)], inner=INSP)
pipe([(AX, CT), (AX, MAN_Y), (IV_X - 32, MAN_Y)], inner=INSP)
# 回路内圧計：ピストンと吸気弁のあいだの管から立ち上げる。針は回路内圧（cmH2O）に合わせて回る。
# 目盛は 0〜30 cmH2O を 240°（150°→390°）に割り当てる。
# 波形（従量式・定常流の模式）：吸気の始めに抵抗分だけ跳ね上がり、吸気中は直線的に上がって吸気終末で最高。
# 呼気に入ると急に下がり、呼気終末は PEEP/Pmax 弁の設定値（ここでは 0 相当）まで下がる
# （上昇式ベローズでは余剰ガス弁の開放圧 2〜3 cmH2O が残るのと対照的）
GX, GY = 988, 78
pipe([(GX, MAN_Y), (GX, GY + 18)], inner=INSP, w=9)
P_KEYS = [(0.0, 0.5), (0.12, 6.0), (TI, 16.0), (TI + 0.12, 3.0), (3.0, 1.0), (T2, 0.5), (CYC, 0.5)]
pressure_gauge(GX, GY, P_KEYS)
text("回路内圧計", GX, GY - 28, 13, "middle", color="#333")
text("cmH₂O", GX, GY - 42, 10, "middle", color="#555")


IP = (IV_X + 32 + 16, MAN_Y)
EP = (EV_X + 32 + 16, EXP_Y)
C_I = (1140, MAN_Y)
C_E = (1232, EXP_Y)
YL = 36
_ui = unit(C_I[0], C_I[1], YX, YY)
_ue = unit(C_E[0], C_E[1], YX, YY)
YI = (YX - YL * _ui[0], YY - YL * _ui[1])
YE = (YX - YL * _ue[0], YY - YL * _ue[1])
YP = (1218, YY)
# 呼気側：呼気弁 → PEEP/Pmax 弁 → 吸収装置
PV_X = 1010
pipe([(EV_X + 32, EXP_Y), (AX, EXP_Y), (AX, CB)], inner=EXP)
port(IV_X + 32, MAN_Y, IP[0], IP[1])
port(EV_X + 32, EXP_Y, EP[0], EP[1])
hose((IP[0] + 3, IP[1]), C_I, YI, INSP)
hose((EP[0] + 3, EP[1]), C_E, YE, EXP)
# 患者：Y ピースの口から気管（死腔）が右へ、そして下へ降り、気管分岐部で 2 葉の肺胞につながる
TR_X = 1272
HIL = (TR_X, YY + 92)
LOBES = (TR_X - 19, TR_X + 19)
LOBE_W, LOBE_T, LOBE_B = 30, HIL[1] + 24, HIL[1] + 130
LOBE = (LOBE_W, LOBE_T, LOBE_B)
airway(YP, TR_X, HIL, LOBES, LOBE, VT_P, MODE)
text("患者", TR_X, YY - 20, 15, "middle", 700)
text("気管", TR_X + 10, YY + 52, 12, color="#333")
text("（死腔）", TR_X + 4, YY + 68, 11, color="#333")
if LANG == "en":                                  # 英語は 1 行では図の枠の点線にかかるので、(dead と space) の 2 行に分ける
    text("space)", TR_X + 10, YY + 75, 9, color="#333")
text("肺胞", TR_X, LOBE_B + 22, 13, "middle", color="#333")   # 2026-11-02：輪郭の袋のふくらみの分 4 px 下げた
y_piece((YX, YY), YI, YE, YP, _ui, _ue)
one_way_valve(IV_X, MAN_Y, 1, INSP_FILL, open_win=(0, TI))
one_way_valve(EV_X, EXP_Y, -1, EXP, open_win=(TI, CYC))
# 新鮮ガス・デカップリング弁：吸気中はピストンの圧で閉じ、新鮮ガスをバッグ側へ逃がす
one_way_valve(DV_X, MAN_Y, 1, B_TINT2, open_win=(0, TI) if MANUAL else (T2, T3))   # 用手換気では吸気でバッグのガスが通る
# PEEP/Pmax 弁：呼気終末の圧を保ち、ピストンが肺からガスを引き込まないようにする
# 2026-11-02：ばねで弁板を押さえた一方向弁（ドーム弁）の断面に。呼気の圧がばねの力（設定値）を超えたときだけ開く
one_way_valve(PV_X, EXP_Y, -1, EXP, open_win=(TI, CYC), spring=True)
text("PEEP/Pmax弁", PV_X, EXP_Y + 44, 15, "middle", 700, color="#333")
# ピストン：モーターで動くシリンダー。下がるとき（呼気）にバッグと新鮮ガスを吸い込み、
# 上がるとき（吸気）に患者へ送る
CY0, CY1 = 150, 250
pipe([(PS_X, MAN_Y), (PS_X, CY0 + 2)], inner=INSP)
# シリンダー（2026-11-02）：金属の筒の断面（灰の壁）。上の口から回路のガスが出入りする
rect(PS_X - 26, CY0, 52, CY1 - CY0, fill=METAL, rx=6)
add(f'<rect x="{PS_X-22}" y="{CY0+4}" width="44" height="{CY1-CY0-8}" fill="#fff"/>')
add(f'<rect x="{PS_X-3.5}" y="{CY0-1.2}" width="7" height="6" fill="#fff"/>')
PH = 200                                    # ピストンの頭の位置
_pk = ";".join(f"{k/CYC:.4f}" for k in HEAD_KT)
_ph = ";".join(str(v) for v in HEAD_Y)
_gh = ";".join(str(int(v) - (CY0 + 4)) for v in _ph.split(";"))
add(f'<rect x="{PS_X-22}" y="{CY0+4}" width="44" height="{PH_LO-CY0-4}" fill="#fff">' + anim("height", _gh, _pk) + '</rect>')
add(f'<defs><clipPath id="pgas"><rect x="{PS_X-22}" y="{CY0+2}" width="44" height="{PH_LO-CY0-2}">'
    + anim("height", ";".join(str(int(v) + 2) for v in _gh.split(";")), _pk) + '</rect></clipPath></defs>')
# ピストンの頭（青＝動く部品）と、壁との間をふさぐシール（黒い帯）。ロッドは金属
_pr = ";".join(str(int(v) + 8) for v in _ph.split(";"))
add(f'<line x1="{PS_X}" y1="{PH_LO+8}" x2="{PS_X}" y2="{CY1+16}" stroke="{K}" stroke-width="7">' + anim("y1", _pr, _pk) + '</line>')
add(f'<line x1="{PS_X}" y1="{PH_LO+8}" x2="{PS_X}" y2="{CY1+16}" stroke="{METAL}" stroke-width="3.4">' + anim("y1", _pr, _pk) + '</line>')
add(f'<rect x="{PS_X-22}" y="{PH_LO}" width="44" height="9" rx="1.5" fill="{B}" stroke="{K}" stroke-width="1.5">' + anim("y", _ph, _pk) + '</rect>')
_ps = ";".join(str(int(v) + 3.5) for v in _ph.split(";"))
add(f'<rect x="{PS_X-22}" y="{PH_LO+3.5}" width="44" height="2" fill="{K}">' + anim("y", _ps, _pk) + '</rect>')
# モーター：金属の箱（両端は濃い灰のふた、上に軸受け）。ロッドを上下に動かす
rect(PS_X - 36, CY1 + 16, 72, 26, fill=METAL, rx=4)
for _ex in (PS_X - 36, PS_X + 31):
    add(f'<rect x="{_ex}" y="{CY1+16}" width="5" height="26" rx="1.5" fill="#9a9a9a" stroke="{K}" stroke-width="1.4"/>')
add(f'<rect x="{PS_X-7}" y="{CY1+11}" width="14" height="6" rx="1" fill="{METAL}" stroke="{K}" stroke-width="1.4"/>')
text("モーター", PS_X, CY1 + 34, 14, "middle", 700, halo=False)
if not MANUAL:
    arrow(PS_X + 36, PH - 12, -90, K, 10)
    arrow(PS_X + 36, PH + 18, 90, K, 10)
    add(f'<line x1="{PS_X+36}" y1="{PH-8}" x2="{PS_X+36}" y2="{PH+14}" stroke="{K}" stroke-width="2"/>')
text("ピストン", PS_X, CY1 + 66, 16, "middle", 700)
if MANUAL:   # 用手換気で止まっていることの注記。操作ページでは隠して解説に回す（class="svgnote"。コマ撮りでは出す。2026-11-02）
    add('<g class="svgnote">')
    text("（止まっている）", PS_X + 36, CY1 + 66, 13, color="#666")
    add('</g>')
# 外気取り込み弁（陰圧防止）：新鮮ガスが足りないとき外気を入れ、回路の陰圧を防ぐ
AV_Y = 172
add(f'<line x1="{PS_X+26}" y1="{AV_Y}" x2="{PS_X+46}" y2="{AV_Y}" stroke="{K}" stroke-width="7"/>')
add(f'<line x1="{PS_X+26}" y1="{AV_Y}" x2="{PS_X+46}" y2="{AV_Y}" stroke="#fff" stroke-width="3"/>')
check_valve(PS_X + 58, AV_Y, rot=-90)       # 2026-11-02：逆止弁の断面（右の外気側から左のシリンダーへだけ通す。閉じた姿）
arrow(PS_X + 82, AV_Y, 180, K, 10)
text("外気取り込み弁", PS_X + 88, AV_Y - 2, 14, color="#333")
text("（陰圧防止）", PS_X + 88, AV_Y + 16, 13, color="#333")
absorber(AX, CT, CB)
# 呼吸バッグ（人工呼吸中もリザーバーとして回路に残る）と APL 弁
pipe([(SX, EXP_Y), (SX, SY), (782, SY)], inner=EXP)
APX = 812
BYP_X = 878                                  # APL バイパス弁（2026-11-02）
pipe([(SX - 36, SY), (782, SY)], inner=EXP)
pipe([(APX, SY), (APX, SY + 10)], inner=EXP, w=10)
# APL 弁の断面（2026-11-02）：上の口から入ったガスの圧が、ばねで弁座に押しつけられた弁板（青）を押し下げると開き、
# 横の出口から余剰ガス排出装置へ出る。下のつまみを回すと、ねじでばねの受けが上下し、開く圧（設定圧）が変わる。
# 用手換気では、バッグが満杯になると APL 弁から余るガスを逃がすので、開いた姿（弁板を下げた姿）で描き、
# 粒は弁座と弁板のすき間から弁板のふちを回って出口へ出る（GEO の管 S）。
# 人工呼吸中は APL バイパス弁（下）が開いていて、余るガスはそちらから出るので、APL 弁は閉じた姿（2026-11-02。
# Miller 10e 図 20.44：Fabius では人工呼吸中は APL バイパス弁が開き、余ったガスは排気の逆止弁を通って
# 余剰ガス排出装置へ出る。用手・自発呼吸ではバイパス弁が閉じ、APL 弁が働く。旧版は人工呼吸中も APL 弁が開く形だった）
rect(APX - 20, SY + 8, 40, 48, fill=METAL, rx=5)
add(f'<rect x="{APX-3.5}" y="{SY+6.8}" width="7" height="{7.8}" fill="{EXP}"/>')            # 入口
add(f'<rect x="{APX-16}" y="{SY+14}" width="32" height="32" fill="{EXP}"/>')               # 弁の部屋
add(f'<rect x="{APX+15}" y="{SY+26.5}" width="6.2" height="7" fill="{EXP}"/>')            # 出口（右へ）
for _sx in (APX - 9, APX + 3.5):
    add(f'<rect x="{_sx}" y="{SY+14}" width="5.5" height="2.5" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # 弁座
# 連続量でバッグが満ちる時刻は単体SVG用。操作ページでは排出粒に同期する。
apl_plate(APX, SY, BAG_FULL_AT if MANUAL else None)
add(f'<rect x="{APX-9}" y="{SY+44}" width="18" height="2.5" fill="{METAL}" stroke="{K}" stroke-width="1"/>')     # ばねの受け
add(f'<rect x="{APX-2.5}" y="{SY+46.5}" width="5" height="12" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # ねじ
for _k in range(3):
    add(f'<line x1="{APX-2.5}" y1="{SY+50+3.5*_k}" x2="{APX+2.5}" y2="{SY+48+3.5*_k}" stroke="{K}" stroke-width="0.8"/>')
rect(APX - 12, SY + 58, 24, 12, fill=METAL, rx=2, sw=1.8)                                        # つまみ（ぎざぎざ）
for _k in range(1, 6):
    add(f'<line x1="{APX-12+4*_k}" y1="{SY+59}" x2="{APX-12+4*_k}" y2="{SY+69}" stroke="{K}" stroke-width="1"/>')
# APL バイパス弁（2026-11-02）：APL 弁と並んでバッグの管から分かれ、人工呼吸中は開いて、余るガスを APL 弁を通さずに
# 排出へ逃がす。用手換気・自発呼吸では閉じて、APL 弁を働かせる。実機は換気モードに合わせて自動で開閉する
# （図では弁板を下の操作部の棒で動かす形）。断面は APL 弁を左右反転し、ばねとつまみの代わりに操作部を付けた
BYP_DZ = 0 if MANUAL else 6
pipe([(BYP_X, SY), (BYP_X, SY + 10)], inner=EXP, w=10)
rect(BYP_X - 20, SY + 8, 40, 36, fill=METAL, rx=5)
add(f'<rect x="{BYP_X-3.5}" y="{SY+6.8}" width="7" height="7.8" fill="{EXP}"/>')            # 入口
add(f'<rect x="{BYP_X-16}" y="{SY+14}" width="32" height="22" fill="{EXP}"/>')             # 弁の部屋
add(f'<rect x="{BYP_X-21.2}" y="{SY+26.5}" width="6.2" height="7" fill="{EXP}"/>')         # 出口（左へ）
for _sx in (BYP_X - 9, BYP_X + 3.5):
    add(f'<rect x="{_sx}" y="{SY+14}" width="5.5" height="2.5" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # 弁座
add(f'<line x1="{BYP_X}" y1="{SY+20+BYP_DZ}" x2="{BYP_X}" y2="{SY+48}" stroke="{K}" stroke-width="2.2"/>')     # 棒
add(f'<rect x="{BYP_X-8.5}" y="{SY+16.5+BYP_DZ}" width="17" height="3.5" rx="1" fill="{B}" stroke="{K}" stroke-width="1.2"/>')
rect(BYP_X - 11, SY + 44, 22, 11, fill=METAL, rx=2, sw=1.8)                                       # 操作部
text("APLバイパス弁", BYP_X + 24, SY + 30, 13, color="#333")
text("（人工呼吸中に開く）", BYP_X + 24, SY + 46, 11, color="#666")
# 呼吸バッグ：人工呼吸中もリザーバーとしてふくらみ・しぼむ。用手換気では手で押してしぼむ
BG_P = 784                                  # バッグの差し込み口
breathing_bag(BG_P, SY, EXP, BAG_S, BAG_KT)
if MANUAL:
    squeeze_mark(BG_P, SY, gate_win(0, TI))
# 図の中の説明文。操作ページでは隠し、呼吸バッグの名前をクリックしたときの解説に回す（class="svgnote"。コマ撮りでは出す）
add('<g class="svgnote">')
for _k, _ln in enumerate(("用手換気ではピストンが止まり、", "呼吸バッグを手で押して", "患者へガスを送る") if MANUAL else
                         ("人工呼吸中も呼吸バッグは", "リザーバーとして回路に残り、", "ふくらみ・しぼむ")):
    text(_ln, 1030, SY - 2 + 22 * _k, 15, color="#333")   # 2026-11-02：APL バイパス弁の名前と重ならないよう右へ
add('</g>')
# 余剰ガス排出装置
SC_T = 680
pipe([(APX + 20, SY + 30), (APX + 36, SY + 30), (APX + 36, SC_T)], inner=EXP)   # 2026-11-02：点線から管に（APL 弁の出口 → 余剰ガス排出装置）
pipe([(BYP_X - 20, SY + 30), (APX + 36, SY + 30)], inner=EXP)                    # APL バイパス弁の出口 → 合流
EXH_Y = SY + 68                                                                  # 排気の逆止弁（合流のあと。下向きにだけ通す）
check_valve(APX + 36, EXH_Y, EXP, is_open=True, rot=180)
text("排気逆止弁", APX + 26, EXH_Y + 26, 13, "end", color="#333")
# 余剰ガス排出装置（2026-11-02）：金属の箱の中に透明なため（リザーバー）。回路から来たガスはためを通って右端の
# 吸引の口（黒：吸引の配管の色）から手術室の外へ吸い出される。ためは上の口で大気に開いていて、吸引が強すぎても
# 弱すぎても回路に陰圧・陽圧がかからない（開放型）
rect(760, SC_T, 520, 44, fill=METAL, rx=8)
_rx0, _rx1 = APX + 26, 1164
add(f'<rect x="{_rx0}" y="{SC_T+11}" width="{_rx1-_rx0}" height="22" rx="5" fill="{GLASS}" stroke="{K}" stroke-width="1.4"/>')
add(f'<line x1="{_rx0+6}" y1="{SC_T+14.5}" x2="{_rx1-6}" y2="{SC_T+14.5}" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>')
add(f'<line x1="{_rx0+6}" y1="{SC_T+29.5}" x2="{_rx1-6}" y2="{SC_T+29.5}" stroke="{GLASS_SHADE}" stroke-width="2.5" stroke-linecap="round"/>')
for _ex in (APX + 36,):                                       # 上から来る管（ホース）の入口
    add(f'<rect x="{_ex-3.5}" y="{SC_T-1.2}" width="7" height="13" fill="{GLASS}"/>')
for _vx in (1100, 1114):                                         # 大気への口
    add(f'<rect x="{_vx-3}" y="{SC_T-1.2}" width="6" height="13" fill="{GLASS}"/>')
text("大気", 1107.0, SC_T - 6, 12, "middle", color="#333")
add(f'<rect x="{_rx1}" y="{SC_T+13}" width="18" height="18" rx="2" fill="{K}"/>')   # 吸引の口
text("吸引", _rx1 + 9, SC_T + 26, 9, "middle", 700, "#fff", halo=False)
text("→ 手術室外へ", 1200, SC_T - 7, 16, "middle", color="#333")

# ================= 経路データ（JS シミュレーション用） =================


J_FG = (AX, FG_Y)                                  # 新鮮ガスの入口（吸収装置の出口のすぐ上）
NP = (PS_X, MAN_Y)                                 # ピストンの口の分岐
NX = (SX, EXP_Y)                                   # 呼気側の分岐（吸収装置へ／呼吸バッグへ）
APL = (APX, SY) if MANUAL else (BYP_X, SY)         # 余るガスの分岐：用手換気は APL 弁、人工呼吸中は APL バイパス弁（満杯ならここから排出へ）
TUBES = {
    "A": [NP] + valve_detour(IV_X, MAN_Y, 1) + [(IP[0], MAN_Y)] + qpts(IP, C_I, YI)[1:] + [(YX, YY)],          # ピストンの口 → 吸気弁 → 蛇管 → Y
    "B": [(YX, YY), (TR_X, YY), HIL],                                         # Y → 気管（死腔）→ 気管分岐部
    "C": [(YX, YY), YE] + qpts(YE, C_E, EP)[1:] + valve_detour(EV_X, EXP_Y, -1) + valve_detour(PV_X, EXP_Y, -1) + [NX],                      # Y → 蛇管 → 呼気弁 → PEEP/Pmax 弁 → 分岐
    "F": [NX, (AX, EXP_Y), (AX, CB), (AX, CT), J_FG],                         # 分岐 → 吸収装置 → 新鮮ガスの入口
    "G": [J_FG, (AX, MAN_Y)] + valve_detour(DV_X, MAN_Y, 1) + [NP],                                             # 新鮮ガスの入口 → デカップリング弁 → ピストンの口
    "P": [NP, (PS_X, CY0)],                                                   # ピストンの口 → シリンダー
    "H": [NX, (SX, SY), APL],                                                 # 分岐 → 呼吸バッグの口
    "S": ([APL, (APX, SY + 19.5), (APX + 12, SY + 19.5), (APX + 12, SY + 30)] if MANUAL else           # APL 弁の中を回る
          [APL, (BYP_X, SY + 19.5), (BYP_X - 12, SY + 19.5), (BYP_X - 12, SY + 30)])                 # APL バイパス弁の中を回る
         + [(APX + 36, SY + 30), (APX + 36, SC_T + 22), (1180, SC_T + 22)],                          # → 排気の逆止弁 → 余剰ガス排出装置 → 外
}
_cF = cum(TUBES["F"])


_bc = (BG_P - 44, SY)                              # 呼吸バッグの中心（大きさ 1 のとき）
BAG_SLOTS = [(_bc[0] + dx, _bc[1] + dy) for dy in (-18, -9, 0, 9, 18) for dx in (-18, -9, 0, 9, 18)
             if (dx / 26) ** 2 + (dy / 24) ** 2 <= 1]
# 管ごとの粒の間隔の係数（>1 は粒がまばら）。2026-11-02 に吸気弁を右へ動かして（回路内圧計に近すぎたため）
# 管 A が長くなった。粒の数と通り抜ける時間を変えないよう、間隔を長さに比例させて配置を変える前の
# 管の長さ（下の値、px）と同じ粒の数に保つ
H_REF = plen([NX, (SX, SY), (APX, SY)])           # 管 H の基準の長さ（分岐を APL 弁に置いていたときの長さ）
TUBE_REF_LEN = {"A": 354.179, "C": 477.716, "G": 312.0, "H": H_REF}   # C・G：2026-11-02 一方向弁の中の回り道を足す前の長さ。H：人工呼吸中は分岐を APL バイパス弁へ移した（短くなる）ので、移す前の長さ
TUBE_SPACING = {k: round(plen(TUBES[k]) / v, 4) for k, v in TUBE_REF_LEN.items()}
GEO = {
    "kind": "piston",
    "manual": MANUAL,                              # 用手換気（sim_piston.js が見る）
    "CYC": CYC, "TI": TI, "T2": T2, "T3": T3, "FG_RATE": FG_RATE, "VT_P": VT_P,
    "NC_FULL": NC_FULL, "NC_MIN": NC_MIN, "NG_FULL": NG_FULL, "LUNG_MIN": LUNG_MIN,
    "SP": 40.0, "SUP_V": 88.0, "SCAV_V": 120.0,
    # 新鮮ガスの粒が回路に届く時刻のずれ（到着の間隔に対する割合）。用手換気では、吸気中に届く新鮮ガスが
    # デカップリング弁の手前で吸気の流れに合流するため、ずれによって 1 回換気量の粒の数が呼吸ごとにゆらぐ。
    # 平均が VT_P になり、到着が吸気・呼気の切り替わりの瞬間に重ならない値を選んだ（2026-11-02）
    # 1.3.1：供給路の出発時刻の基準を変えたので走査し直し、1 回換気量が 13 に最も近い値
    "supplyPhase": (0.125 if LOW_FLOW else 0.875) if MANUAL else (0.125 if LOW_FLOW else 0.25),
    "tubeSpacing": TUBE_SPACING,
    "tubes": TUBES,
    "absD": [_cF[2], _cF[3]],
    "absorber": {
        "rows": absorber_rows(_cF[2], CT, CB),
        "cap": ABS_CAP, "spread": [0.6, 0.3, 0.1], "fresh": "#ffffff", "used": ABS_USED_C,
    },
    # 供給路は 4 本：流量計（O2 は x=420、N2O は x=100）から合流管で混ざった新鮮ガスを、気化室とバイパスに分ける。
    # 粒の番号 k で選ぶ（偶数 O2・奇数 N2O、6 粒のうち 2 粒が気化室）。2026-11-04：O2 だけが気化室・N2O だけがバイパスに固定されていたのを直した
    "supply": gas_supply.supply_paths([(720, MAN_Y), (720, FG_Y), J_FG]),
    "nodes": {"NP": NP, "JFG": J_FG, "NX": NX, "Y": (YX, YY), "LG": HIL, "APL": APL,
              "CYLM": (PS_X, CY0), "BAGM": (BG_P - 14, SY)},
    "cylinder": {"x": PS_X, "top": CY0 + 4, "keyT": HEAD_KT, "keyY": HEAD_Y},
    "bag": {"pivot": (BG_P, SY), "slots": BAG_SLOTS, "keyT": BAG_KT, "keyS": BAG_S, "keyN": BAG_N},
    "lung": {"hilum": HIL, "s0": LUNG_S0, "s1": LUNG_S1,
             "slots": lung_slots(LOBES, LOBE_T)},
    "exhale": {"tau": TAU, "tEnd": T_EXH},
}
if len(sys.argv) > 3:
    json.dump(GEO, open(sys.argv[3], "w"), ensure_ascii=False)
add('<g id="particles"></g>')

# ================= 字幕と進行バー =================
add('<g class="svgcap">')
CAP_Y = 830
add(f'<rect x="12" y="{CAP_Y-28}" width="{W-24}" height="44" rx="8" fill="#f4f1fb" stroke="#cbbfe8"/>')
_CAPS = ((((0, TI), "吸気", "呼吸バッグを手で押すと、ガスは吸収装置を通り、新鮮ガスと合わさってデカップリング弁と吸気弁から患者へ", K),
          ((TI, CYC), "呼気", "呼気と新鮮ガスが呼吸バッグへ戻ってふくらませる。いっぱいになって圧が上がると APL 弁から余剰ガス排出装置へ", EXP_ARROW))
         if MANUAL else
         (((0, TI), "吸気", "ピストンが押し上がり、ガスを吸気弁から患者へ送る。デカップリング弁は閉じ、新鮮ガスは呼吸バッグへ", K),
          ((TI, T2), "呼気①", "呼気は呼気弁と PEEP/Pmax 弁を通って呼吸バッグへ。人工呼吸中もバッグがふくらむ", EXP_ARROW),
          ((T2, CYC), "呼気②", "ピストンが下がり、バッグのガスと新鮮ガスをデカップリング弁から吸い込む", EXP_ARROW)))
for (a, b), lab, msg, col in _CAPS:
    add(gate_win(a, b))
    add(f'<rect x="24" y="{CAP_Y-20}" width="72" height="28" rx="6" fill="{col}"/>')
    text(lab, 60, CAP_Y + 1, 18, "middle", 700, "#fff", halo=False)
    text(msg, 108, CAP_Y + 1, 17, halo=False)
    add('</g>')
BX, BW = 1110, 170
add(f'<rect x="{BX}" y="{CAP_Y-8}" width="{BW*TI/CYC:.1f}" height="10" fill="#444"/>')
add(f'<rect x="{BX + BW*TI/CYC:.1f}" y="{CAP_Y-8}" width="{BW*(1-TI/CYC):.1f}" height="10" fill="{EXP_ARROW}"/>')
if not MANUAL:
    add(f'<rect x="{BX + BW*T2/CYC:.1f}" y="{CAP_Y-8}" width="2" height="10" fill="#fff"/>')
add(f'<rect x="{BX}" y="{CAP_Y-14}" width="3" height="22" fill="#d33"><animate attributeName="x" values="{BX};{BX+BW}" dur="{CYC}s" repeatCount="indefinite"/></rect>')

add('</g>')

# ================= 部品の名前（記号なし） =================
# ガス供給：右側の列に縦にそろえ、O2 の系統へ引き出し線でつなぐ
LX = 500
label("③", "逆止弁", LX, CHK_Y); leader(463, CHK_Y, LX - 16, CHK_Y)
label("②", "減圧弁", LX, REG_Y); leader(467, REG_Y, LX - 16, REG_Y)
label("①", "ボンベ", LX, 603); leader(476, 603, LX - 16, 603)
label("①", "中央配管", LX, OUT_Y + 14); leader(412, OUT_Y + 14, LX - 16, OUT_Y + 14)
text("亜酸化窒素", 130, CUT_Y - 18, 17); text("遮断弁", 130, CUT_Y + 3, 17)
label("⑤", "流量計", 48, 205, "below")   # 2026-11-04：図の枠の点線にかからないよう右へ
label("⑥", "酸素フラッシュ", 512, FLUSH_Y + 45, "right")
label("⑦", "気化器", 500, VB + 66, "right")
label("⑧", "共通ガス出口", CGO_X + 10, 56, "left")
# 呼吸回路
label("⑨", "吸気弁", IV_X, 62, "right")
text("蛇管・", 1182, 162, 18); text("Yピース", 1182, 186, 18)
text("二酸化炭素", 848, 349, 18); text("吸収装置", 848, 373, 18)
label("⑪", "呼気弁", EV_X, EXP_Y - 58, "right")
text("APL弁", APX + 10, SY - 14, 19, "middle")   # 2026-11-02：APL 弁の真上（管のすぐ上）へ。旧：label(…, SY - 46, "left") で左上に離れていた
text("呼吸バッグ", 748, SY + 64, 17, "middle")   # 2026-11-02：APL 弁の本体と重ならないよう 8 px 左へ。満杯のバッグの輪郭に近かったので 6 px 下へ
text("新鮮ガス・", DV_X - 40, 58, 16); text("デカップリング弁", DV_X - 40, 80, 16)
label("⑯", "余剰ガス排出装置", 882, SC_T - 14, "right")   # 2026-11-02：粒の通り道と重ならないよう箱の上へ

# ================= 凡例 =================
L2 = 770
# 2026-11-02：管の色の凡例（吸気側・呼気側）をやめ、粒の色の凡例にした
add(f'<circle cx="30" cy="{L2-6}" r="6" fill="#2b2b2b" stroke="#fff" stroke-width="1"/>')
text("CO₂ を含まないガス", 44, L2, 17)
add(f'<circle cx="222" cy="{L2-6}" r="6" fill="{C_CO2_DOT}" stroke="#fff" stroke-width="1"/>')
text("CO₂ を含むガス", 236, L2, 17)
# 2026-11-02：流れの矢印の凡例はやめた（流れの矢印をやめたため）

out[PIPE_MARK:PIPE_MARK] = flush_pipes()
add("</svg>")
open(sys.argv[1], "w").write("\n".join(o for o in out if o))
