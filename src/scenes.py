# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""場面と言語の一覧。場面や言語を足すときは、まずここに 1 行足す。
ビルド（build.py・build_page.py）はこの一覧だけを見る。検査（tests/load.cjs）は build/scenes.json に書き出したものを読む"""
from dataclasses import dataclass

from palette import FONT_TW, FONT_ZH

# 公開する URL（GitHub Pages）。言語版どうしの印（hreflang）・canonical・共有用の画像に使う
SITE = "https://anesthesia-sims.github.io/circleflow/"


@dataclass(frozen=True)
class Scene:
    name: str       # ページの ?type= と、図・経路データのファイル名
    kind: str       # 方式。図は figure_<kind>.py、粒の動きは sim_<kind>.js
    flags: tuple    # 図の生成スクリプトに渡す指定：low（低流量）・short（新鮮ガス不足）・manual（用手換気）
    suffix: str     # 同じページに全部の図を置くので、SVG の中の id に付ける印


_KINDS = {"bellows": "b", "piston": "p", "reflector": "r", "blower": "w"}
_VARIANTS = [("", (), ""), ("Low", ("low",), "l"), ("Short", ("short",), "s"), ("Man", ("manual",), "m"), ("LowMan", ("low", "manual"), "lm")]
# 「不足」はボリュームリフレクタ式の人工呼吸だけ
SCENES = [Scene(kind + var, kind, flags, mark + suf) for kind, mark in _KINDS.items() for var, flags, suf in _VARIANTS
          if var != "Short" or kind == "reflector"]


@dataclass(frozen=True)
class Lang:
    dir: str            # 出力先のフォルダ（日本語はリポジトリの直下）
    html: str           # <html lang>
    hreflang: str       # 言語版どうしの印（検索エンジンが受け付ける言語-地域の形）
    og_locale: str
    link: tuple         # 見出しのリンクの表記と、狭い画面の短い表記（日本語版の見出しが 375 px に収まるよう 1 字に。2026-11-08）
    desc: str           # 検索結果の説明と、SNS でリンクを共有したときのプレビュー（2026-11-08 著者の依頼）
    img_alt: str        # 共有用の画像（docs/og-<言語>.png）の説明
    count_note: str     # 閲覧数を数えていることの一文
    notice: tuple = ()  # 日本語版で、ブラウザの言語がこの言語のときに出す案内（文、リンクの文字）
    font: str = ""      # ページの書体（空なら page.css のまま）


LANGS = {
    "ja": Lang(
        dir="", html="ja", hreflang="ja", og_locale="ja_JP", link=("日本語", "JA"),
        desc="麻酔器と呼吸回路の中のガスを、1 粒ずつ動く粒で見せる無料の教育用シミュレーター。ベローズ式・ピストン式・ブロワ（タービン）式・ボリュームリフレクタ式の 4 方式、17 場面。ブラウザで動きます。",
        img_alt="CircleFlow の画面：ベローズ式（上昇式）の麻酔器と呼吸回路の模式図。ガスの粒が管の中を動く",
        count_note="閲覧数を cookie を使わずに数えています（Cloudflare Web Analytics）。"),
    "en": Lang(
        dir="en/", html="en", hreflang="en", og_locale="en_US", link=("English", "EN"),
        desc="A free, in-browser educational simulator that shows gas flow in the anesthesia machine and breathing circuit as moving particles. Bellows, piston, blower (turbine) and volume reflector ventilators; 17 scenarios.",
        img_alt="CircleFlow screen: schematic of an anesthesia machine with an ascending bellows ventilator and the breathing circuit, with gas particles moving through the tubes",
        count_note=" Page views are counted without cookies (Cloudflare Web Analytics).",
        notice=("This page is also available in English.", "English version")),
    "zh": Lang(
        dir="zh/", html="zh-Hans", hreflang="zh-Hans", og_locale="zh_CN", link=("简体中文", "简"),
        desc="免费的教学用模拟器，用移动的粒子显示麻醉机和呼吸回路中的气体流动。风箱式、活塞式、鼓风机（涡轮）式和容量反射器式 4 种类型，共 17 个场景，在浏览器中运行。",
        img_alt="CircleFlow 画面：风箱式（上升式）麻醉机和呼吸回路的示意图，气体粒子在管道中移动",
        count_note="本页面使用 Cloudflare Web Analytics 统计浏览量，不使用 cookie。",
        notice=("本页面也有简体中文版。", "简体中文版"), font=FONT_ZH),
    "tw": Lang(
        dir="zh-tw/", html="zh-Hant-TW", hreflang="zh-TW", og_locale="zh_TW", link=("繁體中文", "繁"),
        desc="免費的教學用模擬器，用移動的粒子顯示麻醉機和呼吸迴路中的氣體流動。風箱式、活塞式、鼓風機（渦輪）式和容積反射器式 4 種類型，共 17 個情境，在瀏覽器中執行。",
        img_alt="CircleFlow 畫面：風箱式（上升式）麻醉機和呼吸迴路的示意圖，氣體粒子在管路中移動",
        count_note="本頁面使用 Cloudflare Web Analytics 統計瀏覽量，不使用 cookie。",
        notice=("本頁面也有繁體中文版。", "繁體中文版"), font=FONT_TW),
}
assert not any('"' in v.desc + v.img_alt for v in LANGS.values())   # HTML の属性にそのまま入れる
