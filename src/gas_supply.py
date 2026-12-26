# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""図の左半分：ガス供給機構と気化器（配管・ボンベ・流量計またはガスモジュール・亜酸化窒素遮断弁・酸素フラッシュ・気化器・共通ガス出口）。
座標は 4 つの方式で共通。方式ごとに違うもの（リフレクタ式の注入式気化器、制御部など）は figure_*.py に残す"""
import math

from palette import (B, B_TINT, FLOAT_C, FONT, GLASS, GLASS_SHADE, K, METAL, PIPE_NAME, by_mode)
from parts import FM_W_BOT, FM_W_TOP, check_valve
from svg import CYC, GAS_W, TI, add, dashed, literal, pipe, rect, text

PANEL_B = 740
MAN_Y = 120                       # 流量計の出口がつながる合流管
FM_T, FM_B = 150, 250             # 流量計のフロート管
CUT_Y = 320                       # 亜酸化窒素遮断弁
FLUSH_Y = 392                     # 酸素フラッシュの分岐
JOIN_Y = 452                      # 中央配管とボンベの合流
CHK_Y, REG_Y = 484, 524           # 逆止弁・減圧弁
CYL_T, CYL_B = 560, 646           # ボンベ
OUT_Y = 676                       # 配管端末器
GASES = [("N₂O", 100), ("Air", 260), ("O₂", 420)]
OX = 420
VAPS = (500, 580)                 # 気化器 2 台
FLUSH_X = 632
CGO_X = 650                       # 共通ガス出口


def frame():
    """左右の点線の枠と見出し"""
    add(f'<rect x="12" y="12" width="668" height="{PANEL_B-12}" rx="10" fill="none" stroke="{B}" stroke-width="1.8" stroke-dasharray="7 6"/>')
    add(f'<rect x="692" y="12" width="636" height="{PANEL_B-12}" rx="10" fill="none" stroke="{B}" stroke-width="1.8" stroke-dasharray="7 6"/>')
    text("supply", 28, 44, 22, weight=700, color=B)
    text("circuit", 708, 44, 22, weight=700, color=B)


def wall_and_cylinder(name, x, mode, meter_bottom):
    """1 つのガスの、配管端末器とボンベから流量計（またはガスモジュール）の下端 meter_bottom までと、合流管まで"""
    PIPE, CYL = by_mode(mode)["PIPE"], by_mode(mode)["CYL"]
    xp, xc = x - 30, x + 30
    pipe([(xp, OUT_Y), (xp, JOIN_Y)], inner=PIPE[name] if mode == "color" else "#fff")
    pipe([(xp, JOIN_Y), (xc, JOIN_Y)])
    pipe([(xc, CYL_T), (xc, JOIN_Y)])
    pipe([(x, JOIN_Y), (x, meter_bottom)])
    pipe([(x, FM_T), (x, MAN_Y)])
    # 配管端末器：識別色（2色版は色名）
    # 配管端末器（2026-11-02）：壁（斜線）に取り付けた金属の端末器。識別色の帯に色名、上に差し込んだホースの口金（金属）。
    # 口金と端末器の中の道は、配管の内腔と同じ色
    _lum = PIPE[name] if mode == "color" else "#fff"
    add(f'<line x1="{xp-30}" y1="{OUT_Y+34}" x2="{xp+30}" y2="{OUT_Y+34}" stroke="{K}" stroke-width="2"/>')
    for _k in range(7):
        add(f'<line x1="{xp-28+9*_k}" y1="{OUT_Y+40}" x2="{xp-22+9*_k}" y2="{OUT_Y+34}" stroke="{K}" stroke-width="1.2"/>')
    rect(xp - 22, OUT_Y + 2, 44, 32, fill=METAL, rx=4)
    add(f'<rect x="{xp-17}" y="{OUT_Y+8}" width="34" height="21" rx="3" fill="{PIPE[name]}" stroke="{K}" stroke-width="1.2"/>')
    tc = K if (mode == "2c" or name == "Air") else "#fff"
    text(PIPE_NAME[name], xp, OUT_Y + 25, 17, "middle", 700, tc, halo=False)
    rect(xp - 7, OUT_Y - 7, 14, 10, fill=METAL, rx=2, sw=1.4)                                      # ホースの口金
    add(f'<rect x="{xp-3.5}" y="{OUT_Y-8.2}" width="7" height="11.4" fill="{_lum}"/>')
    add(f'<line x1="{xp-7}" y1="{OUT_Y-2}" x2="{xp-3.5}" y2="{OUT_Y-2}" stroke="{K}" stroke-width="1.2"/>')
    add(f'<line x1="{xp+3.5}" y1="{OUT_Y-2}" x2="{xp+7}" y2="{OUT_Y-2}" stroke="{K}" stroke-width="1.2"/>')
    # ボンベ：塗色
    # ボンベ（2026-11-02）：肩の丸い鋼の円筒（塗色は充填ガスの識別色）。円筒に見えるよう、左に照り（白・半透明）、
    # 右に影（黒・半透明）の平らな線。上に金属の容器弁と、横に回すハンドル（使っていないので閉じている）
    _cw, _sh = 26, 16
    add(f'<path d="M {xc-_cw},{CYL_B-6} L {xc-_cw},{CYL_T+_sh} Q {xc-_cw},{CYL_T} {xc-9},{CYL_T} L {xc+9},{CYL_T} '
        f'Q {xc+_cw},{CYL_T} {xc+_cw},{CYL_T+_sh} L {xc+_cw},{CYL_B-6} Q {xc+_cw},{CYL_B} {xc+_cw-6},{CYL_B} '
        f'L {xc-_cw+6},{CYL_B} Q {xc-_cw},{CYL_B} {xc-_cw},{CYL_B-6} Z" fill="{CYL[name]}" stroke="{K}" stroke-width="2.2"/>')
    add(f'<line x1="{xc-20.5}" y1="{CYL_T+18}" x2="{xc-20.5}" y2="{CYL_B-9}" stroke="#fff" stroke-opacity="0.45" stroke-width="3" stroke-linecap="round"/>')
    add(f'<line x1="{xc+20.5}" y1="{CYL_T+18}" x2="{xc+20.5}" y2="{CYL_B-9}" stroke="#000" stroke-opacity="0.28" stroke-width="3" stroke-linecap="round"/>')
    add(f'<rect x="{xc-6}" y="{CYL_T-4}" width="12" height="5" fill="{METAL}" stroke="{K}" stroke-width="1.4"/>')       # 首
    rect(xc - 10, CYL_T - 14, 20, 11, fill=METAL, rx=2, sw=1.8)                                                       # 容器弁
    add(f'<line x1="{xc+10}" y1="{CYL_T-8.5}" x2="{xc+16}" y2="{CYL_T-8.5}" stroke="{K}" stroke-width="2"/>')
    add(f'<rect x="{xc+16}" y="{CYL_T-13}" width="4" height="9" rx="1" fill="{METAL}" stroke="{K}" stroke-width="1.4"/>')  # ハンドル
    literal(name, xc, CYL_T + 50, 18, "middle", 700, "#fff", halo=False)
    # 減圧弁・逆止弁
    # 減圧弁の断面（2026-11-02）：ボンベの高い圧のガスが下から弁座を通って低圧室へ入り、上へ出る。低圧室の右の壁は
    # ダイアフラム（青＝動く膜）で、反対側のばねと押し合い、低圧室の圧が設定値を超えると、てこで弁体（青）を弁座へ
    # 押しつけて閉じる。ボンベは使っていないので弁体は閉じた姿
    rect(xc - 17, REG_Y - 16, 34, 32, fill=METAL)
    add(f'<rect x="{xc-3}" y="{REG_Y+4}" width="6" height="13.2" fill="#fff"/>')        # 高圧の入口
    add(f'<rect x="{xc-10}" y="{REG_Y-8}" width="16" height="12" fill="#fff"/>')       # 低圧室
    add(f'<rect x="{xc-3}" y="{REG_Y-17.2}" width="6" height="9.4" fill="#fff"/>')      # 出口
    add(f'<rect x="{xc+8.5}" y="{REG_Y-8}" width="6.5" height="12" fill="#fff"/>')     # ばねの部屋
    add(f'<path d="M {xc+8.5},{REG_Y-2} l 1.6,-4 l 1.6,8 l 1.6,-8 l 1.6,8 l 0.1,-4" fill="none" stroke="{K}" stroke-width="1.1" stroke-linejoin="round"/>')
    add(f'<rect x="{xc+6}" y="{REG_Y-10}" width="2.5" height="16" fill="{B}" stroke="{K}" stroke-width="0.8"/>')   # ダイアフラム
    add(f'<line x1="{xc+6}" y1="{REG_Y-1}" x2="{xc+1}" y2="{REG_Y+1.5}" stroke="{K}" stroke-width="1.2"/>')          # てこ
    add(f'<rect x="{xc-5}" y="{REG_Y+1}" width="10" height="3" rx="0.8" fill="{B}" stroke="{K}" stroke-width="0.8"/>')  # 弁体
    check_valve(xc, CHK_Y)                                       # ボンベ側：使っていない（閉じた姿）
    check_valve(xp, CHK_Y, PIPE[name] if mode == "color" else "#fff", is_open=(name != "Air"))   # 中央配管側：流れている系統は開いた姿


def flowmeter(name, x, low_flow):
    """流量計（ベローズ式・ピストン式）"""
    # 流量計：フロート管と、下端（入口）のニードル弁・つまみ
    # ガラス管は上ほど太いテーパー管（太さが変わるので、フロートの高さが流量を表す）。
    # 素材がわかるよう薄い青で塗り、円筒に見えるよう左に白い照り、右に濃いめの青の影を平らな線で入れる。
    # 上端は金属の口金（灰）。目盛りは右側に付ける（2026-11-02）
    gt = FM_T + 8                                  # ガラスの上端（口金の下）
    def gx(yy, f):                                 # 高さ yy での管の中心からの距離 × f
        return f * (FM_W_BOT + (FM_W_TOP - FM_W_BOT) * (FM_B - yy) / (FM_B - gt))
    add(f'<path d="M {x-gx(FM_B,1):.1f},{FM_B} L {x-gx(gt,1):.1f},{gt} L {x+gx(gt,1):.1f},{gt} L {x+gx(FM_B,1):.1f},{FM_B} Z" '
        f'fill="{GLASS}" stroke="{K}" stroke-width="2.2" stroke-linejoin="round"/>')
    add(f'<line x1="{x-gx(gt+5,0.55):.1f}" y1="{gt+5}" x2="{x-gx(FM_B-5,0.55):.1f}" y2="{FM_B-5}" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
    add(f'<line x1="{x+gx(gt+3,0.72):.1f}" y1="{gt+3}" x2="{x+gx(FM_B-3,0.72):.1f}" y2="{FM_B-3}" stroke="{GLASS_SHADE}" stroke-width="3" stroke-linecap="round"/>')
    for k in range(1, 5):
        yy = gt + k * (FM_B - gt) / 5
        add(f'<line x1="{x+gx(yy,1)-6:.1f}" y1="{yy:.0f}" x2="{x+gx(yy,1):.1f}" y2="{yy:.0f}" stroke="{K}" stroke-width="1.5"/>')
    rect(x - 16, FM_T, 32, 9, fill=METAL, rx=2)
    fy = FM_B - 14 if name == "Air" else (FM_B - 24 if low_flow else FM_B - 46)     # Air は流していない（フロートが底）。低流量ではフロートが低い
    if name != "Air":
        add('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 1;0 0" dur="0.9s" repeatCount="indefinite"/>')
    # フロートはボビン形：上に溝を刻んだ縁（ガスが当たって回る）、下は細くなる円錐。目盛りは縁の上面で読む
    add(f'<path d="M {x-5.5},{fy+5} L {x+5.5},{fy+5} L {x+1.8},{fy+13} L {x-1.8},{fy+13} Z" fill="{FLOAT_C}" stroke="{K}" stroke-width="1.6" stroke-linejoin="round"/>')
    add(f'<rect x="{x-8}" y="{fy}" width="16" height="5.5" rx="1" fill="{FLOAT_C}" stroke="{K}" stroke-width="1.6"/>')
    for dx in (-4.5, 0, 4.5):
        add(f'<line x1="{x+dx-1.3}" y1="{fy+1}" x2="{x+dx+1.3}" y2="{fy+4.5}" stroke="{K}" stroke-width="1.2"/>')
    if name != "Air":
        add('</g>')
    # ニードル弁の断面（2026-11-02）：金属の本体を下から上へ通る道に、つまみの軸の先の先細りの針が横から入り、
    # 道の細いところ（のど）のすき間を変えて流量を決める。流している O2・N2O は針を少し引いた姿、Air は奥まで入れて閉じた姿
    _my = FM_B + 10
    rect(x - 12, FM_B, 24, 20, fill=METAL, rx=3)
    add(f'<rect x="{x-3.5}" y="{FM_B-1.2}" width="7" height="22.4" fill="#fff"/>')
    add(f'<path d="M {x-3.5},{_my-4} L {x-1.8},{_my} L {x-3.5},{_my+4} Z" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # のど（弁座）
    _tip = x - 1.8 if name == "Air" else x + 1.5
    add(f'<path d="M {x+20},{_my-2} L {x+5},{_my-2} L {_tip},{_my} L {x+5},{_my+2} L {x+20},{_my+2} Z" fill="{METAL}" stroke="{K}" stroke-width="1" stroke-linejoin="round"/>')
    add(f'<circle cx="{x+27}" cy="{_my}" r="8" fill="{METAL}" stroke="{K}" stroke-width="2.2"/>')                  # つまみ
    for _a in range(0, 360, 45):
        _r = math.radians(_a)
        add(f'<line x1="{x+27+5*math.cos(_r):.1f}" y1="{_my+5*math.sin(_r):.1f}" x2="{x+27+7.8*math.cos(_r):.1f}" y2="{_my+7.8*math.sin(_r):.1f}" stroke="{K}" stroke-width="1"/>')
    literal(name, x - 22, FM_T + 24, 18, "end", 700)
    if name == "Air":
        text("gasOff", x - 22, FM_T + 48, 15, "end", 700, color="#666")


def gas_module(name, x, pulsed):
    """電子制御のガスモジュール（リフレクタ式・ブロワ式）。金属の箱の中に、下から：比例弁（コイルが鉄心＝弁体（青）を引き上げ、ノズルとの
    すき間で流量を決める）、流量センサ（通路を絞るオリフィスの前後の圧の差を膜（青）で測る）。温度・供給圧のセンサは省く。
    Air は使っていないので弁は閉じた姿。pulsed：新鮮ガスを主に吸気中に流す（リフレクタ式の人工呼吸）。それ以外は一定の開き"""
    rect(x - 28, FM_T, 56, FM_B - FM_T, fill=METAL, rx=4)
    add(f'<rect x="{x-3.5}" y="{FM_T-1.2}" width="7" height="{FM_B-FM_T+2.4}" fill="#fff"/>')              # 通路
    vy = FM_B - 24                                                                                     # 比例弁のノズル（弁座）の高さ
    add(f'<rect x="{x-9}" y="{vy-28}" width="18" height="26" fill="#fff"/>')                             # 弁の部屋
    add(f'<path d="M {x-3.5},{vy+4} L {x-1.6},{vy} L {x-3.5},{vy-4} Z" fill="{METAL}" stroke="{K}" stroke-width="1"/>')   # ノズル
    add(f'<path d="M {x+3.5},{vy+4} L {x+1.6},{vy} L {x+3.5},{vy-4} Z" fill="{METAL}" stroke="{K}" stroke-width="1"/>')
    for _sx in (x - 22, x + 13):                                                                       # コイル（左右）
        for _k in range(4):
            add(f'<rect x="{_sx}" y="{vy-27+5.6*_k:.1f}" width="9" height="4" fill="none" stroke="{K}" stroke-width="1"/>')
    _gk = f"0;{TI/CYC-0.012:.4f};{TI/CYC+0.018:.4f};0.985;1"
    if name == "Air":
        add('<g>')                                                                                     # 閉：弁体の先がノズルに入っている
    elif not pulsed:
        add('<g transform="translate(0 -5)">')                                                         # 用手換気：一定の開き
    else:                                                                                              # 人工呼吸：吸気中に大きく開く（新鮮ガスを主に吸気中に）
        add(f'<g><animateTransform attributeName="transform" type="translate" values="0 -8;0 -8;0 -3;0 -3;0 -8" keyTimes="{_gk}" dur="{CYC}s" repeatCount="indefinite"/>')
    add(f'<path d="M {x-4},{vy-24} L {x+4},{vy-24} L {x+4},{vy-7} L {x},{vy+0.5} L {x-4},{vy-7} Z" fill="{B}" stroke="{K}" stroke-width="1.2" stroke-linejoin="round"/>')   # 弁体（先細り）
    add('</g>')
    oy = FM_T + 30                                                                                     # 流量センサ：オリフィスと圧の差を測る膜
    for _sx in (x - 3.5, x + 1.5):
        add(f'<rect x="{_sx}" y="{oy-1.5}" width="2" height="3" fill="{METAL}" stroke="{K}" stroke-width="0.8"/>')   # オリフィス板
    add(f'<rect x="{x+3.5}" y="{oy-10}" width="10" height="2.2" fill="#fff"/>')                        # 絞りの前後から圧を取り出す細い道
    add(f'<rect x="{x+3.5}" y="{oy+7.8}" width="10" height="2.2" fill="#fff"/>')
    add(f'<rect x="{x+13}" y="{oy-13}" width="12" height="26" fill="#fff" stroke="{K}" stroke-width="1"/>')   # センサの部屋
    add(f'<rect x="{x+13}" y="{oy-1.2}" width="12" height="2.4" fill="{B}"/>')                         # 膜（圧の差でたわむ）
    literal(name, x - 36, FM_T + 24, 18, "end", 700)
    if name == "Air":
        text("gasOff", x - 36, FM_T + 48, 15, "end", 700, color="#666")


def n2o_cutoff():
    """亜酸化窒素遮断弁（O2 の供給圧で開閉）"""
    NX = 100
    # 断面（2026-11-02）：N2O の道を横切るすべり弁（スプール、青＝動く部品）。O2 の圧が右の部屋からスプールを左へ押し、
    # ばねが縮んでスプールの穴が N2O の道にそろうと通す（今の姿）。O2 の圧がなくなると、ばねがスプールを右へ戻し、
    # 穴のない部分で道をふさぐ。粒の通り道（道の中心）は変えていない
    rect(NX - 18, CUT_Y - 17, 36, 34, fill=METAL)
    add(f'<rect x="{NX-3.5}" y="{CUT_Y-18.2}" width="7" height="36.4" fill="#fff"/>')       # N2O の道
    add(f'<rect x="{NX-16}" y="{CUT_Y-5}" width="30" height="10" fill="#fff"/>')           # スプールの穴（シリンダー）
    add(f'<rect x="{NX+11}" y="{CUT_Y}" width="3" height="12" fill="#fff"/>')               # O2 の部屋へ通じる道
    add(f'<rect x="{NX+11}" y="{CUT_Y+8}" width="7.2" height="4" fill="#fff"/>')
    add(f'<path d="M {NX-16},{CUT_Y} l 0.7,-3.5 l 0.8,7 l 0.8,-7 l 0.8,7 l 0.9,-3.5" fill="none" stroke="{K}" stroke-width="1"/>')   # ばね（縮んでいる）
    add(f'<rect x="{NX-12}" y="{CUT_Y-4}" width="23" height="8" rx="1" fill="{B}" stroke="{K}" stroke-width="1"/>')             # スプール
    add(f'<rect x="{NX-3.5}" y="{CUT_Y-4.6}" width="7" height="9.2" fill="#fff"/>')        # スプールの穴（N2O の道にそろっている）
    dashed([(OX, CUT_Y + 10), (NX + 18, CUT_Y + 10)])
    text("n2ocutSignal", 340, CUT_Y + 34, 16, "middle", color="#333")


def o2_flush(mode):
    """酸素フラッシュ"""
    PIPE = by_mode(mode)["PIPE"]
    pipe([(OX, FLUSH_Y), (FLUSH_X, FLUSH_Y), (FLUSH_X, MAN_Y + 5)])
    # 弁の本体（白い箱）の表面に、緑の押しボタン。誤って押さないよう灰色の囲い（ガード）で囲む。
    # 図のほかの部品と同じく、黒い輪郭線と平らな塗りだけで描く（陰影・グラデーションは使わない。2026-11-02）。
    # 緑は O2 の色。配管の緑（#1e9e4a）のままでは白い字が読みにくいので、同じ緑の濃い色にする
    FB_X = 520
    FB_GREEN = "#157a3a" if PIPE["O₂"] != "#ffffff" else "#ffffff"
    FB_TEXT = "#fff" if FB_GREEN != "#ffffff" else K
    rect(FB_X - 25, FLUSH_Y - 23, 50, 46, rx=7)
    add(f'<circle cx="{FB_X}" cy="{FLUSH_Y}" r="19" fill="{METAL}" stroke="{K}" stroke-width="2.2"/>')
    add(f'<circle cx="{FB_X}" cy="{FLUSH_Y}" r="14" fill="{FB_GREEN}" stroke="{K}" stroke-width="2.2"/>')
    add(f'<text x="{FB_X}" y="{FLUSH_Y + 4.5}" font-family="{FONT}" font-size="13" font-weight="700" fill="{FB_TEXT}" text-anchor="middle">O₂</text>')


VW, VT, VB = 70, MAN_Y + 26, MAN_Y + 96         # 気化器の幅と上下
PIN0, POUT0 = VAPS[0] - VW / 2 + 14, VAPS[0] + VW / 2 - 14       # 使用中の気化器の入口・出口ポート


def vaporizers(mode):
    """可変バイパス式の気化器 2 台とインターロック（ベローズ式・ピストン式・ブロワ式）。
    気化器は合流管に並べて取り付けるが、ガスが入るのはダイヤルを開けた 1 台だけ。
    使用中（左）：合流管のガスは入口ポートから気化器に入り、出口ポートから合流管へ戻る。
    停止中（右）：ポートは閉じていて、ガスは合流管をそのまま通り過ぎる。"""
    WICK = by_mode(mode)["WICK"]
    ON = VAPS[0]
    PIN, POUT = ON - VW / 2 + 14, ON + VW / 2 - 14
    pipe([(100, MAN_Y), (PIN, MAN_Y), (PIN, VT + 2)])
    pipe([(POUT, VT + 2), (POUT, MAN_Y), (CGO_X, MAN_Y)])


    for vx in VAPS:
        on = vx == ON
        x0, x1 = vx - VW / 2, vx + VW / 2
        pin, pout = x0 + 14, x1 - 14
        cy0, by, hw = VT + 26, VT + 13, (GAS_W - 5) / 2
        if not on:
            # 閉じたポート：合流管と気化器の間をふさいだ継ぎ手
            for px in (pin, pout):
                add(f'<rect x="{px-7}" y="{MAN_Y+6}" width="14" height="{VT-MAN_Y-4}" fill="{METAL}" stroke="{K}" stroke-width="1.6"/>')
                add(f'<line x1="{px-7}" y1="{(MAN_Y + 6 + VT + 2) / 2:.1f}" x2="{px+7}" y2="{(MAN_Y + 6 + VT + 2) / 2:.1f}" stroke="{K}" stroke-width="1.2"/>')
        add(f'<rect x="{x0}" y="{VT}" width="{VW}" height="{VB-VT}" rx="7" fill="{METAL}" stroke="{K}" stroke-width="2.2"/>')
        # 気化室（中はガス）と液体の麻酔薬
        add(f'<rect x="{x0+8}" y="{cy0}" width="{VW-16}" height="{VB-cy0-8}" rx="3" fill="#fff" stroke="{K}" stroke-width="1.2"/>')
        add(f'<path d="M {x0+8},{VB-26} q 6,-5 12,0 t 12,0 t 12,0 t 12,0 t 6,0 L {x1-8},{VB-8} L {x0+8},{VB-8} Z" fill="{B_TINT}" stroke="none"/>')
        # 灯心：気化室の壁ぞいに天井から液の中まで垂れる布（斜めの細線で布目）
        for wx in (x0 + 9, x1 - 12):
            add(f'<rect x="{wx}" y="{cy0+1}" width="3" height="{VB-cy0-10}" fill="{WICK}"/>')
            for k in range(int((VB - cy0 - 10) // 4)):
                add(f'<line x1="{wx}" y1="{cy0+4+4*k}" x2="{wx+3}" y2="{cy0+1+4*k}" stroke="#8a7a50" stroke-width="0.7"/>')
        add(f'<path d="M {x0+8},{VB-26} q 6,-5 12,0 t 12,0 t 12,0 t 12,0 t 6,0" fill="none" stroke="{B}" stroke-width="1.8"/>')
        if on:
            # 通路：本体の上面から入って、バイパス路（横の道）と気化室へ下りる道に分かれ、また合流して上面から出る
            for px in (pin, pout):
                add(f'<rect x="{px-hw}" y="{VT-1.2}" width="{2*hw}" height="{cy0-VT+1.8}" fill="#fff"/>')
            add(f'<rect x="{pin-hw}" y="{by-hw}" width="{pout-pin+2*hw}" height="{2*hw}" fill="#fff"/>')
        # 濃度ダイヤル（使用中は開、停止中は 0）
        add(f'<circle cx="{vx}" cy="{VB}" r="15" fill="{METAL}" stroke="{K}" stroke-width="2.2"/>')
        add(f'<circle cx="{vx}" cy="{VB}" r="10.5" fill="#fff" stroke="{K}" stroke-width="1.2"/>')
        for a in (0, 30, 60, 90, 120):
            r = math.radians(a)
            add(f'<line x1="{vx + 7.5*math.sin(r):.1f}" y1="{VB - 7.5*math.cos(r):.1f}" x2="{vx + 10.5*math.sin(r):.1f}" y2="{VB - 10.5*math.cos(r):.1f}" stroke="{K}" stroke-width="1.1"/>')
        pa = math.radians(60 if on else 0)
        add(f'<line x1="{vx}" y1="{VB}" x2="{vx + 9*math.sin(pa):.1f}" y2="{VB - 9*math.cos(pa):.1f}" stroke="{K}" stroke-width="2.4" stroke-linecap="round"/>')
        add(f'<circle cx="{vx}" cy="{VB}" r="2" fill="{K}"/>')
        if on:
            text("vapOn", vx, MAN_Y - 16, 15, "middle", 700)
        else:
            text("vapOff", vx, MAN_Y - 16, 15, "middle", 700, color="#555")
    # インターロック：2 台のダイヤルの間の棒（青＝動く部品）。使用中のダイヤルを回すと棒が押し出され、
    # 停止中のダイヤルの縁の切り欠きに入って回らないようにする
    add(f'<rect x="{VAPS[0]+15}" y="{VB-3}" width="{VAPS[1]-VAPS[0]-26}" height="6" rx="1" fill="{B}" stroke="{K}" stroke-width="1.2"/>')
    text("interlock", sum(VAPS) / 2, VB + 34, 16, "middle", 700, B)


def common_gas_outlet():
    """共通ガス出口：金属の継ぎ手の断面（2026-11-02）。中を合流管のガスが通り、右の先細りの口に呼吸回路側の管をつなぐ"""
    rect(CGO_X, MAN_Y - 16, 14, 32, fill=METAL, rx=2)
    add(f'<path d="M {CGO_X+14},{MAN_Y-10} L {CGO_X+22},{MAN_Y-8} L {CGO_X+22},{MAN_Y+8} L {CGO_X+14},{MAN_Y+10} Z" fill="{METAL}" stroke="{K}" stroke-width="1.6" stroke-linejoin="round"/>')
    add(f'<rect x="{CGO_X-1.2}" y="{MAN_Y-3.5}" width="{24.4}" height="7" fill="#fff"/>')


def supply_path(gx, chamber, tail):
    """新鮮ガスの粒の道：x = gx の流量計から合流管へ、気化室（chamber）かバイパス路を通って共通ガス出口へ、続けて tail（回路の入口まで）"""
    by, cy = VT + 13, VT + 26 + 9
    seg = [(gx - 30, OUT_Y), (gx - 30, JOIN_Y), (gx, JOIN_Y), (gx, MAN_Y), (PIN0, MAN_Y), (PIN0, by)]
    seg += ([(PIN0, cy), (POUT0, cy), (POUT0, by)] if chamber else [(POUT0, by)])
    return seg + [(POUT0, MAN_Y), (CGO_X + 10, MAN_Y), *tail]


def supply_paths(tail):
    """供給路 4 本：流量計（O2 は x=420、N2O は x=100）から合流管で混ざった新鮮ガスを、気化室とバイパスに分ける。
    粒の番号 k で選ぶ（偶数 O2・奇数 N2O、6 粒のうち 2 粒が気化室）。2026-11-04：O2 だけが気化室・N2O だけがバイパスに固定されていたのを直した"""
    return [supply_path(420, True, tail), supply_path(100, False, tail), supply_path(420, False, tail), supply_path(100, True, tail)]
