# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""図の右半分のうち、4 つの方式で同じ部品：回路内圧計、気管と肺胞、Y ピース、二酸化炭素吸収装置。
置く場所は方式ごとに少し違うので、座標は figure_*.py が渡す"""
import math

from breath import T_EXH, lung_scale
from palette import B, B_TINT2, GLASS, GLASS_SHADE, INSP_C, K, METAL, by_mode
from parts import alveoli_path, bronchus, collar
from svg import CYC, TI, add, literal, rect

ABS_ROWS, ABS_PITCH = 9, 12.6                       # 吸収剤の層の数と、層の高さ（px）


def pressure_gauge(gx, gy, p_keys):
    """回路内圧計。針は回路内圧（cmH2O）に合わせて回る。目盛は 0〜30 cmH2O を 240°（150°→390°）に割り当てる。p_keys：（時刻, 圧）の列"""
    def ang(pv):
        return 150 + 240 * pv / 30
    add(f'<circle cx="{gx}" cy="{gy}" r="20" fill="#fff" stroke="{K}" stroke-width="2.2"/>')
    for k in range(7):
        aa = math.radians(150 + k * 40)
        add(f'<line x1="{gx+14*math.cos(aa):.1f}" y1="{gy+14*math.sin(aa):.1f}" x2="{gx+19*math.cos(aa):.1f}" y2="{gy+19*math.sin(aa):.1f}" stroke="{K}" stroke-width="1.5"/>')
    add(f'<g><animateTransform attributeName="transform" type="rotate" '
        f'values="{";".join(f"{ang(pv):.1f} {gx} {gy}" for _, pv in p_keys)}" '
        f'keyTimes="{";".join(f"{tk/CYC:.4f}" for tk, _ in p_keys)}" calcMode="linear" dur="{CYC}s" repeatCount="indefinite"/>'
        f'<line x1="{gx}" y1="{gy}" x2="{gx+15}" y2="{gy}" stroke="{B}" stroke-width="3" stroke-linecap="round"/></g>')
    add(f'<circle cx="{gx}" cy="{gy}" r="3" fill="{K}"/>')
    for pv, lab in ((0, "0"), (15, "15"), (30, "30")):
        a = math.radians(ang(pv))
        literal(lab, gx + 10.5 * math.cos(a), gy + 10.5 * math.sin(a) + 3, 7.5, "middle", color="#333", halo=False)


def airway(yp, tr_x, hil, lobes, lobe, vt, mode):
    """気管（死腔）と肺胞。yp：Y ピースの患者側の口、tr_x：気管の縦の部分の x、hil：気管分岐部、lobes：左右の肺葉の中心 x、
    lobe：肺葉の（幅, 上, 下）、vt：1 回換気量（粒）。
    描画順：気管と気管支の外形（黒）→ 肺葉の輪郭（伸縮）→ 内腔（白）。内腔は肺葉の壁を越えて少し中まで伸ばし、
    気管支が肺胞の中へ開いて見えるようにする"""
    tissue, lobe_t = by_mode(mode)["LUNG_TISSUE"], lobe[1]
    tr = f"M {yp[0]},{yp[1]} L {tr_x},{yp[1]} L {tr_x},{hil[1]}"
    add(f'<path d="{tr}" fill="none" stroke="{K}" stroke-width="16" stroke-linecap="butt" stroke-linejoin="round"/>')
    for lx in lobes:
        x0, y0, x1, y1 = bronchus(lx, 0.0, 1.0, hil, lobe_t)
        add(f'<path d="M {x0},{y0} L {x1:.1f},{y1:.1f}" stroke="{K}" stroke-width="12" stroke-linecap="butt"/>')
    add(f'<circle cx="{hil[0]}" cy="{hil[1]}" r="8" fill="{K}"/>')
    # 肺葉：容量に合わせて気管分岐部を中心に伸縮
    lk = [0.0, TI] + [TI + k * 0.1 for k in range(1, int(T_EXH / 0.1) + 1)] + [CYC]
    add(f'<g transform="translate({hil[0]},{hil[1]})"><g><animateTransform attributeName="transform" type="scale" '
        f'values="{";".join(f"{lung_scale(t, vt):.4f}" for t in lk)}" keyTimes="{";".join(f"{t/CYC:.4f}" for t in lk)}" '
        f'calcMode="linear" dur="{CYC}s" repeatCount="indefinite"/><g transform="translate({-hil[0]},{-hil[1]})">')
    for lx in lobes:
        # 肺葉は肺胞の房：輪郭を小さな袋の並び（波形）にし、壁（肺胞壁と毛細血管）を薄い赤の帯で示す。
        # 中のガスの空間は白（管の内腔と同じ）。中に肺胞を薄い赤の輪で並べる。輪は粒の座席（GEO の lung.slots）
        # と同じ位置なので、粒は 1 つずつ肺胞の中に入って見える（2026-11-02）
        add(f'<path d="{alveoli_path(lx, 0, lobe)}" fill="{tissue}" stroke="{K}" stroke-width="2" stroke-linejoin="round"/>')
        add(f'<path d="{alveoli_path(lx, 3, lobe)}" fill="#fff"/>')
        for r in range(8):
            for dx in (-6, 6):
                add(f'<circle cx="{lx + dx}" cy="{lobe_t + 10 + 11.5 * r}" r="5.4" fill="none" stroke="{tissue}" stroke-width="1.5"/>')
    add('</g></g></g>')
    # 内腔
    add(f'<path d="{tr}" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="butt" stroke-linejoin="round"/>')
    add(f'<circle cx="{hil[0]}" cy="{hil[1]}" r="5" fill="#fff"/>')
    for lx in lobes:
        # 気管支の内腔（外形と同じ軸線上）：肺葉の壁の手前までは白、壁をまたぐ部分は肺葉の色
        # （壁の線を途切れさせて肺胞へ開いて見せる。肺葉が縮んでいるときも壁が途切れるよう、手前から奥までまたがせる）
        x0, y0, x1, y1 = bronchus(lx, 0.0, 0.62, hil, lobe_t)
        add(f'<path d="M {x0},{y0} L {x1:.1f},{y1:.1f}" stroke="#fff" stroke-width="6" stroke-linecap="butt"/>')
        x0, y0, x1, y1 = bronchus(lx, 0.62, 1.22, hil, lobe_t)
        add(f'<path d="M {x0:.1f},{y0:.1f} L {x1:.1f},{y1:.1f}" stroke="{B_TINT2}" stroke-width="6" stroke-linecap="butt"/>')


def lung_slots(lobes, lobe_t):
    """肺胞の粒の座席（airway() の薄い赤の輪と同じ位置）"""
    return [(lx + dx, lobe_t + 10 + 11.5 * r) for lx in lobes for r in range(8) for dx in (-6, 6)]


def y_piece(center, yi, ye, yp, ui, ue):
    """Y ピース：3 本の管を、外形→内腔の順に描いて継ぎ目なく合流させる。yi・ye・yp：吸気側・呼気側・患者側の口、ui・ue：枝の向き"""
    legs = [(yi, center), (ye, center), (center, yp)]
    for (ax, ay), (bx, by) in legs:
        add(f'<path d="M {ax:.1f},{ay:.1f} L {bx:.1f},{by:.1f}" stroke="{K}" stroke-width="20" stroke-linecap="butt"/>')
    add(f'<circle cx="{center[0]}" cy="{center[1]}" r="10" fill="{K}"/>')
    for (ax, ay), (bx, by) in legs:
        add(f'<path d="M {ax:.1f},{ay:.1f} L {bx:.1f},{by:.1f}" stroke="#fff" stroke-width="14" stroke-linecap="butt"/>')
    add(f'<circle cx="{center[0]}" cy="{center[1]}" r="7" fill="#fff"/>')
    for (cx, cy), (ux, uy) in [(yi, ui), (ye, ue), (yp, (-1, 0))]:
        collar(cx, cy, ux, uy)


def absorber(ax, ct, cb):
    """二酸化炭素吸収装置：下から入った呼気が吸収剤の層を上へ抜ける。
    容器は透明な樹脂：流量計のガラス管と同じ薄い青で「透けて中の吸収剤が見える」ことを示し、
    左の白い照りと右の青い影（平らな線）で円筒に見せる。上下は回路につながる金属の口金（2026-11-02）"""
    add(f'<rect x="{ax-40}" y="{ct}" width="80" height="{cb-ct}" rx="10" fill="{GLASS}" stroke="{K}" stroke-width="2.2"/>')
    add(f'<line x1="{ax-35.5}" y1="{ct+12}" x2="{ax-35.5}" y2="{cb-12}" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
    add(f'<line x1="{ax+35.5}" y1="{ct+12}" x2="{ax+35.5}" y2="{cb-12}" stroke="{GLASS_SHADE}" stroke-width="3" stroke-linecap="round"/>')
    top, bottom = ct + 14, cb - 14
    # 吸収剤の粒：9 層。層の番号はガスの入口（下）から 0, 1, …, 8。色はシミュレーターが
    # 吸収した CO2 の累計に合わせて塗り替える（未使用：白 → 使い切り：紫）。最初は全層が未使用
    for r in range(ABS_ROWS):
        yy = top + 7 + r * ABS_PITCH
        off = 0 if r % 2 == 0 else 6.5
        for c in range(5):
            xx = ax - 26 + off + c * 13
            if xx > ax + 30:
                continue
            add(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="5.6" fill="{INSP_C}" stroke="#555" stroke-width="1.1" data-absrow="{ABS_ROWS - 1 - r}"/>')
    # 吸収剤を上下から押さえる金属の穴あき板（黒い点が穴。ガスは穴を通り、粒は通さない）
    for yy in (top, bottom):
        add(f'<rect x="{ax-38}" y="{yy-2.5}" width="76" height="5" fill="{METAL}" stroke="{K}" stroke-width="1.2"/>')
        add(f'<line x1="{ax-35}" y1="{yy}" x2="{ax+35}" y2="{yy}" stroke="{K}" stroke-width="2" stroke-dasharray="2 3.8"/>')
    for yy in (ct - 5, cb - 7):
        rect(ax - 44, yy, 88, 12, fill=METAL, rx=3)


def absorber_rows(start, ct, cb):
    """吸収剤の層（入口側から）：吸収装置を通る管の弧長の範囲。start：吸収装置の下端 cb の弧長"""
    mid = [ct + 14 + 7 + r * ABS_PITCH for r in reversed(range(ABS_ROWS))]
    return [[start + (cb - (y + ABS_PITCH / 2)), start + (cb - (y - ABS_PITCH / 2))] for y in mid]
