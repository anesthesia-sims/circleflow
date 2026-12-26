# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）。プログラムは MIT ライセンス、図と文章は CC BY 4.0
"""17 の場面の図と粒の動きを、1 つの操作ページ（HTML 1 枚）にまとめる。build.py から言語ごとに build_page() を呼ぶ。
初学者向けに、ページの表には図と操作だけを置き、説明は重ねて出す（2026-11-02）：部品の名前をクリックすると
その部品を拡大して解説、時刻のバーを押すとその場面の説明、「使い方」で画面の上を指が動いて操作を順に見せる。
長い説明は「くわしく」の中。初めて開いたときは「使い方」を自動で出す（?notour で出さない）。
?term=inspValve のように部品の名前（TERMS のキー）を付けて開くと、その部品の解説を開いた状態になる。
?type=（場面の名前）&t=秒 を付けて開くと、その時刻で止めた 1 コマになる（動画のコマ撮り用）。

ページの素材は src/page/：page.js（操作）・page.css（見た目）・top.html と bottom.html（図の前と後の HTML）・
terms.js（部品の解説）・text.js（画面の文）。HTML の文は {{キー}} で書き、page_<言語>.py の HTML から入れる。
部品の解説と画面の文は日本語が元で、ほかの言語は page_<言語>.py が上書きする。@@名前@@ はこのファイルが作る部分。"""
import importlib
import json
import re
from pathlib import Path

import mixing_panel
import outlet_panel
import reference_panel
import sampling_panel
from page_lesson import lesson_js
from scenes import LANGS, SCENES, SITE

SRC = Path(__file__).resolve().parent
KINDS = list(dict.fromkeys(s.kind for s in SCENES))
SCRIPTS = ["figures.js", "sim_common.js", "sim_view.js", *(f"sim_{k}.js" for k in KINDS)]   # この順に読み込む
DOI = "https://doi.org/10.5281/zenodo.24050136"
# Google Search Console の所有確認（URL プレフィックス https://anesthesia-sims.github.io/circleflow/。2026-11-08 著者が登録）
GOOGLE_SITE_VERIFICATION = "-b0bVPpqGcbmjM_StmZRZlDOkRZqSF2LKK9xgnGD628"
PANELS = (sampling_panel, outlet_panel, mixing_panel, reference_panel)          # 「くわしく」の中の資料。並びはページの順


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


def fill(text, **values):
    """@@名前@@ を置き換える。どれもちょうど 1 か所にあること"""
    for name, value in values.items():
        assert text.count(f"@@{name}@@") == 1, name
        text = text.replace(f"@@{name}@@", value)
    return text


def link(here, there):
    """言語版どうしのリンク。ファイルとして開いても移れるよう、ファイル名まで書く"""
    return ("../" if LANGS[here].dir else "") + LANGS[there].dir + "index.html"


def pack_figures(svgs):
    """17 枚の図を、重なりを除いた行の表と、図ごとの行の並び（[id の印, 始めの行, 行数, …]）にする。
    図の行は 9 割近くがほかの図と同じなので、ページの大きさが約 1/3 になる。元に戻すのは figures.js"""
    index, runs = {}, {}
    for scene in SCENES:
        at = []
        for line in svgs[scene.name].split("\n"):
            n = index.setdefault(line, len(index))
            if at and n == at[-2] + at[-1]:
                at[-1] += 1
            else:
                at += [n, 1]
        runs[scene.name] = [scene.suffix, *at]
    text = "\n".join(index)
    assert "</script" not in text and "<!--" not in text
    return (f'<script type="text/plain" id="figLines">{text}</script>\n'
            f'<script type="application/json" id="figRuns">{json.dumps(runs, separators=(",", ":"))}</script>')


def page_words(lang):
    """page_<言語>.py を読む。HTML の文と比較表のキーが日本語版と違えば（訳し忘れ・消し忘れ）止める"""
    words, ja = importlib.import_module("page_" + lang), importlib.import_module("page_ja")
    for name in ("HTML", "TYPE_TABLE"):
        ours, base = getattr(words, name), getattr(ja, name)
        assert ours.keys() == base.keys(), (f"page_{lang}.py の {name} のキーが page_ja.py と違う："
                                            f"足りない {sorted(base.keys() - ours.keys())}、余り {sorted(ours.keys() - base.keys())}")
    assert all(len(row) == 1 + len(KINDS) for row in words.TYPE_TABLE.values()), f"page_{lang}.py の TYPE_TABLE の列の数"
    # 中国語版は漢字があっても日本語とは限らないので、かなだけを調べる
    foreign = {"ja": None, "en": r"[\u3040-\u9fff]"}.get(lang, r"[\u3040-\u30fa\u30fc-\u30ff]")
    left = [k for k, v in (words.HTML | words.TYPE_TABLE).items() if foreign and re.search(foreign, "".join(v))]
    assert not left, f"page_{lang}.py に日本語が残っている：{left}"
    return words


def type_table(words):
    """「くわしく」の「方式の違い」の表"""
    head = ["", *(words.HTML[k] for k in KINDS)]
    rows = ["<tr>" + "".join(f"<{tag}>{cell}</{tag}>" for cell in row) + "</tr>"
            for tag, row in [("th", head), *(("td", row) for row in words.TYPE_TABLE.values())]]
    return "\n    ".join(rows)


def fill_words(words, *parts):
    """HTML の {{キー}} に文を入れる。HTML にじかに書いた文と、HTML で使っていないキーがあれば止める"""
    slot = r"\{\{(\w+)\}\}"
    used = set(re.findall(slot, "".join(parts)))
    assert used == words.HTML.keys(), f"HTML とキーが合わない：文がない {sorted(used - words.HTML.keys())}、使っていない {sorted(words.HTML.keys() - used)}"
    bare = re.findall(r"[\u3040-\u9fff]+", "".join(parts))
    assert not bare, f"HTML に文がじかに書いてある：{bare}"
    return [re.sub(slot, lambda m: words.HTML[m[1]], part) for part in parts]


def lang_links(lang):
    """見出しの横の、ほかの言語へのリンク。狭い画面では短い表記（2026-11-05）"""
    return " ".join(f'<a class="lang" href="{link(lang, k)}" hreflang="{v.hreflang}" lang="{v.html}">'
                    f'<span class="full">{v.link[0]}</span><span class="short">{v.link[1]}</span></a>' for k, v in LANGS.items() if k != lang)


def lang_notice(lang):
    """日本語版で、ブラウザの言語が日本語でないときだけ、中国語なら中国語版、それ以外は英語版を案内する（自動では移らない。閉じたら出さない）"""
    if lang != "ja":
        return ""
    return ('<div class="langnote chrome" id="langNote" hidden><span id="langNoteMsg"></span>'
             '<a id="langNoteA"></a><button id="langNoteX" aria-label="Close">✕</button></div>\n'
             '<script>(() => { const n = document.getElementById("langNote"); let off = false;'
             ' try { off = localStorage.getItem("circleflow-langnote-off") === "1"; } catch (e) {}'
             ' const ls = (navigator.languages || [navigator.language]).map(l => l || "");'
             ' const ja = ls.some(l => /^ja/i.test(l));'
             ' if (ja || off || /[?&]t=/.test(location.search)) return;'
             ' const L = { ' + ", ".join(f'{k}: {{ href: "{link(lang, k)}", msg: "{v.notice[0]}", a: "{v.notice[1]}", lang: "{v.html}" }}' for k, v in LANGS.items() if v.notice) + ' };'
             ' const first = ls.find(l => /^(zh|en)/i.test(l)) || "en";'
             ' const k = /^zh/i.test(first) ? ((/^zh-(tw|hk|mo|hant)/i.test(first) && L.tw) ? "tw" : (L.zh ? "zh" : "en")) : "en"; const c = L[k]; if (!c) return;'
             ' n.lang = c.lang; document.getElementById("langNoteMsg").textContent = c.msg;'
             ' const a = document.getElementById("langNoteA"); a.textContent = c.a; a.href = c.href; a.hreflang = c.lang; n.hidden = false;'
             ' document.getElementById("langNoteX").onclick = () => { n.hidden = true;'
             ' try { localStorage.setItem("circleflow-langnote-off", "1"); } catch (e) {} }; })();</script>\n')


def meta(lang, title, version):
    """検索エンジンと SNS 向けの印（2026-11-08 著者の依頼：英語圏・中華圏へ広めるための土台）。
    画像は docs/og-<言語>.png（1200×630 の 2 倍。ベローズ式の吸気 1.0 秒のコマで、図の枠全体）"""
    L, image = LANGS[lang], SITE + f"docs/og-{lang}.png"
    assert '"' not in title
    return (f'<meta name="description" content="{L.desc}">\n'
            f'<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">\n'
            f'<link rel="canonical" href="{SITE + L.dir}">\n'
            '<meta property="og:type" content="website">\n<meta property="og:site_name" content="CircleFlow">\n'
            f'<meta property="og:title" content="{title}">\n<meta property="og:description" content="{L.desc}">\n'
            f'<meta property="og:url" content="{SITE + L.dir}">\n<meta property="og:image" content="{image}">\n'
            '<meta property="og:image:width" content="2400">\n<meta property="og:image:height" content="1260">\n'
            f'<meta property="og:image:alt" content="{L.img_alt}">\n<meta property="og:locale" content="{L.og_locale}">\n'
            + "".join(f'<meta property="og:locale:alternate" content="{v.og_locale}">\n' for k, v in LANGS.items() if k != lang)
            + '<meta name="twitter:card" content="summary_large_image">\n'
            '<script type="application/ld+json">' + json.dumps(structured_data(lang, title, image, version), ensure_ascii=False) + "</script>\n"
            # 言語版どうしの印
            + "".join(f'<link rel="alternate" hreflang="{v.hreflang}" href="{SITE + v.dir}">\n' for _, v in sorted(LANGS.items()))
            + f'<link rel="alternate" hreflang="x-default" href="{SITE}">\n')


def structured_data(lang, title, image, version):
    """検索エンジン向けの構造化データ（schema.org。2026-11-08 著者の依頼「周知に役立つ対応」）：無料の教材であること・対象・著者・DOI・言語版の関係"""
    L = LANGS[lang]
    data = {
        "@context": "https://schema.org",
        "@type": ["LearningResource", "WebApplication"],
        "name": title, "description": L.desc, "url": SITE + L.dir, "image": image,
        "inLanguage": L.html, "isAccessibleForFree": True,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "learningResourceType": "Simulation", "applicationCategory": "EducationalApplication",
        "operatingSystem": "Any (web browser)", "softwareVersion": version,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "audience": [{"@type": "EducationalAudience", "audienceType": a} for a in
                     ("Medical students", "Anesthesiology residents", "Clinical engineers", "Nurse anesthetists", "Respiratory therapists")],
        "about": ["Anesthesia machine", "Breathing circuit (circle system)", "Anesthesia ventilator", "CO2 absorber"],
        "keywords": "anesthesia machine, breathing circuit, circle system, ventilator, bellows, piston, blower, volume reflector, medical education, simulation",
        "author": {"@type": "Person", "name": "Masaaki Asamoto", "alternateName": "朝元雅明",
                   "sameAs": ["https://orcid.org/0000-0002-0770-2860", "https://researchmap.jp/masaaki_asamoto"],
                   "affiliation": {"@type": "Organization", "name": "Department of Anesthesiology, Graduate School of Medicine, The University of Tokyo"}},
        "identifier": "https://doi.org/10.5281/zenodo.24050136",
        "sameAs": ["https://doi.org/10.5281/zenodo.24050136", "https://github.com/anesthesia-sims/circleflow"],
    }
    if lang != "ja":
        data["translationOfWork"] = {"@id": SITE}
    return data


# 埋め込み（2026-11-07 著者の依頼：東大麻酔科の WordPress に AnesSimulator と同じ形で入れる）：ほかのページの iframe の中にいるときは、
# CSS が当たる前に html に embedded を付ける（画面の高さから幅を決めるのをやめる。高さの通知は page.js）
EMBED = "<script>if (self !== top) document.documentElement.classList.add('embedded');</script>"


def version_check(lang, version):
    """新しい版の確認（2026-11-05 著者の依頼）：GitHub Pages は HTML を 10 分キャッシュしてよいと指示するので、開いたときに VERSION を
    キャッシュを使わずに取り、ページに埋めた版と違えば 1 回だけ再読み込みする。ファイルとして開いたとき・通信できないときは何もしない。
    開いて 3 秒以上たっていたら（操作を始めている）再読み込みしない。同じ版への再読み込みは 1 回だけ（公開直後に VERSION だけ先に新しくなる
    ことがあるため）"""
    return ("<script>(() => { if (location.protocol !== 'http:' && location.protocol !== 'https:') return; const V = '" + version + "';\n"
            "  fetch(new URL('" + ("../VERSION" if LANGS[lang].dir else "VERSION") + "', location.href), { cache: 'no-store' }).then(r => r.ok ? r.text() : '').then(v => {\n"
            "    v = v.trim(); if (!v || v === V || performance.now() > 3000) return;\n"
            "    let done = ''; try { done = sessionStorage.getItem('circleflow-reloaded'); } catch (e) {}\n"
            "    if (done === v) return; try { sessionStorage.setItem('circleflow-reloaded', v); } catch (e) {}\n"
            "    location.reload();\n"
            "  }).catch(() => {}); })();</script>")


def page_views(token):
    """閲覧数の計測（2026-11-08 著者の依頼）：Cloudflare Web Analytics（cookie を使わず、個人を特定する情報を集めない）。
    token は Cloudflare の管理画面で anesthesia-sims.github.io を足したときに出るサイトのトークン（ページに載る公開の値）。
    空なら計測の script もページ下の一文も出さない。数えないとき：ファイルとして開いたとき、手元の確認（localhost・127.0.0.1）、
    コマ撮り（?t=）、自動操作のブラウザ（navigator.webdriver。ヘッドレス Chrome での画像撮りなど）"""
    if not token:
        return ""
    assert re.fullmatch(r"[0-9a-f]{32}", token), "計測のトークンは 32 桁の 16 進数"
    return ("<script>(() => { const l = location;"
             " if (!/^https?:$/.test(l.protocol) || /^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(l.hostname)"
             " || /[?&]t=/.test(l.search) || navigator.webdriver) return;"
             " const s = document.createElement('script'); s.defer = true; s.src = 'https://static.cloudflareinsights.com/beacon.min.js';"
             " s.setAttribute('data-cf-beacon', '{\"token\": \"" + token + "\", \"spa\": false}');"
             " document.head.appendChild(s); })();</script>\n")


def panels(lang, geos):
    """「くわしく」の中の資料：HTML・JavaScript・CSS"""
    made = {m: m.panel(lang, geos) for m in PANELS}
    return ("".join(made[m][0] for m in PANELS), "".join(made[m][1] for m in (reference_panel, mixing_panel, outlet_panel)),
            "".join(m.CSS for m in (reference_panel, mixing_panel, outlet_panel, sampling_panel)))


def build_page(lang, figures, version, token=""):
    """1 つの言語のページを作って返す。figures：場面の名前 → (SVG, 経路データの JSON)"""
    L = LANGS[lang]
    geos = {s.name: json.loads(figures[s.name][1]) for s in SCENES}
    figs = "\n".join(f'<div class="fig" id="fig-{s.name}"{"" if s is SCENES[0] else " hidden"}></div>' for s in SCENES)   # 中身は page.js の mount が作る
    data = pack_figures({k: svg for k, (svg, _) in figures.items()})
    geo_js = "window.SCENE_GEO = {" + ",\n".join(f'"{s.name}": {figures[s.name][1]}' for s in SCENES) + "};"

    words = page_words(lang)
    top, bottom = fill_words(words, "\n" + read("page/top.html"), "\n" + read("page/bottom.html"))
    text_js, sim_text_js = "\n" + read("page/terms.js"), ""
    if lang == "ja":
        text_js += "\n" + read("page/text.js")
    else:
        sim_text_js = words.sim_text_js()
        text_js += words.terms_js() + words.l_js()
    panel_html, panel_js, panel_css = panels(lang, geos)
    top = fill(top, LANGNOTE=lang_notice(lang), LANG=lang_links(lang))
    bottom = fill(bottom, TYPETABLE=type_table(words), REFERENCE=panel_html, COUNTNOTE=L.count_note if token else "", VERSION=version)
    css = "\n" + read("page/page.css") + panel_css + (f"\nbody {{ font-family:{L.font}; }}\n" if L.font else "")
    sims = "".join(f"<script>\n{read(name)}\n</script>\n" for name in SCRIPTS)
    return f"""<!doctype html>
<html lang="{L.html}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{words.TITLE}</title>
{meta(lang, words.TITLE, version)}
{EMBED}
{version_check(lang, version)}
{page_views(token)}<style>{css}</style></head>{top}{figs}{bottom}
{data}
<script>{geo_js}{sim_text_js}</script>
{sims}<script>
{text_js}{lesson_js(lang)}{panel_js}
{read("page/page.js")}
</script>
</body></html>"""
