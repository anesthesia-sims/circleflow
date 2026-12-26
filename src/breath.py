# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""呼吸の決まり（図の生成スクリプトで共通）：受動的な呼気、肺胞の容量、呼吸バッグの 1 周期。
呼気の流量は呼気の始めに最大で、時定数 TAU で指数関数的に減り、T_EXH で吐き終える（残りは無視）"""
import math

from svg import CYC, TI

TAU = 1.2                  # 呼気の時定数（秒）。模式として I:E と図の大きさに合わせた値（実機の肺は 0.5〜1 秒程度）
T_EXH = (CYC - TI) - 0.3   # 吐き終わるまでの時間（秒）
LUNG_MIN = 6               # 肺胞に残る粒（機能的残気量の模式）
LUNG_S0, LUNG_S1 = 0.82, 1.0                         # 肺の輪郭の大きさ（機能的残気量のとき／吸気終末）


def exh_frac(dt):
    """呼気開始から dt 秒で吐き出した割合（0〜1）"""
    if dt <= 0:
        return 0.0
    if dt >= T_EXH:
        return 1.0
    return (1 - math.exp(-dt / TAU)) / (1 - math.exp(-T_EXH / TAU))


def ex_rate(dt, vt):
    """呼気開始から dt 秒での呼気の流量（粒/秒）。vt：1 回換気量（粒）"""
    if dt < 0 or dt >= T_EXH:
        return 0.0
    return vt * math.exp(-dt / TAU) / (TAU * (1 - math.exp(-T_EXH / TAU)))


def lung_vol(t, vt):
    """時刻 t（周期内）の肺胞の粒の数"""
    if t < TI:
        return LUNG_MIN + vt * t / TI
    return LUNG_MIN + vt * (1 - exh_frac(t - TI))


def lung_scale(t, vt):
    return LUNG_S0 + (LUNG_S1 - LUNG_S0) * (lung_vol(t, vt) - LUNG_MIN) / vt


def bag_keys(inflow, full, dt=0.001):
    """呼吸バッグの粒の数が周期的になったところの 1 周期：0.1 秒ごとの時刻と粒の数、呼気に満杯になる時刻（ならなければ None）。
    inflow(t)：入る量（粒/秒）。full を超える分は逃げる"""
    def cycle(n):
        out = []
        for k in range(int(CYC / dt) + 1):
            t = k * dt
            out.append((t, n))
            n = min(full, n + inflow(t) * dt)
        return out

    n0 = full - 6.0
    for _ in range(50):                               # 周期的になる始めの量を探す
        n0 = cycle(n0)[-1][1]
    bag = cycle(n0)
    keys = [round(k * 0.1, 1) for k in range(int(CYC / 0.1) + 1)]
    return keys, [bag[min(len(bag) - 1, int(round(t / dt)))][1] for t in keys], next((t for t, n in bag if t >= TI and n >= full), None)
