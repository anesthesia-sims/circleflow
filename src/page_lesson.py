# SPDX-License-Identifier: MIT
"""授業用の操作。テーマ名と部品名は各言語の見どころと解説から取得する。"""
import json

_COPY = {
    "ja": dict(routes="吸収装置側へ入ったオレンジの粒（開始からの累計）｜バッグ経由 {bag} 個、バッグ手前で折り返し {turn} 個、呼気側から直接 {direct} 個。",
               topics="テーマ別に見る", parts="部品一覧", reset="この場面を最初から",
               compare="同じ時刻で比較", practice="観察課題", link="この場面のリンク",
               question="吸気の1秒後、新鮮ガスはどこへ向かいますか？ ピストン式の人工呼吸と用手換気を切り替え、デカップリング弁を見比べてください。",
               hint="弁の解説", count="今、吸気側の管にあるオレンジの粒は {n} 個です。",
               share="方式・換気・流量・呼吸内の時刻を共有します。交換履歴は含みません。", close="閉じる"),
    "en": dict(routes="Orange particles entering the path to the absorber since the start — via the bag {bag}, reversed before the bag {turn}, directly from the expiratory limb {direct}.",
               topics="Browse topics", parts="Parts", reset="Restart scene",
               compare="Compare at same time", practice="Exercise", link="Link to scene",
               question="One second into inspiration, where does the fresh gas go? Switch between mechanical and manual ventilation on the piston type and compare the decoupling valve.",
               hint="Explain the valve", count="Orange particles in the inspiratory limb now: {n}.",
               share="Share the type, ventilation, flow and time within the breath. Absorbent changes are excluded.", close="Close"),
    "zh": dict(routes="从开始到现在，进入通往吸收罐的管路的橙色粒子中，经储气囊 {bag} 个、在储气囊前折返 {turn} 个、从呼气支直接进入 {direct} 个。",
               topics="按主题查看", parts="部件列表", reset="重新开始此场景",
               compare="在同一时刻比较", practice="观察练习", link="场景链接",
               question="吸气开始 1 秒后，新鲜气体流向哪里？在活塞式中切换机械通气和手动通气，观察新鲜气体隔离阀。",
               hint="阀门说明", count="当前吸气支内有 {n} 个橙色粒子。",
               share="分享类型、通气方式、流量以及呼吸周期内的时刻。不含吸收剂更换记录。", close="关闭"),
    "tw": dict(routes="從開始到現在，進入通往吸收罐管路的橙色粒子中，經呼吸袋 {bag} 個、在呼吸袋前折返 {turn} 個、從吐氣支直接進入 {direct} 個。",
               topics="依主題查看", parts="零件清單", reset="重新開始此情境",
               compare="在同一時刻比較", practice="觀察練習", link="情境連結",
               question="吸氣開始 1 秒後，新鮮氣體流向何處？在活塞式中切換機械通氣與手動通氣，觀察新鮮氣體隔離閥。",
               hint="閥門說明", count="目前吸氣支內有 {n} 個橙色粒子。",
               share="分享類型、通氣方式、流量及呼吸週期內的時刻。不含吸收劑更換紀錄。", close="關閉"),
}


def lesson_js(lang):
    assert _COPY[lang].keys() == _COPY["ja"].keys()
    return "const LESSON = " + json.dumps(_COPY[lang], ensure_ascii=False) + ";\n"
