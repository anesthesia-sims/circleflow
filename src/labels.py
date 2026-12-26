# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""図の中の文字を、キーで labels_<言語>.py の LABELS から引く。
4 言語のキーの過不足と日本語の残りは、読み込んだときに調べて止める。どの図にも出ない文字は unused() が見つける（build.py が呼ぶ）"""
import importlib
import re

from scenes import LANGS
from term_ids import TERM_IDS

TABLES = {lang: importlib.import_module("labels_" + lang).LABELS for lang in LANGS}
LAYOUT = {"size", "dx", "dy", "anchor"}                  # 文字といっしょに言語ごとに変えられる、大きさ・ずれ・揃え


def split(value):
    """表の値を（文字, 大きさと位置の上書き）にする"""
    return (value, {}) if isinstance(value, str) else (value["t"], {k: v for k, v in value.items() if k != "t"})


def check():
    keys = {k for k in TABLES["ja"] if isinstance(k, str)}
    for lang, table in TABLES.items():
        own = {k for k in table if isinstance(k, str)}
        assert own == keys, f"labels_{lang}.py のキーが labels_ja.py と違う：足りない {sorted(keys - own)}、余り {sorted(own - keys)}"
        lost = [k for k in table if not isinstance(k, str) and (k[0] not in "bprw" or k[1] not in keys)]
        assert not lost, f"labels_{lang}.py の、方式ごとの文字のキーが違う：{lost}"
        # 中国語版は漢字があっても日本語とは限らないので、かなだけを調べる
        foreign = {"ja": None, "en": r"[\u3040-\u9fff]"}.get(lang, r"[\u3040-\u30fa\u30fc-\u30ff]")
        for k, value in table.items():
            s, layout = split(value)
            assert layout.keys() <= LAYOUT, f"labels_{lang}.py の {k} に知らない項目：{sorted(layout.keys() - LAYOUT)}"
            assert not (foreign and re.search(foreign, s)), f"labels_{lang}.py に日本語が残っている：{k}"
    assert TERM_IDS.keys() <= keys, f"term_ids.py のキーが labels_ja.py にない：{sorted(TERM_IDS.keys() - keys)}"


check()


def escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")   # SVG（XML）の中に入れるので


def figure_label(lang, family, key):
    """(文字, 大きさと位置の上書き) を返す。方式ごとの文字があればそれを使い、w（ブロワ式）はピストン式の調整を引き継ぐ（1.6.0）"""
    table = TABLES[lang]
    assert key in table, f"labels_*.py にないキー：{key!r}"
    ways = [(family, key), *([("p", key)] if family == "w" else []), key]
    s, layout = split(next(table[k] for k in ways if k in table))
    return escape(s), layout


def unused(lang, svgs):
    """どの図にも出てこない文字のキー"""
    drawn = "".join(svgs)
    return [k for k, value in TABLES[lang].items() if (s := split(value)[0]) and f">{escape(s)}</text>" not in drawn]
