# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
"""麻酔器・呼吸回路の模式図（上昇式ベローズ）実行時シミュレーション用の土台 SVG。
弁・ベローズ・駆動ガスの動きは SMIL、ガスの粒はブラウザ側の JS（sim_bellows.js）が描く。
管の経路や部屋の位置は JSON（argv[3]）に書き出す。

使い方: python3 figure_bellows.py out.svg color out_geo.json [low] [manual] [en]
  low を付けると低流量の場面（新鮮ガスを 1/4 に減らし、ベローズの送り出しを増やして患者に入る量はそろえる）
B5判の本文幅（約150 mm）に縮小して、本文の文字が約7.5 pt になる大きさで描く。
"""
import json
import math
import sys

import gas_supply
import palette
import svg
from breath import LUNG_MIN, LUNG_S0, LUNG_S1, TAU, T_EXH, exh_frac
from gas_supply import CGO_X, CHK_Y, CUT_Y, FLUSH_Y, FM_B, GASES, MAN_Y, OUT_Y, REG_Y, VB
from geometry import cum, plen, qpts, unit
from palette import *   # noqa: F401,F403  色と字体（K・B・METAL・GLASS など）
from parts import apl_plate, breathing_bag, check_valve, hose, one_way_valve, port, squeeze_mark, valve_detour
from patient import absorber, absorber_rows, airway, lung_slots, pressure_gauge, y_piece
from svg import CYC, GAS_W, TI, add, anim, dashed, flush_pipes, gate_open, label, leader, out, pipe, rect, text


MODE = sys.argv[2] if len(sys.argv) > 2 else "2c"
EXP_C, EXP_ARROW, PIPE = (palette.by_mode(MODE)[k] for k in ("EXP_C", "EXP_ARROW", "PIPE"))
W, H = 1340, 860           # 2026-11-03：ピストン式と同じ幅にそろえた（患者の側を右へ 140 px、蛇管を長く）
_FLAGS = set(sys.argv[4:])
LOW_FLOW = "low" in _FLAGS
MANUAL = "manual" in _FLAGS               # 用手換気の場面（切替弁を用手に倒し、呼吸バッグを手で押して換気する。2026-11-02）
LANG = "en" if "en" in _FLAGS else "zh" if "zh" in _FLAGS else "tw" if "tw" in _FLAGS else "ja"       # en：図の中の文字を英語にする（labels_en.py。2026-11-02）
svg.configure(LANG, "b")
# 新鮮ガス（粒/秒）。通常は 2（1 呼吸 12 粒、分時換気量に近い）。低流量は 0.5（1 呼吸 3 粒、分時換気量の約 1/4）
FG_RATE = 0.5 if LOW_FLOW else 2.0
# ベローズの中の粒（満杯・吸気の終わり）。低流量では吸気中の新鮮ガスが減るぶん、ベローズが多く送り出す
# （患者に入る量 VT_P はどちらも 13 粒：9＋4 と 12＋1）
NB_FULL, NB_MIN = (14, 2) if LOW_FLOW else (14, 5)
VT_B = NB_FULL - NB_MIN    # ベローズが送り出す量
VT_P = VT_B + FG_RATE * TI # 患者に入る量（ベローズ＋吸気中の新鮮ガス）


def _bellows_fill(t):
    """呼気開始 t 秒後にベローズへ届いた粒の数（呼気＋新鮮ガス）"""
    return VT_P * exh_frac(t) + FG_RATE * t


T_FULL = TI + next(k * 0.005 for k in range(1, 20000) if _bellows_fill(k * 0.005) >= VT_B)   # ベローズが満杯になる時刻
BELLOWS_KT = [0.0, TI] + [TI + k * 0.05 for k in range(1, int((T_FULL - TI) / 0.05))] + [T_FULL, CYC]
BELLOWS_SC = [1.0, NB_MIN / NB_FULL] + [min(1.0, (NB_MIN + _bellows_fill(t - TI)) / NB_FULL) for t in BELLOWS_KT[2:]]
assert len(BELLOWS_KT) == len(BELLOWS_SC)
# 用手換気：呼吸バッグがベローズの代わりに回路のガスをためる。バッグの中の粒の数はベローズと同じ決まり
# （吸気で NB_FULL → NB_MIN、呼気で呼気と新鮮ガスがたまり、満杯になると APL 弁から逃がす）なので、
# ベローズの伸びのキーをそのまま使って大きさに直す。ベローズは止まっている（縮んだまま）
BAG_S = [0.72 + 0.33 * v for v in BELLOWS_SC]      # 呼吸バッグの大きさ（満杯で 1.05 倍）
_BSC = [NB_MIN / NB_FULL] * len(BELLOWS_SC) if MANUAL else BELLOWS_SC


# ================= 配置の基準 =================
# 左：ガス供給機構・気化器（x 12〜680）、右：呼吸回路（x 692〜1188）

AX = 790                          # 二酸化炭素吸収装置
ABS_CAP = 15.0                    # 吸収剤 1 層が吸える CO2 の粒の数（実際の数時間以上を数分に縮めた値）。
                                  # 低流量では約 27 呼吸、新鮮ガス多めでは約 150 呼吸で全層を使い切る（どちらも同じ吸収剤）
CT, CB = 286, 426                 # 2026-11-02：呼気側の横の管を上げるのに合わせて 14 px 上げた
EXP_Y = 462                       # 呼気側の横の管（2026-11-02：呼気弁がベローズのハウジングに接していたので 18 px 上げた）
SX, SY = 900, 592                 # 切替弁（2026-11-01：人工呼吸器の基部の高さに合わせて 12 px 下げた）
IV_X = 940                        # 吸気弁（2026-11-03：幅をそろえたぶん 60 px 右へ）
EV_X = 1060                       # 呼気弁（2026-11-03：75 px 右へ）
YX, YY = 1210, 270                # Y ピース（2026-11-03：幅をそろえるため患者の側を 140 px 右へ）

# ================= 土台 =================
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')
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

# ================= 呼吸回路 =================
INSP, EXP = INSP_C, EXP_C
# 新鮮ガス → 吸収装置の出口側
pipe([(CGO_X + 20, MAN_Y), (720, MAN_Y), (720, 230), (AX - 6, 230)], inner=INSP)
# 吸収装置 → 吸気弁 → 吸気蛇管
pipe([(AX, CT), (AX, MAN_Y), (IV_X + 32, MAN_Y)], inner=INSP)
one_way_valve(IV_X, MAN_Y, 1, INSP_FILL, open_phase="insp")


# 吸気弁・呼気弁の蛇管の差し込み口
IP = (IV_X + 32 + 16, MAN_Y)               # 吸気弁の口（つばの位置）
EP = (EV_X + 32 + 16, EXP_Y)               # 呼気弁の口
# Y ピース：枝の向きは、つながる蛇管の終わりの向きに合わせる
C_I = (1130, MAN_Y)                         # 吸気蛇管の曲がり具合（制御点）
C_E = (1248, EXP_Y)                        # 呼気蛇管の曲がり具合
YL = 36
_ui = unit(C_I[0], C_I[1], YX, YY)
_ue = unit(C_E[0], C_E[1], YX, YY)
YI = (YX - YL * _ui[0], YY - YL * _ui[1])  # 吸気側の枝の口
YE = (YX - YL * _ue[0], YY - YL * _ue[1])  # 呼気側の枝の口
YP = (1238, YY)                            # 患者側の口
# 回路内圧計
pipe([(AX, 180), (AX + 30, 180)], inner=INSP, w=9)
# 針：回路内圧（cmH2O）に合わせて回る。目盛は 0〜30 cmH2O を 240°（150°→390°）に割り当てる
# 従量式・定常流の波形：吸気の始めに抵抗分だけ跳ね上がり、吸気中は直線的に上がって吸気終末で最高。
# 呼気に入ると急に下がり、ベローズが上がりきって余剰ガス弁が開いたあとは弁の開放圧が残る
GX, GY = AX + 50, 180
P_KEYS = [(0.0, 2.5), (0.12, 6.0), (TI, 16.0), (TI + 0.12, 3.0), (max(TI + 0.4, T_FULL - 0.15), 1.5), (T_FULL + 0.15, 2.5), (CYC, 2.5)]
pressure_gauge(GX, GY, P_KEYS)
text("回路内圧計", AX + 76, 187, 17)
text("cmH₂O", AX + 76, 203, 11, color="#555")
# 呼気側の管：呼気弁 → 吸収装置
pipe([(EV_X + 32, EXP_Y), (AX, EXP_Y), (AX, CB)], inner=EXP)
# 弁の差し込み口
port(IV_X + 32, MAN_Y, IP[0], IP[1])
port(EV_X + 32, EXP_Y, EP[0], EP[1])
# 蛇管：差し込み口から Y ピースの枝まで、わずかに曲げて柔らかさを表す
hose((IP[0] + 3, IP[1]), C_I, YI, INSP)
hose((EP[0] + 3, EP[1]), C_E, YE, EXP)
# 患者（2026-11-01 変更）：Y ピースの口から気管（死腔）が右へ、そして下へ降り、気管分岐部で 2 葉の肺胞につながる。
# 気管の中のガスは CO2 を受け取らない。肺胞の輪郭は容量に合わせて伸び縮みする（SMIL）
TR_X = 1290                                 # 気管の縦の部分の x
HIL = (TR_X, 362)                           # 気管分岐部（肺胞の入口。肺の伸縮の中心）
LOBES = (TR_X - 19, TR_X + 19)              # 左右の肺葉の中心 x
LOBE_W, LOBE_T, LOBE_B = 30, 386, 492       # 肺葉の幅と上下（気管支に長さをもたせるため分岐部から 24 px 下）
LOBE = (LOBE_W, LOBE_T, LOBE_B)
airway(YP, TR_X, HIL, LOBES, LOBE, VT_P, MODE)
text("患者", TR_X, 250, 15, "middle", 700)
text("気管", TR_X - 10, 322, 12, "end", color="#333")     # 2026-11-04：図の枠の点線にかからないよう気管の左へ
text("(死腔)", TR_X - 10, 338, 11, "end", color="#333")
if LANG == "en":                                  # 英語は 1 行では蛇管にかかるので、(dead と space) の 2 行に分ける
    text("space)", TR_X - 10, 344, 9, "end", color="#333")
text("肺胞", TR_X, 508, 13, "middle", color="#333")   # 2026-11-02：輪郭の袋のふくらみと重ならないよう 8 px 下げた
y_piece((YX, YY), YI, YE, YP, _ui, _ue)
one_way_valve(EV_X, EXP_Y, -1, EXP, open_phase="exp")
absorber(AX, CT, CB)
# 吸収装置のバイパス（1.7.0、2026-11-05。平林剛先生の提案）：換気を止めずに吸収剤を交換できるよう、一部の機種（GE Carestation 620 系、
# アコマなど）にある迂回路。吸収装置の入口側（下）で分かれて左を上がり、出口側（上）で合流する。途中の栓（青＝動く部品）はふだん閉じていて、
# 操作ページの「バイパス」ボタンで開く（svg に class bypOpen が付くと栓が 90° 回って通路がつながり、粒は GEO の bypass の道を通る）
BYP_X = 722
BYP_B, BYP_T = CB + 20, CT - 20                   # 分岐（下）と合流（上）の高さ
BYP_V = (BYP_B + BYP_T) / 2                       # 栓の高さ
pipe([(AX, BYP_B), (BYP_X, BYP_B), (BYP_X, BYP_T), (AX, BYP_T)], inner=EXP, w=10)
rect(BYP_X - 13, BYP_V - 13, 26, 26, fill=METAL, rx=4)                                                    # 栓の本体
add(f'<rect x="{BYP_X-2.5}" y="{BYP_V-14.2}" width="5" height="28.4" fill="{EXP}"/>')                      # 本体の中の通路
add(f'<g class="bypPlug" style="transform-box:fill-box;transform-origin:center">'
    f'<circle cx="{BYP_X}" cy="{BYP_V}" r="8" fill="{B}" stroke="{K}" stroke-width="1.4"/>'
    f'<rect x="{BYP_X-9}" y="{BYP_V-2.5}" width="18" height="5" fill="{EXP}"/>'                           # 栓の穴（閉：横向きで通路をふさぐ。開：縦向き）
    f'<line x1="{BYP_X-9}" y1="{BYP_V-2.5}" x2="{BYP_X+9}" y2="{BYP_V-2.5}" stroke="{K}" stroke-width="0.8"/>'
    f'<line x1="{BYP_X-9}" y1="{BYP_V+2.5}" x2="{BYP_X+9}" y2="{BYP_V+2.5}" stroke="{K}" stroke-width="0.8"/></g>')
text("バイパス弁", BYP_X - 22, BYP_B + 24, 13, color="#333")
# 切替弁
pipe([(SX, EXP_Y), (SX, SY - 22)], inner=EXP)
# 切替弁の断面（2026-11-02）：本体（灰）に 3 本の通路（上：呼気側の合流点から、左：APL 弁・呼吸バッグへ、
# 右：人工呼吸器へ）。真ん中の回る栓（青＝動く部品）に L 字の穴があり、人工呼吸の位置では上と右をつなぎ、
# 左（用手側）をふさぐ。レバーを用手に倒すと栓が回り、上と左がつながる
rect(SX - 36, SY - 22, 72, 44, fill=METAL, rx=6)
_hw = 4
add(f'<rect x="{SX-_hw}" y="{SY-23.2}" width="{2*_hw}" height="{23.2}" fill="{EXP}"/>')
add(f'<rect x="{SX-37.2}" y="{SY-_hw}" width="{74.4}" height="{2*_hw}" fill="{EXP}"/>')
add(f'<circle cx="{SX}" cy="{SY}" r="14" fill="{B}" stroke="{K}" stroke-width="2.2"/>')
add(f'<rect x="{SX-_hw}" y="{SY-15.2}" width="{2*_hw}" height="{15.2+_hw}" fill="{EXP}"/>')
if MANUAL:                                     # 用手：栓の L 字の穴が上と左（APL 弁・呼吸バッグ）をつなぐ
    add(f'<rect x="{SX-15.2}" y="{SY-_hw}" width="{15.2+_hw}" height="{2*_hw}" fill="{EXP}"/>')
else:                                          # 人工呼吸：上と右（人工呼吸器）をつなぐ
    add(f'<rect x="{SX-_hw}" y="{SY-_hw}" width="{15.2+_hw}" height="{2*_hw}" fill="{EXP}"/>')
text("用手", SX - 30, SY - 30, 15, "middle", 700, color="#333")
text("人工呼吸", SX + 34, SY - 30, 13, "middle", 700, color="#333")
# 用手換気側：APL 弁と呼吸バッグ
APX = 800
pipe([(SX - 36, SY), (770, SY)], inner=EXP)
pipe([(APX, SY), (APX, SY + 10)], inner=EXP, w=10)
# APL 弁の断面（2026-11-02）：上の口から入ったガスの圧が、ばねで弁座に押しつけられた弁板（青）を押し下げると開き、
# 横の出口から余剰ガス排出装置へ出る。下のつまみを回すと、ねじでばねの受けが上下し、開く圧（設定圧）が変わる。
# ベローズ式（人工呼吸中）は回路から外れているので閉じた姿
rect(APX - 20, SY + 8, 40, 48, fill=METAL, rx=5)
add(f'<rect x="{APX-3.5}" y="{SY+6.8}" width="7" height="{7.8}" fill="{EXP}"/>')            # 入口
add(f'<rect x="{APX-16}" y="{SY+14}" width="32" height="32" fill="{EXP}"/>')               # 弁の部屋
add(f'<rect x="{APX+15}" y="{SY+26.5}" width="6.2" height="7" fill="{EXP}"/>')            # 出口（右へ）
for _sx in (APX - 9, APX + 3.5):
    add(f'<rect x="{_sx}" y="{SY+14}" width="5.5" height="2.5" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # 弁座
apl_plate(APX, SY, T_FULL if MANUAL else None)
add(f'<rect x="{APX-9}" y="{SY+44}" width="18" height="2.5" fill="{METAL}" stroke="{K}" stroke-width="1"/>')     # ばねの受け
add(f'<rect x="{APX-2.5}" y="{SY+46.5}" width="5" height="12" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # ねじ
for _k in range(3):
    add(f'<line x1="{APX-2.5}" y1="{SY+50+3.5*_k}" x2="{APX+2.5}" y2="{SY+48+3.5*_k}" stroke="{K}" stroke-width="0.8"/>')
rect(APX - 12, SY + 58, 24, 12, fill=METAL, rx=2, sw=1.8)                                        # つまみ（ぎざぎざ）
for _k in range(1, 6):
    add(f'<line x1="{APX-12+4*_k}" y1="{SY+59}" x2="{APX-12+4*_k}" y2="{SY+69}" stroke="{K}" stroke-width="1"/>')
# 呼吸バッグ：人工呼吸中は切替弁で回路から外れて止まっている。用手換気では手で押してしぼみ、呼気でふくらむ
BG_P = 772                                  # バッグの差し込み口
if MANUAL:
    breathing_bag(BG_P, SY, EXP, BAG_S, BELLOWS_KT)
    squeeze_mark(BG_P, SY, gate_open("insp"))
else:
    breathing_bag(BG_P, SY, EXP)
# 人工呼吸器（上昇式ベローズ）
# 呼気と新鮮ガスがベローズを下から押し上げ、吸気では駆動ガス（O2）がハウジング内で
# ベローズを押し下げて、中のガスを患者へ送る。
# 2026-11-01 配置変更：切替弁からの管は、ベローズ基部（台座）の横面に直接つなぐ。人工呼吸器の箱を
# 切替弁のすぐ右に寄せ、管の容積（粒の数）を実機の接続ホースに近づける（旧：299 px、新：約 170 px）
VX0 = 1022                                  # 箱の左端（切替弁のすぐ右。2026-11-03：60 px 右へ）
HX0, HX1 = VX0 + 12, VX0 + 70               # 透明なハウジングの左右
BASE_T, BASE_B = SY - 7, SY + 7             # ベローズ基部（台座）。管はこの横面に入る
BBOT = BASE_T                               # ベローズの底板
BTOP = BBOT - 64                            # ベローズの上端（満杯）
HY0, HY1 = BTOP - 12, BASE_B + 2            # ハウジングの上下
VY0, VY1 = HY0 - 6, HY1 + 12                # 箱の上下
CONN_Y = SY                                 # 回路側からベローズ基部へ入る管の高さ（切替弁と同じ）
HXc = (HX0 + HX1) / 2
pipe([(SX + 36, SY), (HX0 + 3, SY)], inner=EXP)
# 2026-11-01：人工呼吸器を囲む箱と「人工呼吸器」の文字はやめた（部品の名前「ベローズ」だけを置く）
BX0, BX1 = HX0 + 8, HX1 - 8                                  # ベローズの左右
add(f'<rect x="{HX0}" y="{HY0}" width="{HX1-HX0}" height="{HY1-HY0}" rx="10" fill="#fff" stroke="{K}" stroke-width="2"/>')
_kb = ";".join(f"{k/CYC:.4f}" for k in BELLOWS_KT)
_sc = _BSC                                         # ベローズの縦の伸び（底板を基準。用手換気では止まっている）
_top = [BBOT - v * (BBOT - BTOP) for v in _sc]   # 天板の高さ
_dh = ";".join(f"{max(0.0, t - (HY0 + 2)):.1f}" for t in _top)
add(f'<rect x="{HX0+2}" y="{HY0+2}" width="{HX1-HX0-4}" height="{BTOP-HY0-2}" rx="8" fill="#e6e6e6">'
    + anim("height", _dh, _kb) + '</rect>')
add(f'<defs><clipPath id="bdrv"><rect x="{HX0+2}" y="{HY0+2}" width="{HX1-HX0-4}" height="{BTOP-HY0-2}">'
    + anim("height", _dh, _kb) + '</rect></clipPath></defs>')
# ベローズ：蛇腹の側面（中は回路のガス＝呼気側の色）
left, right = [], []
n = 6
for i in range(n + 1):
    yy = BTOP + 4 + i * (BBOT - BTOP - 4) / n
    dx = 0 if i % 2 == 0 else 5
    left.append((BX0 + dx, yy))
    right.append((BX1 - dx, yy))
poly = left + right[::-1]
add(f'<g transform="translate(0,{BBOT})"><g><animateTransform attributeName="transform" type="scale" '
    f'values="{";".join(f"1 {v:.4f}" for v in _BSC)}" keyTimes="{";".join(f"{k/CYC:.4f}" for k in BELLOWS_KT)}" dur="{CYC}s" repeatCount="indefinite"/>'
    f'<g transform="translate(0,{-BBOT})">')
add('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + f'" fill="{EXP}" stroke="{K}" stroke-width="1.8" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>')
add(f'<rect x="{BX0-2}" y="{BTOP}" width="{BX1-BX0+4}" height="5" rx="1.5" fill="{K}"/>')
add('</g></g></g>')
# 台座（マニホールド）：白地に黒枠。横から入ったガスが中の通路を通り、底板の中央の口からベローズへ上がる
add(f'<rect x="{HX0+2}" y="{BASE_T}" width="{HX1-HX0-4}" height="{BASE_B-BASE_T}" fill="#fff" stroke="{K}" stroke-width="2"/>')
add(f'<rect x="{HX0+2}" y="{BASE_T}" width="{HX1-HX0-4}" height="4" fill="{K}"/>')                       # 底板
add(f'<path d="M {HX0+2},{SY} L {HXc},{SY} L {HXc},{BBOT-3}" fill="none" stroke="{K}" stroke-width="{GAS_W-3}" stroke-linecap="butt" stroke-linejoin="miter"/>')
add(f'<path d="M {HX0+1},{SY} L {HXc},{SY} L {HXc},{BBOT-3}" fill="none" stroke="{EXP}" stroke-width="{GAS_W-7}" stroke-linecap="butt" stroke-linejoin="miter"/>')
# 2026-11-02：ベローズの上下の矢印はやめた（動きはベローズのアニメーションと粒で分かる）
# 駆動ガス（O2）の入口：内腔は駆動ガスの色（灰）で、ハウジングの壁を切ってハウジングの中の駆動ガスにつなぐ。
# 2026-11-02：入る・出る向きの矢印はやめた（駆動ガスの粒の動きで分かる）
DRV_C = "#e6e6e6"
DRV_END = VX0 + 84
add(f'<path d="M {HX1 - 1},{HY0 + 7} L {DRV_END},{HY0 + 7}" fill="none" stroke="{K}" stroke-width="9" stroke-linecap="butt"/>')
add(f'<path d="M {HX1 - 7},{HY0 + 7} L {DRV_END},{HY0 + 7}" fill="none" stroke="{DRV_C}" stroke-width="5" stroke-linecap="butt"/>')
# 管の先端に O₂ の識別色の帯（配管端末器の帯と同じ見せ方。2026-11-05 著者の判断：内腔は「押すためのガス」の灰のまま、
# 「O₂ の供給から来る」印として帯だけ緑。2 色版は白）
add(f'<rect x="{DRV_END - 8}" y="{HY0}" width="8" height="14" rx="1.5" fill="{PIPE["O₂"]}" stroke="{K}" stroke-width="1.2"/>')
text("駆動ガス（O₂）", DRV_END + 18, HY0 + 12, 13, color="#333")
text("ベローズ", HX1 + 12, HY0 + 62, 16, weight=700)
if MANUAL:   # 用手換気で止まっていることの注記。操作ページでは隠して解説に回す（class="svgnote"。コマ撮りでは出す。2026-11-02）
    add('<g class="svgnote">')
    text("（止まっている）", HX1 + 12, HY0 + 82, 13, color="#666")
    add('</g>')
# 余剰ガス排出装置
SC_T = 680
pipe([(APX + 20, SY + 30), (APX + 36, SY + 30), (APX + 36, SC_T)], inner=EXP)   # 2026-11-02：点線から管に（APL 弁の出口 → 余剰ガス排出装置）
# 余剰ガス弁（スピル弁）：ベローズの基部から箱の底を抜けて余剰ガス排出装置へ
# 台座の中の通路から下へ分かれ、底を抜けて余剰ガス弁まで 1 本の通路（2026-11-03：以前は底から別の通路を描いていて、その角張った
# 黒い端が台座の通路にかぶさり、遮られて見えた）
add(f'<path d="M {HXc},{SY} L {HXc},{VY1 - 6}" fill="none" stroke="{K}" stroke-width="{GAS_W-3}" stroke-linecap="butt"/>')
add(f'<path d="M {HXc},{SY} L {HXc},{VY1 - 6}" fill="none" stroke="{EXP}" stroke-width="{GAS_W-7}" stroke-linecap="butt"/>')
# 2026-11-02：逆止弁と同じ構造を下向きにした断面。ベローズが上がりきったあと（呼気の終わり）だけ弁板が開き、
# 回路の余ったガスを余剰ガス排出装置へ逃がす。吸気中は駆動ガスの圧で閉じている
_fo = T_FULL / CYC
check_valve(HXc, VY1, EXP, rot=180, anim=None if MANUAL else ([0, 0, -80, -80, 0], f"0;{_fo:.4f};{min(_fo + 0.01, 0.98):.4f};0.99;1"))
text("余剰ガス弁", HXc + 16, VY1 + 26, 13, color="#333")
pipe([(HXc, VY1 + 9), (HXc, SC_T)], inner=EXP)   # 2026-11-02：点線から管に（余剰ガス弁 → 余剰ガス排出装置）
# 余剰ガス排出装置（2026-11-02）：金属の箱の中に透明なため（リザーバー）。回路から来たガスはためを通って右端の
# 吸引の口（黒：吸引の配管の色）から手術室の外へ吸い出される。ためは上の口で大気に開いていて、吸引が強すぎても
# 弱すぎても回路に陰圧・陽圧がかからない（開放型）
rect(760, SC_T, 556, 44, fill=METAL, rx=8)
_rx0, _rx1 = APX + 26, 1292
add(f'<rect x="{_rx0}" y="{SC_T+11}" width="{_rx1-_rx0}" height="22" rx="5" fill="{GLASS}" stroke="{K}" stroke-width="1.4"/>')
add(f'<line x1="{_rx0+6}" y1="{SC_T+14.5}" x2="{_rx1-6}" y2="{SC_T+14.5}" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>')
add(f'<line x1="{_rx0+6}" y1="{SC_T+29.5}" x2="{_rx1-6}" y2="{SC_T+29.5}" stroke="{GLASS_SHADE}" stroke-width="2.5" stroke-linecap="round"/>')
for _ex in (APX + 36, HXc):                                       # 上から来る管（ホース）の入口
    add(f'<rect x="{_ex-3.5}" y="{SC_T-1.2}" width="7" height="13" fill="{GLASS}"/>')
for _vx in (1150, 1164):                                         # 大気への口（2026-11-03：余剰ガス弁からの管（x = 1063）と重なったので右へ）
    add(f'<rect x="{_vx-3}" y="{SC_T-1.2}" width="6" height="13" fill="{GLASS}"/>')
text("大気", 1157.0, SC_T - 6, 12, "middle", color="#333")
add(f'<rect x="{_rx1}" y="{SC_T+13}" width="18" height="18" rx="2" fill="{K}"/>')   # 吸引の口
text("吸引", _rx1 + 9, SC_T + 26, 9, "middle", 700, "#fff", halo=False)
text("→ 手術室外へ", 1260, SC_T - 7, 16, "middle", color="#333")


# ================= 経路データ（JS シミュレーション用） =================


J_FG = (AX, 230)
VP = (HX0 + 3, SY)                                     # 人工呼吸器の口（ベローズ基部の横面）
LG = HIL                                               # 肺胞の入口（気管分岐部）
TUBES = {
    "A": [J_FG, (AX, MAN_Y)] + valve_detour(IV_X, MAN_Y, 1) + [(IP[0], MAN_Y)] + qpts(IP, C_I, YI)[1:] + [(YX, YY)],     # 回路の入口 → 吸気弁 → 吸気蛇管 → Y
    "B": [(YX, YY), (TR_X, YY), HIL],                                                   # Y → 気管（死腔）→ 気管分岐部
    "C": [(YX, YY), YE] + qpts(YE, C_E, EP)[1:] + valve_detour(EV_X, EXP_Y, -1) + [(SX, EXP_Y)],                      # Y → 呼気蛇管 → 呼気弁 → 合流点
    "D": [(SX, EXP_Y), (AX, EXP_Y), (AX, CB), (AX, CT), J_FG],                          # 合流点 → 吸収装置 → 回路の入口
    "E": [(SX, EXP_Y), (SX, SY), VP],                                                     # 合流点 → 切替弁 → 人工呼吸器の口
    "S": [VP, (HXc, SY), (HXc, VY1), (HXc, SC_T + 22), (1300, SC_T + 22)],              # 台座 → 余剰ガス弁 → 排出装置 → 外
}
if MANUAL:
    # 用手換気：合流点 → 切替弁 → 左へ APL 弁の分岐まで（ここから呼吸バッグへ出入りする）。余ったガスは APL 弁の
    # 弁座と弁板のすき間から弁板のふちを回って余剰ガス排出装置へ（ピストン式の APL 弁と同じ道）
    VP = (APX, SY)
    TUBES["E"] = [(SX, EXP_Y), (SX, SY), VP]
    TUBES["S"] = [VP, (APX, SY + 19.5), (APX + 12, SY + 19.5), (APX + 12, SY + 30), (APX + 36, SY + 30),
                  (APX + 36, SC_T + 22), (1300, SC_T + 22)]
_bc = (BG_P - 44, SY)                              # 呼吸バッグの中心（大きさ 1 のとき）
BAG_SLOTS = [(_bc[0] + dx, _bc[1] + dy) for dy in (-18, -9, 0, 9, 18) for dx in (-18, -9, 0, 9, 18)
             if (dx / 26) ** 2 + (dy / 24) ** 2 <= 1]


_cD = cum(TUBES["D"])

# 管ごとの粒の間隔の係数（>1 は粒がまばら）。2026-11-02 に呼気弁と吸収装置を上げて（呼気弁がベローズの
# ハウジングに接していたため）管 C・D が短く、E が長くなった。粒の数と管を通り抜ける時間が変わると、
# 新鮮ガス多めの場面で吸収装置に届く CO2 が 0 になるなど振る舞いまで変わるので、間隔を長さに比例させて
# 配置を変える前の管の長さ（下の値、px）と同じ粒の数に保つ
TUBE_REF_LEN = {"A": 463.721, "C": 371.995, "D": 360.0, "E": 189.0}   # A：2026-11-02 吸気弁の中の回り道を足す前の長さ
TUBE_SPACING = {k: round(plen(TUBES[k]) / v, 4) for k, v in TUBE_REF_LEN.items()}
GEO = {
    "CYC": CYC, "TI": TI, "FG_RATE": FG_RATE, "NB_FULL": NB_FULL, "NB_MIN": NB_MIN,
    "VT_B": VT_B, "VT_P": VT_P, "T_FULL": T_FULL,
    "SP": 40.0, "SUP_V": 88.0, "SCAV_V": 120.0, "LUNG_MIN": LUNG_MIN,
    # 新鮮ガスの粒が回路に届く時刻のずれ（到着の間隔に対する割合）。低流量では到着の間隔（2 秒）が吸気時間と
    # 同じで、ずらさないと毎回ちょうど流れの切り替わりの瞬間に届き、合流点で粒が重なって回路を回り続ける
    # 1.3.1：供給路の出発時刻の基準を変えたので走査し直し、1 回換気量が 13 に最も近い値（多め 13.00 で一定。以前は 14 だった）
    "supplyPhase": (0.0 if LOW_FLOW else 0.375) if MANUAL else (0.0 if LOW_FLOW else 0.25),
    "tubeSpacing": TUBE_SPACING,
    "tubes": TUBES,
    "absD": [_cD[2], _cD[3]],                                  # D の弧長のうち吸収装置の範囲
    "bypass": [(SX, EXP_Y), (AX, EXP_Y), (AX, BYP_B), (BYP_X, BYP_B), (BYP_X, BYP_T), (AX, BYP_T), J_FG],   # 吸収装置のバイパスを通る D の道（1.7.0）
    # 吸収剤の層（入口側から）：D の弧長の範囲。層ごとの容量は CO2 の粒の数（時間を縮めた値）
    "absorber": {
        "rows": absorber_rows(_cD[2], CT, CB),
        "cap": ABS_CAP, "spread": [0.6, 0.3, 0.1],
        "fresh": "#ffffff", "used": ABS_USED_C,
    },
    # 供給路は 4 本：流量計（O2 は x=420、N2O は x=100）から合流管で混ざった新鮮ガスを、気化室とバイパスに分ける。
    # 粒の番号 k で選ぶ（偶数 O2・奇数 N2O、6 粒のうち 2 粒が気化室）。2026-11-04：O2 だけが気化室・N2O だけがバイパスに固定されていたのを直した
    "supply": gas_supply.supply_paths([(720, MAN_Y), (720, 230), J_FG]),
    "nodes": {"VP": VP, "JFG": J_FG, "SX": (SX, EXP_Y), "Y": (YX, YY), "LG": LG},
    "bellows": {"HXc": HXc, "BBOT": BBOT, "BTOP": BTOP, "BX0": BX0, "BX1": BX1, "HY0": HY0,
                "keyT": BELLOWS_KT, "keyS": BELLOWS_SC},
    "lung": {"hilum": HIL, "s0": LUNG_S0, "s1": LUNG_S1,
             "slots": lung_slots(LOBES, LOBE_T)},
    "exhale": {"tau": TAU, "tEnd": T_EXH},
}
if MANUAL:                                          # 用手換気：ベローズの代わりに呼吸バッグにためる（sim_bellows.js が見る）
    GEO["bag"] = {"pivot": (BG_P, SY), "slots": BAG_SLOTS, "keyT": BELLOWS_KT, "keyS": BAG_S}
    GEO["nodes"]["BAGM"] = (BG_P - 14, SY)
if len(sys.argv) > 3:
    json.dump(GEO, open(sys.argv[3], "w"), ensure_ascii=False)
add('<g id="particles"></g>')
C_FRESH, C_EXPG, C_DRV = "#2b2b2b", C_CO2_DOT, "#7a7a7a"   # 粒の色（新鮮／CO2 を含む／駆動ガス）

def _plate_top(t):
    """時刻 t の天板の上端（ベローズのアニメーションと同じキー）"""
    ks, vs = BELLOWS_KT, BELLOWS_SC
    for (t0, v0), (t1, v1) in zip(zip(ks, vs), zip(ks[1:], vs[1:])):
        if t0 <= t <= t1:
            v = v0 + (v1 - v0) * (t - t0) / (t1 - t0) if t1 > t0 else v1
            return BBOT - v * (BBOT - BTOP)
    return BTOP


def _along(pts, u):
    """折れ線 pts の上で、全長に対する割合 u の位置"""
    segs = list(zip(pts, pts[1:]))
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    d = u * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L or L == sum(lens):
            r = d / L if L else 0
            return a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r
        d -= L
    return pts[-1]


ND, TRIP, DT = 9, 0.45, 0.05            # 駆動ガスの粒の数＝ベローズから出入りする粒の数（体積の釣り合い）
OUTSIDE, PORT = (DRV_END, HY0 + 7), (HX1 - 3, HY0 + 7)
ts = [i * DT for i in range(int(CYC / DT) + 1)]
for i in (range(ND) if not MANUAL else ()):      # 用手換気では駆動ガスは動かない
    # 横と高さの位置を、互いに関係しない 2 つの数列で決めて、空間全体に散らす
    fx = HX0 + 9 + (HX1 - HX0 - 18) * ((i * 0.618034 + 0.1) % 1.0)
    ff = 0.10 + 0.80 * ((i * 0.754878 + 0.35) % 1.0)
    t_in = 0.05 + i * (TI - 0.55) / ND                                 # 入り始める時刻
    t_out = TI + 0.05 + i * (T_FULL - TI - 0.1 - TRIP) / max(1, ND - 1)  # 出始める時刻（ベローズが満杯になるまで）
    xs, ys, ops = [], [], []
    for t in ts:
        home = (fx, HY0 + 5 + ff * max(0.0, _plate_top(t) - HY0 - 10))
        if t < t_in or t >= t_out + TRIP:
            x, y, o = OUTSIDE[0], OUTSIDE[1], 0
        elif t < t_in + TRIP:
            x, y = _along([OUTSIDE, PORT, home], (t - t_in) / TRIP); o = 1
        elif t < t_out:
            x, y, o = home[0], home[1], 1
        else:
            x, y = _along([home, PORT, OUTSIDE], (t - t_out) / TRIP); o = 1
        xs.append(f"{x:.1f}"); ys.append(f"{y:.1f}"); ops.append(str(o))
    kt = ";".join(f"{t / CYC:.4f}" for t in ts)
    # 2026-11-05：駆動ガスの粒は四角（リフレクタ式のリフレクタガスと同じ「押すためのガス」の印。患者が吸うガスの丸と形で区別する）
    xs = [f"{float(v) - 3:.1f}" for v in xs]; ys = [f"{float(v) - 3:.1f}" for v in ys]
    add(f'<rect width="6" height="6" rx="0.8" fill="{C_DRV}" stroke="#fff" stroke-width="1" x="{OUTSIDE[0]-3}" y="{OUTSIDE[1]-3}" opacity="0">'
        f'<animate attributeName="x" values="{";".join(xs)}" keyTimes="{kt}" dur="{CYC}s" repeatCount="indefinite"/>'
        f'<animate attributeName="y" values="{";".join(ys)}" keyTimes="{kt}" dur="{CYC}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="{";".join(ops)}" keyTimes="{kt}" calcMode="discrete" dur="{CYC}s" repeatCount="indefinite"/>'
        '</rect>')


# ================= 字幕と進行バー =================
add('<g class="svgcap">')
CAP_Y = 830
add(f'<rect x="12" y="{CAP_Y-28}" width="{W-24}" height="44" rx="8" fill="#f4f1fb" stroke="#cbbfe8"/>')
_CAPS = ((("insp", "吸気", "呼吸バッグを手で押すと、ガスは切替弁から吸収装置と吸気弁を通って患者へ送られる"),
          ("exp", "呼気", "呼気と新鮮ガスが呼吸バッグへ戻ってふくらませる。いっぱいになって圧が上がると APL 弁から余剰ガス排出装置へ"))
         if MANUAL else
         (("insp", "吸気", "駆動ガス（O₂）がベローズを押し下げ、ガスは吸収装置と吸気弁を通って患者へ送られる"),
          ("exp", "呼気", "呼気と新鮮ガスがベローズを下から押し上げる。上まで上がると、余ったガスは余剰ガス排出装置へ")))
for ph, label_, msg in _CAPS:
    add(gate_open(ph))
    add(f'<rect x="24" y="{CAP_Y-20}" width="64" height="28" rx="6" fill="{K if ph == "insp" else EXP_ARROW}"/>')
    text(label_, 56, CAP_Y + 1, 18, "middle", 700, "#fff", halo=False)
    text(msg, 100, CAP_Y + 1, 17, halo=False)
    add('</g>')
BX, BW = 1150, 170
add(f'<rect x="{BX}" y="{CAP_Y-8}" width="{BW*TI/CYC:.1f}" height="10" fill="#444"/>')
add(f'<rect x="{BX + BW*TI/CYC:.1f}" y="{CAP_Y-8}" width="{BW*(1-TI/CYC):.1f}" height="10" fill="{EXP_ARROW}"/>')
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
text("蛇管・", 1202, 165, 18); text("Yピース", 1202, 189, 18)
text("二酸化炭素", 848, 335, 18); text("吸収装置", 848, 359, 18)
label("⑪", "呼気弁", EV_X, EXP_Y - 58, "left")
text("APL弁", APX + 10, SY - 14, 19, "middle")   # 2026-11-02：APL 弁の真上（管のすぐ上）へ。旧：label(…, SY - 46, "left") で左上に離れていた
text("呼吸バッグ", 734, SY + 46, 15, "middle")
text("切替弁", SX, SY + 50, 17, "middle")
text("余剰ガス排出装置", 848, SC_T - 7, 17)   # 2026-11-02：ためを APL 弁の管まで延ばしたので箱の上へ（APL 弁の管と余剰ガス弁の管の間）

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
