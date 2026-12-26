# SPDX-License-Identifier: MIT
# CircleFlow © 2026 Masaaki Asamoto（朝元雅明）
"""操作ページの英語版の文（2026-11-02）。build_page.py に --lang en を付けると使う。
- HTML：HTML と TYPE_TABLE。キーは page_ja.py と同じ（過不足があるとビルドが止まる）。値には <b> などの印を入れてよい
- 部品の解説：日本語版の TERMS（拡大する範囲 rect を含む）に、名前・解説だけを上書きする
- 図の中の文字は labels_en.py（部品の識別には翻訳前の term_ids.py を使う）"""
import json

LANG = "en"
TITLE = "CircleFlow: Gas Flow in the Anesthesia Machine and Breathing Circuit"

HTML = {
    # 見出しとボタン
    "subtitle": "Gas flow in the anesthesia machine and breathing circuit",
    "helpLabel": "How to use",
    "help": '<span class="full">How to use</span><span class="short">Guide</span>',
    "highlights": "Highlights",
    "more": '<span class="full">Learn more</span><span class="short">More</span>',
    "fullScreen": "Full screen",
    # 方式・換気・新鮮ガス
    "type": "Type",
    "ventilation": "Ventilation",
    "freshGas": "Fresh gas",
    "bellows": "Bellows (ascending)",
    "bellowsShort": "Bellows",
    "piston": "Piston",
    "reflector": "Volume reflector",
    "reflectorShort": "Reflector",
    "blower": "Blower (turbine)",
    "blowerShort": "Blower",
    "ventAuto": "Ventilator",
    "ventManual": "Manual (bag)",
    "flowHigh": "High",
    "flowLow": "Low flow",
    "flowShort": "Too low",
    # 図の表示範囲（狭い画面）
    "rangeAll": "All",
    "rangeSupply": "Gas supply",
    "rangeCircuit": "Circuit",
    "rotateHint": "Turn your phone sideways for a larger figure. Pinch to zoom and drag to move the figure.",
    "rotateHintClose": "Close",
    # 粒の追跡と、部品の解説の札
    "following": "Following",
    "stopFollowing": "Stop following",
    "close": "Close",
    "partPrev": "‹ Prev",
    "partNext": "Next ›",
    # 時刻・速さ・吸収剤
    "pause": "Pause",
    "time": "Time",
    "timeZero": "0.0 s",
    "speed": "Speed",
    "absorbent": "Absorbent",
    "absorbentUsed": "Absorbent used",
    "firstBreath": "Breath 1",
    "replace": "Replace",
    # ページの下
    "credit": 'CircleFlow © 2026 Masaaki Asamoto. Code: <a href="https://opensource.org/license/mit" rel="license">MIT</a>; figures and text: <a href="https://creativecommons.org/licenses/by/4.0/deed.en" rel="license">CC BY 4.0</a>. Source code: <a href="https://github.com/anesthesia-sims/circleflow">GitHub (anesthesia-sims/circleflow)</a>. Version @@VERSION@@',
    "disclaimer": "An educational schematic, not for clinical decisions or for operating or checking equipment. Not affiliated with any manufacturer. Gas color codes follow Japanese standards.",
    "thanks": "Acknowledgments: We thank Dr. Go Hirabayashi (Department of Anesthesiology, Teikyo University School of Medicine Hospital Mizonokuchi) for advice on the breathing circuit and ventilator types. Any errors are the author&rsquo;s own.",
    "report": 'If you notice a mistake, please report it on <a href="https://github.com/anesthesia-sims/circleflow/issues/new">GitHub Issues</a> or by email (<a href="mailto:masaaki.asamoto@gmail.com?subject=CircleFlow">masaaki.asamoto@gmail.com</a>).',
    # 「くわしく」
    "moreLabel": "Learn more",
    "classesHead": "Types of anesthesia ventilator",
    "classes": "Anesthesia ventilators are classified by where the patient's gas is stored and by what pushes it. A <b>bellows</b> ventilator stores the gas in a bellows inside a rigid housing and pushes it with a drive gas (O₂ or air); the drive gas has its own circuit separate from the patient's, so it is a double-circuit design. Bellows are ascending or descending according to the direction they move during expiration; a descending bellows keeps moving even when the circuit is disconnected, so nearly all current machines use an ascending bellows. A <b>piston</b> ventilator moves a piston in a cylinder with a motor; there is no drive gas circuit (single circuit) and the reservoir bag stores the gas. A <b>blower (turbine)</b> ventilator spins a small fan at high speed inside the circuit to create flow and pressure; it is also single-circuit with the reservoir bag as the store, and it has no part that pushes stored gas out and no need to refill like a piston (Dräger Perseus and Zeus, for example). A <b>volume reflector</b> ventilator stores the gas in a long tube (the reflector) and pushes it out with a flow of reflector gas (O₂); it has no moving parts. This page covers all four of them.",
    "typesHead": "How the types differ",
    "designHead": "Design philosophy",
    "design": "The ascending bellows delivers a smaller breath if it does not rise fully, but in exchange it has no mechanism that actively draws gas in: the ventilator itself cannot make the patient&rsquo;s airway pressure negative, and a disconnection or a large leak keeps the bellows from rising, so the problem is easy to notice. A design that puts safety first. The piston design can create negative pressure because it draws gas in; it compensates with fresh gas decoupling and valves, and in return achieves accurate tidal volumes and many ventilation modes. The volume reflector design pushes gas with a flow of O₂ instead of a piston, keeping the pushing gas and the patient&rsquo;s gas side by side, almost unmixed, inside a long tube. Nothing draws gas in, so negative pressure is unlikely, and there are no moving parts. The blower type creates the flow and pressure with a small fan placed inside the circuit. It needs no part to push stored gas out and no refilling stroke like a piston, and because it is a pressure generator it suits pressure support and synchronization with spontaneous breathing.",
    "manualHead": "Manual ventilation",
    "manual": "The patient is ventilated by squeezing the reservoir bag instead of using the ventilator. With the bellows type, the switch is turned to Bag, and the L-shaped channel of the plug connects the expiratory junction to the APL valve and bag (the bellows is taken out of the circuit and stops). The piston machine has no such switch: the piston stops and you squeeze the bag that is always in the circuit. In both, during inspiration the squeezed gas passes through the absorber, loses its CO₂, joins the fresh gas and goes through the inspiratory valve to the patient (through the fresh gas decoupling valve on the piston machine). During expiration, exhaled and fresh gas refill the bag; once it is full and the circuit pressure exceeds the APL setting, excess gas leaves through the APL valve to the scavenging system. With the volume reflector, the switch opens to connect the bag at the far end of the reflector, and the reflector gas is stopped: the squeezed gas passes through the reflector and the absorber to the patient, and exhaled gas returns through the reflector to the bag. Once the bag is full and the pressure exceeds the setting, excess gas leaves through the PEEP/APL valve (acting as the APL valve) to the scavenging system. In this model the blower turns slowly during manual ventilation. Squeezing the reservoir bag delivers gas. The gas passes through the absorber and the blower to the patient, exhaled gas returns to the bag, and the excess leaves through the APL valve.",
    "uptakeHead": "When fresh gas runs short (volume reflector)",
    "uptake": "In the Too low scene, uptake is four particles per breath and fresh gas supplies three. Watch the gray boundary advance toward the patient as reflector oxygen (gray squares) reaches the alveoli. For illustration, this model delivers two thirds of fresh gas during inspiration and one third during expiration in mechanical ventilation. The boundary has already advanced at the start. The timing is illustrative. Uptake is zero in the other scenes.",
    "lowGasHead": "When the circuit runs short of gas (disconnection, leak, too little fresh gas)",
    "lowGas": "Each type shows it differently. On the <b>bellows (ascending)</b> type the bellows no longer rises fully, and if it does not rise the next breath cannot be delivered. After a disconnection or with a leak, watch the bellows and, if needed, refill the circuit with the O₂ flush during expiration (pressing it during inspiration puts the pressure on the lungs). On the <b>piston</b> and <b>blower</b> types the reservoir bag, which moves even during ventilation, collapses flat. If the circuit goes further negative, both open their auxiliary air valve and room air enters the circuit, diluting the anesthetic. On the <b>volume reflector</b> type, the Too low scene models uptake exceeding the fresh gas supply. It does not simulate a leak or disconnection or predict tidal volume under those conditions.",
    "colorHead": "Color change of the CO₂ absorbent",
    "color": "Exhaled gas enters the absorber from below, so the absorbent is used from the inlet (bottom), and the purple band moves toward the outlet (top). A change that takes hours or more in reality is compressed into minutes here.",
    "colorHigh": "With Fresh gas: High, the fresh gas flow is close to the minute ventilation. With the bellows type, the exhaled CO₂ leaves as excess gas before reaching the absorber, so in this figure the absorbent is hardly used. With the piston, exhaled gas first collects in the bag and the piston draws it through the absorber, so the absorbent is used up in about 35 breaths, after which a little CO₂ returns to the inspiratory side. During mechanical ventilation with the blower, the next inspiration draws gas from both the bag and the tubing leading to it. At high flow more orange particles reverse in that tubing before reaching the bag. With the default settings the absorbent lasts 22 breaths at high flow and 21 at low flow. In both cases, 13 particles enter the alveoli per breath. Tube capacity affects the rate of absorbent use. The default model omits inspiratory circulation. Select “Circulate on inspiration” to add a return flow from the Y-piece.",
    "colorLow": "With Fresh gas: Low flow, the fresh gas is cut to one quarter. Almost all exhaled gas passes through the absorber and is breathed again, so the absorbent is used up faster (about 20–25 breaths). Once it is exhausted, orange particles return to the patient through the inspiratory limb and inspired CO₂ rises (the capnogram baseline no longer returns to zero).",
    "colorReflector": "With the volume reflector, exhaled and fresh gas enter the reflector and are pushed out on the next breath in reverse order. In the High scene what is pushed out is the fresh gas that entered after the exhaled gas, and the exhaled CO₂ leaves from the far end of the reflector through the PEEP/APL valve, so the absorbent color does not change. In the Low flow scene the reflector pushes out more, and the absorbent is used up in about 23 breaths.",
    "colorLimits": "The difference in breaths between the types is not a comparison of real machines. The indicator color can fade back to white after the absorbent rests, so decide when to replace it from inspired CO₂ as well as the color.",
    "swapAbsorbent": "Machines of every type can have a way to change the absorbent without stopping ventilation. On some bellows (ascending) machines (GE, Mindray) and on the Flow-i volume reflector machine, the circuit switches to a bypass around the absorber while the absorber is removed. On Dräger piston and blower machines, valves in the absorber mount (the CLIC adapter) close and the gas goes round the circuit without passing through the absorbent. With any of these, exhaled CO₂ is not removed while the gas skips the absorbent, and gas containing CO₂ reaches the patient (the bypass valve is drawn closed on the bellows figure).",
    "schematic": "This is a schematic. The shape and position of parts and the valve arrangement vary between machines (the piston machine is modeled on the Dräger Fabius layout, the blower machine on the Dräger Perseus, and the volume reflector machine on the Getinge (Maquet) Flow-i). Each breath is shown as 6 s (2 s inspiration, 4 s expiration). Gas volumes, timing and absorbent capacity are adjusted for clarity.",
    # 「使い方」のツアー
    "tourPrev": "Back",
    "tourNext": "Next",
    "tourKeys": "<kbd>Esc</kbd> close&ensp;<kbd>←</kbd> <kbd>BS</kbd> back&ensp;<kbd>→</kbd> <kbd>Enter</kbd> next",
}

# 「方式の違い」の表：行の見出し、ベローズ式、ピストン式、ボリュームリフレクタ式、ブロワ式の順
TYPE_TABLE = {
    "source": ["How fresh gas is made",
               "Flowmeters with needle valves; variable-bypass vaporizer",
               "Flowmeters with needle valves; variable-bypass vaporizer",
               "An electronically controlled gas module for each gas; injection vaporizer",
               "An electronically controlled gas mixer (a module for each gas); variable-bypass vaporizer"],
    "drive": ["What drives the ventilator",
              "Drive gas (O₂) in the housing pushes the bellows down",
              "A motor moves the piston through a rod (no drive gas)",
              "Reflector gas (O₂) pushes directly on the gas in the reflector, with no membrane between them",
              "A motor-driven radial fan (blower) inside the circuit creates the flow and pressure (no drive gas)"],
    "store": ["How the next breath is collected",
              "Exhaled and fresh gas push the bellows up from below",
              "The piston descends and draws in gas from the reservoir bag and fresh gas",
              "Exhaled and fresh gas (flowing backward through the absorber) enter the patient end of the reflector, pushing out the gas at the far end",
              "Exhaled and fresh gas collect in the reservoir bag (during expiration the fresh gas rides the small circle flow through the inspiratory limb and round the Y-piece to get there; no refilling stroke is needed)"],
    "freshInsp": ["Fresh gas during inspiration",
                  "Joins the inspired gas and goes to the patient",
                  "The fresh gas decoupling valve closes; fresh gas goes to the reservoir bag",
                  "Joins the inspired gas and goes to the patient (the reflector gas pushes out correspondingly less). The gas modules deliver fresh gas mainly during inspiration (in this figure, two thirds of each breath&rsquo;s fresh gas during inspiration and one third during expiration)",
                  "Joins the inspired gas and goes to the patient (there is no decoupling valve). A flow sensor measures the volume and the blower draws correspondingly less from the bag"],
    "bag": ["Reservoir bag during ventilation",
            "Taken out of the circuit by the switch; does not move",
            "Stays in the circuit as a reservoir; inflates and deflates",
            "Taken out of the circuit by the switch; does not move (in manual ventilation the switch opens, connecting it at the far end of the reflector, and the reflector gas is stopped)",
            "Stays in the circuit as a reservoir; inflates and deflates"],
    "negative": ["Negative pressure in the circuit",
                 "Unlikely, because the ventilator never draws gas in",
                 "Possible because the piston draws gas in; prevented by the PEEP/Pmax valve and the auxiliary air valve",
                 "Only pushing, no drawing in of gas",
                 "The fan does draw gas from the circuit, but its speed is regulated from the pressure upstream of the inspiratory valve, the PEEP/Pmax valve protects the expiratory side, and the auxiliary air valve opens if the circuit runs short of gas"],
    "excess": ["Where excess gas leaves",
               "Once the bellows is fully up, through the relief valve to the scavenging system",
               "Once the bag is full and the pressure rises, through the APL bypass valve and exhaust check valve to the scavenging system (through the APL valve in manual ventilation)",
               "From the far end of the reflector, through the PEEP/APL valve to the scavenging system (what leaves is O₂ and the oldest gas)",
               "Once the bag is full and the pressure rises, through the APL bypass valve and the exhaust check valve to the scavenging system (through the APL valve in manual ventilation)"],
    "tidal": ["Tidal volume when fresh gas is reduced",
              "Falls by the fresh gas no longer added during inspiration if the bellows delivers the same volume (modern machines compensate; in this figure the bellows pushes out more to keep it the same)",
              "Unchanged (the decoupling valve means only the volume pushed by the piston reaches the patient)",
              "Unchanged (the reflector gas pushes out more)",
              "Unchanged (the flow sensor measures it and the blower draws more)"],
    "endPressure": ["Circuit pressure at end-expiration",
                    "The opening pressure of the relief valve (2–3 cmH₂O) remains",
                    "Falls to the PEEP setting (near 0 if PEEP is 0)",
                    "The PEEP set on the PEEP/APL valve",
                    "Falls to the PEEP/Pmax setting (near 0 if PEEP is 0)"],
}

# 部品の解説（日本語版の TERMS に上書き。拡大する範囲 rect は日本語版のものを使い、英語の文字がはみ出すものだけ RECT で広げる）
TERMS = {
    "supply": ("Gas supply & vaporizers", ["Gas supply & vaporizers"], {
        "bellows": "Gases from the hospital pipelines or cylinders (O₂, air, N₂O) are metered by the flowmeters and mixed, and the vaporizer adds anesthetic vapor. The resulting fresh gas leaves through the common gas outlet to the breathing circuit.",
        "piston": "Gases from the hospital pipelines or cylinders (O₂, air, N₂O) are metered by the flowmeters and mixed, and the vaporizer adds anesthetic vapor. The resulting fresh gas leaves through the common gas outlet to the breathing circuit.",
        "reflector": "Gases from the hospital pipelines or cylinders (O₂, air, N₂O) are metered and mixed by an electronically controlled gas module for each gas, and the injection vaporizer adds anesthetic vapor. The resulting fresh gas leaves through the common gas outlet to the breathing circuit.",
        "blower": "Gases from the hospital pipelines or cylinders (O₂, air, N₂O) are metered and mixed by an electronically controlled gas mixer (a module for each gas), and the vaporizer adds anesthetic vapor. The resulting fresh gas leaves through the common gas outlet to the breathing circuit."}),
    "pipeline": ("Pipeline", ["Pipeline"],
                 "O₂, air and N₂O arrive through pipes in the wall. To prevent mix-ups, each gas has its own color (in Japan: O₂ green, air yellow, N₂O blue) and its own connector shape. The colors differ by country: under ISO standards, also used in China, O₂ is white and air black and white; in the US, O₂ is green and air yellow. N₂O is blue in all of them."),
    "cylinder": ("Cylinder", ["Cylinder"],
                 "A backup for when the pipeline is unavailable. Gas is stored at high pressure. In Japan, O₂ cylinders are black and the others gray. Cylinder colors also differ by country: under ISO 32, medical cylinders have a white body and a colored shoulder (O₂ white, N₂O blue, air black and white); in the US, O₂ cylinders are green and N₂O blue."),
    "regulator": ("Pressure regulator", ["Regulator"],
                  "Reduces the high cylinder pressure. It is set slightly below pipeline pressure, so pipeline gas is used first whenever the pipeline is connected."),
    "check": ("Check valve", ["Check valve"],
              "Lets gas flow only one way (upward), so pipeline and cylinder gas cannot flow back into each other. In the figure, the flap is open only for the gases that are flowing."),
    "n2ocut": ("N₂O shut-off valve", ["N₂O shut-off", "valve", "O₂ pressure signal"],
               "Held open by O₂ pressure. If the O₂ supply fails and its pressure drops, a spring closes the valve and stops N₂O: a safety device so that N₂O is not delivered without O₂."),
    "flowmeter": ("Flowmeter", ["Flowmeters"],
                  "Opening the knob below (a needle valve) lifts the float in the glass tube. The tube widens toward the top, so the higher the flow, the higher the float. Read the scale at the top of the float."),
    "gasModule": ("Gas module", ["Gas modules", "Gas mixer"], {
        "reflector": "One electronically controlled flow regulator per gas, replacing the flowmeter and needle valve. A coil lifts the valve plunger (blue) to change the gap at the nozzle, and the control unit adjusts it so that the flow measured by the flow sensor (a diaphragm senses the pressure difference across a restriction) matches the setting. During mechanical ventilation the valve opens wider during inspiration, so fresh gas is delivered mainly during inspiration. In this figure the particles upstream of the valve flow steadily, and those waiting just before the valve stand for the pressurized supply; the real flow in the supply line varies with the valve opening.",
        "blower": "The gas mixer of the blower machine groups one electronically controlled flow regulator (module) per gas, replacing the flowmeters and needle valves. A coil lifts the valve plunger (blue) to change the gap at the nozzle, and the control unit adjusts it so that the flow measured by the flow sensor (a diaphragm senses the pressure difference across a restriction) matches the setting. It delivers the set fresh gas flow at a constant rate."}),
    "controller": ("Control unit", ["Control unit"], {
        "reflector": "The machine's electronic control. It adjusts the gas module valves and the vaporizer's injection so that the set fresh gas flow, O₂ concentration and anesthetic concentration are delivered (the dashed lines are control signals).",
        "blower": "The machine's electronic control. It adjusts the gas mixer valves to deliver the set fresh gas flow and O₂ concentration, and sets the blower speed to deliver the set volume or pressure (the dashed lines are control signals)."}),
    "vaporizer": ("Vaporizer", ["Vaporizers", "In use", "injection type"], {
        "bellows": "Turns liquid anesthetic into vapor. Part of the gas passes through the vaporizing chamber and picks up vapor; the dial sets how it is mixed with the rest (the bypass), which sets the concentration.",
        "piston": "Turns liquid anesthetic into vapor. Part of the gas passes through the vaporizing chamber and picks up vapor; the dial sets how it is mixed with the rest (the bypass), which sets the concentration.",
        "reflector": "An injector sprays liquid anesthetic in short pulses into a heated vaporizing chamber, where it evaporates and mixes with the fresh gas passing through (injection type). The liquid sits in a reservoir below, pressurized by fresh gas so that it is pushed to the injector. The concentration is set electronically rather than by a dial, and the injected amount follows the fresh gas flow. Only the selected one of the two vaporizers works."}),
    "interlock": ("Interlock", ["Interlock"],
                  "Prevents two vaporizers from being used at once. Turning one dial makes the blue bar lock the other dial."),
    "flush": ("O₂ flush", ["O₂ flush"],
              "Pressing the button sends a large flow of O₂ (about 35–75 L/min) into the circuit, bypassing the flowmeters and vaporizer. It contains no anesthetic. (It is not pressed in this simulator.)"),
    "cgo": ("Common gas outlet", ["Common gas outlet"], {
        "bellows": "The outlet where the fresh gas made by the flowmeters and vaporizer leaves the machine for the breathing circuit.",
        "piston": "The outlet where the fresh gas made by the flowmeters and vaporizer leaves the machine for the breathing circuit.",
        "reflector": "The outlet where the fresh gas made by the gas modules and vaporizer leaves the machine for the breathing circuit.",
        "blower": "The outlet where the fresh gas made by the gas mixer and vaporizer leaves the machine for the breathing circuit."}),
    "circuit": ("Breathing circuit", ["Breathing circuit"],
                "The loop the patient breathes in and out of (circle system). One-way valves set the direction of flow, and the absorber removes exhaled CO₂ so the gas can be breathed again."),
    "decouple": ("Fresh gas decoupling valve", ["Fresh gas", "decoupling valve"],
                 "Closes during inspiration so that fresh gas goes to the reservoir bag instead of the patient. As a result, changing the fresh gas flow does not change the tidal volume."),
    "inspValve": ("Inspiratory valve", ["Inspiratory valve"],
                  "A one-way valve that opens only toward the patient. Flow lifts the blue disc under the dome; reverse flow presses the disc onto its seat and closes it."),
    "gauge": ("Pressure gauge", ["Pressure gauge", "cmH₂O"],
              "Shows the pressure in the breathing circuit (cmH₂O). It rises during inspiration and falls during expiration."),
    "hose": ("Breathing tubes & Y-piece", ["Breathing", "tubes, Y-piece"],
             "The inspiratory and expiratory tubes join at the Y-piece, which connects to the mask or tracheal tube. Beyond the Y-piece, inspired and expired gas share the same path."),
    "patient": ("Patient & trachea (dead space)", ["Patient", "Trachea", "(dead", "space)"],
                "Gas in the trachea never reaches the alveoli, so it picks up no CO₂ (dead space). At the start of inspiration, the exhaled gas left in the trachea goes back to the alveoli first."),
    "alveoli": ("Alveoli", ["Alveoli"],
                "Where CO₂ moves from the blood into the gas. Black particles turn orange (gas with CO₂) here. The lungs expand during inspiration and shrink during expiration."),
    "expValve": ("Expiratory valve", ["Expiratory valve"],
                 "A one-way valve that opens only for gas returning from the patient. It closes during inspiration so inspired gas cannot flow into the expiratory limb."),
    "peep": ("PEEP/Pmax valve", ["PEEP/Pmax valve"], {
        "piston": "A valve in the expiratory limb that works together with the piston. During inspiration it is closed, so the gas pushed by the piston goes to the patient rather than to the bag (it opens only if circuit pressure exceeds the limit, Pmax). During expiration it lets exhaled gas pass to the bag but keeps lung pressure at PEEP, so the descending piston cannot pull gas out of the lungs.",
        "blower": "During mechanical ventilation this expiratory valve works with the blower to limit inspiratory pressure and control PEEP. During manual ventilation this control is inactive and the APL valve limits pressure."}),
    "absorber": ("CO₂ absorber", ["CO₂", "absorber"],
                 "The absorbent removes exhaled CO₂ by a chemical reaction; orange particles turn black as they pass through. Used absorbent turns from white to purple because of an indicator dye (time is compressed here; speed up to see it)."),
    "apl": ("APL valve", ["APL valve"], {
        "bellows": "Opens when circuit pressure exceeds the value set by the knob, releasing excess gas to the scavenging system. It limits the pressure when you squeeze the bag. During mechanical ventilation, the bag/vent switch takes it out of the circuit.",
        "piston": "Opens when circuit pressure exceeds the value set by the knob, releasing excess gas to the scavenging system. It limits the pressure when you squeeze the bag. During mechanical ventilation the APL bypass valve is open, so the APL valve stays closed."}),
    "bypass": ("APL bypass valve", ["APL bypass valve", "(open in vent mode)"],
               "Branches from the bag line next to the APL valve. During mechanical ventilation it is open, and once the bag is full and the pressure rises, excess gas leaves through it without passing the APL valve. In manual ventilation it closes so that the APL valve can control the pressure."),
    "exhaust": ("Exhaust check valve", ["Exhaust check valve"],
                "A check valve that opens only toward the scavenging system. Gas from the APL valve and the APL bypass valve passes through it to the scavenging system and cannot come back."),
    "bag": ("Reservoir bag", ["Reservoir bag", "Squeeze"], {
        "bellows": "In manual ventilation, squeeze this bag to send gas to the patient. It refills during expiration; once it is full and the pressure exceeds the APL setting, excess gas leaves through the APL valve. During mechanical ventilation the bag/vent switch takes it out of the circuit and it does not move.",
        "piston": "Even during mechanical ventilation it stays in the circuit as a reservoir: it collects exhaled and fresh gas, then deflates as the piston draws gas in. If it is flat during ventilation, the circuit is short of gas (disconnection, leak or too little fresh gas). In manual ventilation the piston stops and you squeeze this bag to ventilate the patient.",
        "blower": "Even during mechanical ventilation it stays in the circuit as a reservoir: it collects exhaled and fresh gas, then deflates as the blower draws gas out during inspiration. If it is flat during ventilation, the circuit is short of gas (disconnection, leak or too little fresh gas). In manual ventilation the blower turns slowly and you squeeze this bag to ventilate the patient.",
        "reflector": "During mechanical ventilation the switch takes it out of the circuit and it does not move. In manual ventilation the switch opens and connects it at the far end of the reflector. Squeezing it sends gas through the reflector and the absorber to the patient; during expiration it refills through the reflector. Once it is full and the pressure exceeds the setting, excess gas leaves through the PEEP/APL valve."}),
    "selector": ("Bag/vent switch", ["Bag/vent switch", "Bag", "Vent"], {
        "bellows": "Switches between manual ventilation (bag) and mechanical ventilation (bellows). The blue plug turns, and its L-shaped channel changes which paths are connected.",
        "reflector": "Switches between manual ventilation (bag) and mechanical ventilation. During mechanical ventilation it is closed and takes the bag out of the circuit; in manual ventilation it opens and connects the bag at the far end of the reflector (the reflector gas is stopped)."}),
    "bellows": ("Bellows", ["Bellows"],
                "A folded bag. During inspiration, drive gas around it pushes it down and sends the gas inside to the patient. During expiration, exhaled and fresh gas push it back up (ascending bellows). A leak keeps it from rising fully, which makes leaks easy to notice. After a disconnection or a leak, watch for the bellows to rise and, if needed, refill the circuit with the O₂ flush during expiration. In manual ventilation it is taken out of the circuit and stops."),
    "drive": ("Drive gas", ["Drive gas (O₂)"],
              "O₂ that enters the housing around the bellows and pushes on it from outside. The bellows wall keeps it separate from the gas the patient breathes."),
    "spill": ("Ventilator relief valve", ["Relief valve"],
              "Once the bellows has risen fully, it releases excess gas to the scavenging system. During inspiration, drive gas pressure holds it closed. It takes 2–3 cmH₂O to open, so this pressure remains in the circuit at the end of expiration."),
    "piston": ("Piston", ["Piston", "Motor"],
               "The motor pushes the piston up, sending gas from the cylinder to the patient. The volume pushed out is the tidal volume. No drive gas is used. The piston descends in late expiration to draw in the next breath. In manual ventilation it stops at the top."),
    "blower": ("Blower (fan)", ["Blower", "(fan)"],
               "A small radial fan spun at high speed by a motor, placed inside the circuit. During inspiration it speeds up and draws gas from the reservoir bag through the absorber, sending it through the inspiratory valve to the patient. It needs neither drive gas to push with nor a refilling stroke like a piston. During expiration it turns slowly, keeping a small circle flow of about 0.6 L/min that mixes the gas and makes spontaneous breathing easier. On the Perseus A500, it turns slowly during manual ventilation. The animation illustrates relative speeds only."),
    "ambient": ("Auxiliary air valve", ["Aux. air valve", "(vacuum relief)"],
                {"piston": "If the circuit runs short of gas while the piston descends, this valve lets in room air so that the circuit does not reach negative pressure. (It does not open in this simulator.)",
                 "blower": "It sits on the suction side of the blower. If the circuit runs short of gas while the blower draws, the reservoir bag collapses and the circuit goes negative; this valve then lets in room air to prevent negative pressure. The room air dilutes the anesthetic in the circuit. Real machines have an alarm that reports the valve has opened. (It does not open in this simulator.)"}),
    "absBypass": ("Absorber bypass", ["Bypass valve"],
                  "A valve on a channel that goes around the absorber. When it is open, exhaled gas returns to the circuit without passing through the absorbent, so CO₂ reaches the patient again (rebreathing). It lets the absorbent be changed without stopping ventilation. Machines of every type can have a mechanism that does the same job (a bypass that switches in when the absorber is removed, or valves that close in the absorber mount). It is drawn closed in this figure."),
    "scav": ("Scavenging system", ["Scavenging system", "→ Out of OR", "To room", "Vac"],
             "Removes excess anesthetic gas from the operating room by suction. Openings to the room keep the suction, or any back-pressure, from reaching the breathing circuit."),
    "particles": ("Gas particles", ["Gas without CO₂", "Gas with CO₂", "Reflector gas (O₂)"],
                  "Black dots represent gas without CO₂ and orange dots represent gas containing CO₂. Gray squares represent oxygen that pushes gas. The bellows wall separates the gases. The reflector has no such barrier, so gray squares can reach the alveoli in the Too low scene. Select a particle to follow it."),
    "reflector": ("Volume reflector", ["Volume reflector"],
                  "A long tube of about 1.2 L, coiled, with no moving parts. Exhaled gas enters at the patient end and leaves from the same end (last in, first out). Because the tube is long, the gas at the two ends hardly mixes. The light gray part is where the reflector gas (O₂) is; its edge is the boundary with the patient's gas (there is no membrane). As long as enough fresh gas is supplied, the reflector gas (O₂) at the far end does not reach the patient end."),
    "reflGas": ("Reflector gas module (O₂)", ["Reflector gas module (O₂)"],
                "The O₂ that powers ventilation. During inspiration a solenoid valve opens and O₂ enters at the far end, pushing the gas in the reflector toward the patient. There is no membrane between it and the patient's gas, but as long as the fresh gas exceeds the patient's uptake and any leak, the boundary moves back toward the far end every breath, so it does not reach the patient. (If fresh gas falls short, O₂ makes up the difference and enters the circuit.)"),
    "peepApl": ("PEEP/APL valve", ["PEEP/APL valve"],
                "The valve at the far end of the reflector. It is closed during inspiration and opens during expiration, letting excess gas (the O₂ and the oldest gas at the far end) out to the scavenging system while keeping end-expiratory pressure at the set PEEP. In manual ventilation it works as the APL valve: one valve with two roles."),
    "exhausted": ("Absorbent exhausted", [], ""),
}
RECT = {   # 英語の文字がはみ出す部品だけ、拡大する範囲を広げる（{部品: {方式: [x0, y0, x1, y1]}}。ブラウザで文字の枠を測って決めた）
    "check": {"bellows": [50, 455, 610, 503], "piston": [50, 455, 610, 503]},
    "regulator": {"bellows": [100, 497, 590, 545], "piston": [100, 497, 590, 545]},
    "cylinder": {"bellows": [95, 535, 572, 650], "piston": [95, 535, 572, 650]},
    "cgo": {"bellows": [490, 40, 700, 140], "piston": [490, 40, 700, 140]},
    "gauge": {"bellows": [810, 150, 990, 212], "piston": [925, 22, 1050, 100]},
    "inspValve": {"bellows": [835, 50, 1002, 142], "piston": [1010, 45, 1180, 142]},
    "hose": {"bellows": [915, 95, 1178, 485], "piston": [1090, 100, 1298, 497]},
    "expValve": {"bellows": [865, 385, 1015, 482], "piston": [1000, 405, 1158, 500]},
    "peep": {"piston": [935, 435, 1084, 530]},
    "exhaust": {"piston": [714, 630, 866, 680]},
    "decouple": {"piston": [795, 35, 956, 140]},
    "blower": {"blower": [795, 40, 1010, 240]},
}

PHASES = {
    "bellows": [["Insp", 0, 2, "insp", "Drive gas (O₂) pushes the bellows down, sending gas through the absorber and the inspiratory valve to the patient. Fresh gas joins the inspired gas."],
                ["Exp", 2, 6, "exp", "Exhaled and fresh gas push the bellows up from below. Once it reaches the top, excess gas flows through the relief valve to the scavenging system."]],
    "piston": [["Insp", 0, 2, "insp", "The piston rises and sends gas through the inspiratory valve to the patient. The fresh gas decoupling valve is closed, so fresh gas flows backward through the absorber to the reservoir bag."],
               ["Exp 1", 2, 3.6, "exp", "Exhaled gas passes the expiratory and PEEP/Pmax valves into the reservoir bag, which inflates even during mechanical ventilation. Once it is full and the pressure rises, excess gas flows through the APL bypass valve to the scavenging system."],
               ["Exp 2", 3.6, 6, "exp", "The piston descends and draws gas from the bag (through the absorber) and fresh gas through the decoupling valve into the cylinder. It reaches the bottom at 5.7 s and stops; for the rest of the breath, fresh gas goes to the bag."]],
    "bellowsMan": [["Insp", 0, 2, "insp", "Squeezing the bag sends gas through the switch (set to Bag), the absorber and the inspiratory valve to the patient. Fresh gas joins it. The bellows is stopped."],
                   ["Exp", 2, 6, "exp", "Exhaled and fresh gas return to the bag and inflate it. Once the bag is full and the pressure exceeds the APL setting, excess gas leaves through the APL valve to the scavenging system."]],
    "reflectorMan": [["Insp", 0, 2, "insp", "The reflector gas is stopped. Squeezing the bag sends gas through the reflector and the absorber; it joins the fresh gas and goes through the inspiratory valve to the patient."],
                     ["Exp", 2, 6, "exp", "Exhaled and fresh gas enter the reflector and return to the bag at the far end, inflating it. Once the bag is full and the pressure exceeds the setting, excess gas leaves through the PEEP/APL valve to the scavenging system."]],
    "reflectorShort": [["Insp", 0, 2, "insp", "Reflector gas (O₂) enters at the far end and pushes out the gas in the reflector. In this scene the patient's uptake (particles that vanish from the alveoli into the blood) exceeds the fresh gas, so the O₂ boundary moves toward the patient each breath, and eventually O₂ passes through the absorber and joins the inspired gas."],
                       ["Exp", 2, 6, "exp", "Exhaled gas enters the reflector, and fresh gas also flows backward through the absorber into the reflector. Exhalation is smaller by the uptake, so less O₂ leaves the far end through the PEEP/APL valve than entered, and O₂ accumulates in the reflector."]],
    "blower": [["Insp", 0, 2, "insp", "The blower (fan) speeds up and draws gas from the reservoir bag through the absorber; it joins the fresh gas and goes through the inspiratory valve to the patient. The drawing omits inspiratory circulation and shows the PEEP/Pmax valve closed."],
               ["Exp", 2, 6, "exp", "The PEEP/Pmax valve opens and exhaled gas passes the expiratory valve into the reservoir bag. The blower keeps turning slowly, maintaining a small circle flow (about 0.6 L/min); fresh gas rides it through the inspiratory valve to the Y-piece, joins the exhaled gas and reaches the bag through the expiratory limb. Once the bag is full and the pressure rises, excess gas flows through the APL bypass valve to the scavenging system."]],
    "blowerMan": [["Insp", 0, 2, "insp", "The blower turns slowly. Squeezing the bag sends gas through the absorber and the blower; it joins the fresh gas and goes through the inspiratory valve to the patient."],
                  ["Exp", 2, 6, "exp", "Exhaled gas passes the expiratory and PEEP/Pmax valves back to the bag, and fresh gas flows backward through the blower and the absorber to the bag. Once the bag is full and the pressure exceeds the APL setting, excess gas leaves through the APL valve to the scavenging system."]],
    "reflector": [["Insp", 0, 2, "insp", "Reflector gas (O₂) enters at the far end and pushes out the gas stored in the reflector. The gas passes through the absorber, joins the fresh gas and goes through the inspiratory valve to the patient. The PEEP/APL valve is closed."],
                  ["Exp", 2, 6, "exp", "Exhaled gas enters the reflector directly, and fresh gas also flows backward through the absorber into the reflector. In exchange the O₂ and the oldest gas at the far end are pushed out through the PEEP/APL valve to the scavenging system."]],
    "pistonMan": [["Insp", 0, 2, "insp", "The piston is stopped. Squeezing the bag sends gas through the absorber; it joins the fresh gas and passes the decoupling and inspiratory valves to the patient."],
                  ["Exp", 2, 6, "exp", "Exhaled gas passes the expiratory and PEEP/Pmax valves back to the bag, and fresh gas flows backward through the absorber to the bag. Once the bag is full and the pressure exceeds the APL setting, excess gas leaves through the APL valve to the scavenging system."]],
}
UI = {
    "now": "What is happening now", "usedUp": "Exhausted", "pause": "Pause", "play": "Play", "start": "Start", "next": "Next", "hlEnd": "Finish",
    "hl": [["How the ventilator delivers gas", "Bellows (ascending)", "During inspiration, drive gas (O₂) enters the housing and pushes the bellows down from outside, sending the gas inside to the patient. The drive gas is a separate circuit, kept apart by the bellows wall, and never mixes with the patient's gas (the green band at the end of the drive gas pipe is the O₂ identification color). During expiration, exhaled and fresh gas raise the bellows again."], ["How the ventilator delivers gas", "Piston", "A motor pushes the piston up and sends the gas in the cylinder to the patient. The volume pushed out is the tidal volume, and no drive gas is used. In the second half of expiration the piston comes down and draws the next breath from the reservoir bag."], ["How the ventilator delivers gas", "Blower (turbine)", "A small fan inside the circuit creates the flow and pressure. During inspiration the fan spins fast, drawing gas from the reservoir bag through the absorber and sending it through the inspiratory valve to the patient. On expiration it does not stop but turns slowly, keeping a circle flow of about 0.6 L/min. That is why the inspiratory valve stays slightly open during expiration; the flow mixes the gas and makes spontaneous breathing easier. There is no refilling stroke as with a piston (half speed)."], ["How the ventilator delivers gas", "Volume reflector", "Reflector gas (O₂) flows in at the far end of a long tube (the reflector) and pushes the gas in the tube out toward the patient. There is no membrane between the pushing gas and the patient's gas; because the tube is long they barely mix. There are no moving parts."], ["The relief valve creates PEEP", "Bellows (ascending)", "At the end of expiration, once the bellows is fully up, the relief valve opens and lets the excess gas out. The valve needs a little pressure to open, so the gauge does not return to zero but stops at 2 to 3 cmH₂O. Next, the same gauge on the piston machine."], ["The relief valve creates PEEP", "Piston", "The piston machine has no relief valve; the end-expiratory pressure is set by the PEEP/Pmax valve. With it set to zero, the needle returns almost to zero."], ["The relief valve creates PEEP", "Blower (turbine)", "The blower machine has no relief valve either; the end-expiratory pressure is set by the PEEP/Pmax valve. As on the piston machine, with PEEP at zero the needle returns almost to zero."], ["The relief valve creates PEEP", "Volume reflector", "On the volume reflector machine the PEEP/APL valve setting is the end-expiratory pressure. Here it is set to 2 cmH₂O, so the needle stops there. Each type decides the end-expiratory pressure differently."], ["The first gas back into the alveoli is the previous breath", "Same on every type", "The trachea (dead space) still holds exhaled gas (orange). When inspiration starts, this leftover is pushed back into the alveoli first, and only then does new gas (black) arrive. The particles show that the dead-space volume is ventilated without renewing the alveolar gas (half speed)."], ["Where fresh gas goes during expiration", "Bellows (ascending)", "The fresh gas inlet sits between the absorber and the inspiratory valve. During expiration the inspiratory valve is closed, so the fresh gas has nowhere else to go and flows backward through the absorber toward the bellows."], ["Where fresh gas goes during expiration", "Piston", "On the piston machine too, fresh gas during expiration flows backward through the absorber toward the reservoir bag. The fresh gas decoupling valve is closed, so it cannot go to the patient."], ["Where fresh gas goes during expiration", "Blower (turbine)", "On the blower machine the blower keeps turning slowly during expiration, maintaining a small circle flow of about 0.6 L/min. Fresh gas enters downstream of the blower, so instead of flowing backward it rides this flow through the inspiratory valve to the Y-piece, joins the exhaled gas and reaches the reservoir bag through the expiratory limb. Watch fresh gas moving along the inspiratory limb before the next breath."], ["Where fresh gas goes during expiration", "Volume reflector", "On the volume reflector machine the gas module valves throttle the flow during expiration, so the particles from the pipeline queue before the modules. The little fresh gas that passes flows backward through the absorber into the reflector; on inspiration the valves pass more."], ["Fresh gas during inspiration and tidal volume", "Bellows (ascending)", "During inspiration the fresh gas simply joins the gas the bellows pushes out, so more fresh gas means a larger tidal volume."], ["Fresh gas during inspiration and tidal volume", "Piston", "During inspiration the fresh gas decoupling valve closes, so fresh gas goes into the reservoir bag instead of to the patient and inflates it. In the second half of expiration the piston draws it back from the bag. That is why the bag moves even during mechanical ventilation, and why fresh gas during inspiration does not change the tidal volume."], ["Fresh gas during inspiration and tidal volume", "Blower (turbine)", "During inspiration the fresh gas simply joins the gas the blower delivers and reaches the patient (there is no decoupling valve). The real machine measures the volume with a flow sensor and has the blower draw correspondingly less from the bag, so the tidal volume stays the same."], ["Fresh gas during inspiration and tidal volume", "Volume reflector", "On the volume reflector machine the reflector gas (O₂) pushes out correspondingly less when fresh gas enters during inspiration. The tidal volume stays the same whatever the fresh gas flow, and with high fresh gas flow very little O₂ enters from the module."], ["How the absorbent is used up", "High fresh gas flow", "With plenty of fresh gas, exhaled gas leaves through the relief valve as soon as the bellows is full, and little CO₂ reaches the absorber. Even at 16× speed the purple band hardly moves."], ["How the absorbent is used up", "Low flow", "With low flow almost all exhaled gas passes through the absorber and is breathed again, so the purple band advances from the inlet (16× speed). Once exhausted, orange particles return to the inspiratory side."], ["How the absorbent is used up", "Blower (high flow)", "Watch the tube leading to the bag. On the next inspiration, some orange particles reverse before reaching the bag and head toward the absorber. This helps explain why the purple band advances even at high flow in this model (16× speed). The animation does not compare machine performance."], ["Changing the absorbent without stopping ventilation", "Every type", "To the left of the absorber are a channel around it and the bypass valve. In this step the valve opens on the second breath and closes on the fourth (low flow). While it is open, exhaled gas goes round the channel without passing through the absorbent, and orange particles (gas containing CO₂) move to the inspiratory side and reach the patient. Once it closes, the particles pass through the absorber again. Machines of every type have a mechanism that does the same job: a bypass that switches in when the absorber is removed (GE, Mindray, Flow-i) or valves that close in the absorber mount (Dräger's CLIC adapter)."], ["Where excess gas goes in manual ventilation", "Bellows (ascending)", "The APL valve limits circuit pressure. In this example the bag fills during expiration and excess gas flows through the APL valve to the scavenging system."], ["Where excess gas goes in manual ventilation", "Piston", "The APL valve limits pressure in manual ventilation. During mechanical ventilation, excess gas takes the APL bypass instead."], ["Where excess gas goes in manual ventilation", "Blower (turbine)", "During manual ventilation, excess gas exits through the APL valve during manual ventilation. In mechanical ventilation it takes the APL bypass."], ["Where excess gas goes in manual ventilation", "Volume reflector", "The bag connects to the far end of the reflector. During manual ventilation the PEEP/APL valve acts as the APL valve and vents excess gas."], ["How the vaporizers differ", "Bellows and piston", "The fresh gas set by the flowmeters enters the vaporizer; part of it passes through the vaporizing chamber and picks up anesthetic vapor, the rest bypasses it, and the two rejoin. The dial sets that split and so the concentration: a variable-bypass vaporizer."], ["How the vaporizers differ", "Blower", "The blower machine keeps a variable-bypass vaporizer, but it has no flowmeters or needle valves: on instruction from the control unit, an electronically controlled gas mixer (one module per gas) sets the fresh gas flow and sends it through the same vaporizer. The concentration dial is still turned by hand."], ["How the vaporizers differ", "Volume reflector", "The volume reflector machine has neither flowmeters nor a variable-bypass vaporizer. The control unit sets the flow through the gas modules and the amount of anesthetic through an injection vaporizer."], ["When the circuit runs short of gas", "Bellows (ascending)", "When the circuit runs short of gas (disconnection, leak or too little fresh gas), the bellows fails to rise fully during expiration, and if it does not rise the next breath cannot be delivered, so the bellows height shows it. After a disconnection or leak the circuit can be refilled with the O₂ flush during expiration (pressing it during inspiration puts the pressure on the lungs). In this simulator's scenes there is enough gas."], ["When the circuit runs short of gas", "Piston", "The sign is the reservoir bag, which moves even during ventilation, collapsing flat. If the piston keeps descending and the circuit goes further negative, the auxiliary air valve opens and room air enters, diluting the anesthetic. (It does not open in this simulator.)"], ["When the circuit runs short of gas", "Blower (turbine)", "On the blower machine too, the sign is the reservoir bag going flat. The auxiliary air valve sits on the suction side of the blower; if the circuit goes further negative it opens and room air enters. Real machines have an alarm that reports the valve has opened. (It does not open in this simulator.)"], ["When the circuit runs short of gas", "Volume reflector", "In the Too low scene, uptake is four particles per breath and fresh gas supplies three. Watch the gray boundary advance toward the patient as reflector oxygen (gray squares) reaches the alveoli."]],
    "manualDecouple": "In manual ventilation, squeezing the bag opens this valve. Gas from the bag joins the fresh gas and passes through the valve toward the patient.",
    "exhausted": "The absorbent can no longer remove CO₂. Watch for orange particles moving into the inspiratory limb. Press Replace for fresh absorbent.",
    "steps": [
        'Each moving particle in the figure is gas: <b>black</b> is gas without CO₂, <b style="color:#e8590c">orange</b> is gas with CO₂. Watch the particles to see how the gas flows.',
        "Play or pause (or press <kbd>Space</kbd>).",
        "Switch the ventilator type.",
        "Switch the scene: <b>manual</b> ventilation by squeezing the bag, or <b>low</b> fresh gas flow.",
        "The inspiration and expiration bar. Press it to stop at that moment and see what is happening (<kbd>←</kbd> <kbd>→</kbd> step 0.1 s).",
        "Click a particle to follow it with a red ring and trail (<kbd>Esc</kbd> to stop).",
        "Click a part name with a dotted underline to zoom in on that part and read about it.",
        "How much of the CO₂ absorbent has been used. Set the speed to 4× or 16× to watch it turn purple.",
        "The <b>Highlights</b> tour: easy-to-miss details such as the PEEP made by the spill valve, where fresh gas goes during expiration, and how the vaporizers differ, compared across the types.",
        "More detailed explanations, such as how the types differ, are here. To see this guide again, use How to use."],
}
SIM_TEXT = {
    "inAbs": "inside the CO₂ absorber", "A": "inspiratory limb", "B": "trachea (dead space)", "C": "expiratory limb",
    "D": "absorber line", "Ebag": "bag line", "Event": "ventilator line", "F": "absorber line", "G": "decoupling valve line",
    "P": "piston port", "H": "bag line", "W": "blower line", "R": "volume reflector", "M": "gas module line", "reflGas": "reflector gas (O₂)", "sup": "supply line", "scav": "excess gas", "bag": "in the reservoir bag",
    "bellows": "in the bellows", "lung": "in the alveoli", "cyl": "in the piston cylinder", "trans": "moving",
}


def terms_js():
    """日本語版の TERMS に英語の名前・解説を上書きする JavaScript"""
    over = {k: {"name": n, "text": t} for k, (n, w, t) in TERMS.items()}
    return ("for (const [k, v] of Object.entries(" + json.dumps(over, ensure_ascii=False) + ")) Object.assign(TERMS[k], v);\n"
            "for (const [k, v] of Object.entries(" + json.dumps(RECT) + ")) Object.assign(TERMS[k].rect, v);\n")


def l_js():
    d = dict(UI, phases=PHASES)
    return ("const L = Object.assign(" + json.dumps(d, ensure_ascii=False) + ", {\n"
            "  breath: n => `Breath ${n}`, sec: c => c.toFixed(1) + ' s' });\n")


def sim_text_js():
    return ("window.SIM_TEXT = Object.assign(" + json.dumps(SIM_TEXT, ensure_ascii=False) + ", {\n"
            "  fmt: (gas, id, co2, where) => `Particle #${id} supplied as ${gas} (${co2 ? 'with CO₂' : 'no CO₂'}, ${where})` });\n")
