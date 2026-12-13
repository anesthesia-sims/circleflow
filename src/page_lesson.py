# SPDX-License-Identifier: MIT
"""授業用の操作。テーマ名と部品名は各言語の見どころと解説から取得する。"""
import json

_COPY = {
    "ja": dict(inspName="吸気中も循環",
               expOpen="この図で「吸気中も循環」を選ぶと、吸気中も呼気弁を開いて描きます。Yピースから呼気側へ戻る流れを表すためです。弁の開き具合は模式的に示しています。",
               sampleLink="15呼吸の比較を見る",
               inspCount="吸気中にYピースから呼気側へ進んだ粒（累計）",
               inspHelp="吸気中の循環流を約1.2 L/分とし、Yピースから呼気側を経て吸収装置へ戻す仮定です。切り替えると同じ時刻で一時停止します。",
               inspPhase="ブロワがバッグのガスを吸収装置を通して引き、新鮮ガスと合わせて送る。この設定では、吸気中も一部がYピースから呼気側を通って吸収装置に戻る。肺胞に入る量は1呼吸13粒のまま。",
               routes="吸収装置側へ入ったオレンジの粒（開始からの累計）｜バッグ経由 {bag} 個、バッグ手前で折り返し {turn} 個、呼気側から直接 {direct} 個。",
               topics="テーマ別に見る", parts="部品一覧", reset="この場面を最初から",
               compare="同じ時刻で比較", practice="観察課題", link="この場面のリンク",
               question="吸気の1秒後、新鮮ガスはどこへ向かいますか？ ピストン式の人工呼吸と用手換気を切り替え、デカップリング弁を見比べてください。",
               hint="弁の解説", count="今、吸気側の管にあるオレンジの粒は {n} 個です。",
               share="リンク先は同じ設定で、1呼吸目の同じ時刻から始まります。累計と吸収剤の交換履歴は引き継ぎません。", close="閉じる"),
    "en": dict(inspName="Circulate on inspiration",
               expOpen="With “Circulate on inspiration” enabled, this diagram shows the expiratory valve open during inspiration to illustrate return flow from the Y-piece into the expiratory limb. The opening is schematic.",
               sampleLink="Compare the first 15 breaths",
               inspCount="Particles diverted at the Y-piece during inspiration since the start",
               inspHelp="This option assumes about 1.2 L/min returns via the Y-piece and expiratory limb to the absorber during inspiration. Switching pauses at the same time.",
               inspPhase="The blower draws bag gas through the absorber and adds fresh gas downstream. Some flow returns from the Y-piece through the expiratory limb to the absorber. The alveoli still receive 13 particles per breath.",
               routes="Orange particles entering the path to the absorber since the start — via the bag {bag}, reversed before the bag {turn}, directly from the expiratory limb {direct}.",
               topics="Browse topics", parts="Parts", reset="Restart scene",
               compare="Compare at same time", practice="Exercise", link="Link to scene",
               question="One second into inspiration, where does the fresh gas go? Switch between mechanical and manual ventilation on the piston type and compare the decoupling valve.",
               hint="Explain the valve", count="Orange particles in the inspiratory limb now: {n}.",
               share="The link opens the same settings at this point in the first breath. It excludes running totals and absorbent changes.", close="Close"),
    "zh": dict(inspName="吸气时也循环",
               expOpen="选择“吸气时也循环”后，图中的呼气阀在吸气时也保持开启，表示部分气体从 Y 形接头返回呼气支。阀门开度仅为示意。",
               sampleLink="比较前15次呼吸",
               inspCount="吸气时从 Y 形接头转入呼气支的粒子累计数",
               inspHelp="假设吸气时约有 1.2 L/min 的气体经 Y 形接头和呼气支返回吸收罐。切换后在同一时刻暂停。",
               inspPhase="鼓风机经吸收罐抽取储气囊内的气体，与新鲜气体汇合。部分气体从 Y 形接头经呼气支返回吸收罐。每次呼吸仍有 13 个粒子进入肺泡。",
               routes="从开始到现在，进入通往吸收罐的管路的橙色粒子中，经储气囊 {bag} 个、在储气囊前折返 {turn} 个、从呼气支直接进入 {direct} 个。",
               topics="按主题查看", parts="部件列表", reset="重新开始此场景",
               compare="在同一时刻比较", practice="观察练习", link="场景链接",
               question="吸气开始 1 秒后，新鲜气体流向哪里？在活塞式中切换机械通气和手动通气，观察新鲜气体隔离阀。",
               hint="阀门说明", count="当前吸气支内有 {n} 个橙色粒子。",
               share="链接会以相同设置打开第 1 次呼吸的同一时刻，不保留累计值和吸收剂更换记录。", close="关闭"),
    "tw": dict(inspName="吸氣時也循環",
               expOpen="選取「吸氣時也循環」後，圖中的吐氣閥在吸氣時也保持開啟，表示部分氣體從 Y 形接頭返回吐氣支。閥門開度僅為示意。",
               sampleLink="比較前15次呼吸",
               inspCount="吸氣時從 Y 形接頭轉入吐氣支的粒子累計數",
               inspHelp="假設吸氣時約有 1.2 L/min 的氣體經 Y 形接頭和吐氣支返回吸收罐。切換後在同一時刻暫停。",
               inspPhase="鼓風機經吸收罐抽取呼吸袋內的氣體，與新鮮氣體匯合。部分氣體從 Y 形接頭經吐氣支返回吸收罐。每次呼吸仍有 13 個粒子進入肺泡。",
               routes="從開始到現在，進入通往吸收罐管路的橙色粒子中，經呼吸袋 {bag} 個、在呼吸袋前折返 {turn} 個、從吐氣支直接進入 {direct} 個。",
               topics="依主題查看", parts="零件清單", reset="重新開始此情境",
               compare="在同一時刻比較", practice="觀察練習", link="情境連結",
               question="吸氣開始 1 秒後，新鮮氣體流向何處？在活塞式中切換機械通氣與手動通氣，觀察新鮮氣體隔離閥。",
               hint="閥門說明", count="目前吸氣支內有 {n} 個橙色粒子。",
               share="連結會以相同設定開啟第 1 次呼吸的同一時刻，不保留累計值與吸收劑更換紀錄。", close="關閉"),
}


def lesson_js(lang):
    assert _COPY[lang].keys() == _COPY["ja"].keys()
    return "const LESSON = " + json.dumps(_COPY[lang], ensure_ascii=False) + ";\n"
