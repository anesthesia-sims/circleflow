# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""全部の場面（scenes.py）の図と経路データを作り、言語ごとのページ（index.html・en/・zh/・zh-tw/）にまとめる。
使い方: ./build.sh（中身は python3 src/build.py）。必要なもの：Python 3（標準ライブラリだけ）

閲覧数の計測（Cloudflare Web Analytics、cookie なし）のトークンは、ページに載る公開の値。CIRCLEFLOW_CF_TOKEN= と空にして
実行すると計測なしで作る。リポジトリを複製して公開するときは、自分のトークンに替えるか空にする"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_page import build_page
from labels import unused
from scenes import LANGS, SCENES

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
CF_TOKEN = os.environ.get("CIRCLEFLOW_CF_TOKEN", "8feb87c0f7044d6abf2d925dc0ec7cc1")


def figure(lang, scene):
    """1 つの場面の図（SVG）と経路データ（JSON）を作って返す"""
    svg, geo = (BUILD / lang / f"{scene.name}.{ext}" for ext in ("svg", "json"))
    subprocess.run([sys.executable, ROOT / "src" / f"figure_{scene.kind}.py", svg, "color", geo,
                    *([] if lang == "ja" else [lang]), *scene.flags], check=True)
    return svg.read_text(encoding="utf-8"), geo.read_text(encoding="utf-8")


def main():
    for lang in LANGS:
        (BUILD / lang).mkdir(parents=True, exist_ok=True)
    (BUILD / "scenes.json").write_text(json.dumps([[s.name, s.kind] for s in SCENES]), encoding="utf-8")   # 検査が場面の一覧として読む
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 1))) as pool:
        made = {(lang, s.name): pool.submit(figure, lang, s) for lang in LANGS for s in SCENES}
        for lang, L in LANGS.items():
            figures = {s.name: made[lang, s.name].result() for s in SCENES}
            extra = unused(lang, (svg for svg, _ in figures.values()))
            assert not extra, f"labels_{lang}.py に、どの図にも出ない文字がある：{extra}"
            page = build_page(lang, figures, version, CF_TOKEN)
            out = ROOT / L.dir / "index.html"
            out.parent.mkdir(exist_ok=True)
            out.write_text(page, encoding="utf-8")
    print("・".join(L.dir + "index.html" for L in LANGS.values()) + " を作りました")


if __name__ == "__main__":
    main()
