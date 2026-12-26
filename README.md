<a id="japanese"></a>

# CircleFlow：麻酔器と呼吸回路のガスの流れ

**日本語** ｜ [English](#english) ｜ [简体中文](#chinese) ｜ [繁體中文](#traditional-chinese)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24050136.svg)](https://doi.org/10.5281/zenodo.24050136)

麻酔器の中を流れるガスを、1 粒ずつ動く粒で見せる教育用のシミュレーターです。ガス供給機構・気化器から、循環式の呼吸回路（circle system）、人工呼吸器、患者の死腔・肺胞、二酸化炭素吸収装置、余剰ガス排出装置まで、1 呼吸（6 秒）のあいだのガスの動きを 1 つのページで追えます。臨床工学技士・医学生・研修医などの学習用に作りました。

**ページを開く**：https://anesthesia-sims.github.io/circleflow/ ／ English: https://anesthesia-sims.github.io/circleflow/en/ ／ 简体中文: https://anesthesia-sims.github.io/circleflow/zh/ ／ 繁體中文: https://anesthesia-sims.github.io/circleflow/zh-tw/

![上昇式ベローズの 1 呼吸：吸気で駆動ガスがベローズを押し下げ、呼気でベローズが上がる。橙の粒は CO₂ を含むガス](docs/demo-ja.gif)

**見どころの動画（YouTube、字幕で解説・無音）**：[ガスを送り出すしくみ](https://youtu.be/C0_AuUW4l1Q)・[気化器の違い](https://youtu.be/wedRxkuPTf0)・[吸気の始めに戻るのは前の呼気](https://youtu.be/1oSxdA134Eg)・[呼気中の新鮮ガスの行き先](https://youtu.be/QbqKkxXhsuI)・[吸気中の新鮮ガスと 1 回換気量](https://youtu.be/NgVe-xltPYk)・[吸収剤の減り方と交換](https://youtu.be/HB5ilvPAD3U)・[回路のガスが足りないとき](https://youtu.be/wGmLR-wsUAg)。日英简繁の再生リスト https://www.youtube.com/playlist?list=PLbPGX6JSmBkk

## できること

- **4 つの方式を比べる**：麻酔器の人工呼吸器は、ガスをためる場所と押す力で、ベローズ式（双回路。上昇式と下降式）・ピストン式（単回路）・ブロワ（タービン）式（単回路）・ボリュームリフレクタ式に分けられます。このページでは、ベローズ式（上昇式。駆動ガスがベローズを押し下げる）、ピストン式（モーターがピストンを動かす。新鮮ガス・デカップリング弁つき）、ブロワ（タービン）式（モーターが回すラジアルファンが回路の中で流れと圧を作る。デカップリング弁はなく、ガス供給は電子制御のガスミキサー）、ボリュームリフレクタ式（リフレクタガス（O₂）が、長い管にためたガスを膜なしで押し出す。ガス供給は電子制御のガスモジュールと注入式の気化器）を、タブで切り替えて比べられます。
- **CO₂ を含むガスを色で見る**：黒い粒は CO₂ を含まないガス、オレンジの粒は CO₂ を含むガス（呼気）です。肺胞で CO₂ を受け取り、二酸化炭素吸収装置を通ると CO₂ が除かれます。灰の粒はボリュームリフレクタ式のリフレクタガス（O₂）で、患者側のガスと膜なしで接しています。
- **粒を追跡する**：粒をクリックすると、その粒の通った道を赤い足跡で表示します。
- **吸収剤の消費を見る**：CO₂ を吸収した吸収剤は、指示薬の色が白から紫へ変わっていきます（時間を縮めて表示。4 倍・16 倍で早送りできます）。使い切ると CO₂ が吸気側へ戻ります（新鮮ガスが多めの場面では、ほとんど戻りません）。「交換」で新しい吸収剤に戻せます。ベローズ式の図には、一部の機種にある吸収装置のバイパス（換気を止めずに吸収剤を交換するための迂回路）を閉じた状態で描いてあります。
- **場面を切り替える**：新鮮ガス（多め／低流量）と換気（人工呼吸／用手換気）を切り替えられます。ボリュームリフレクタ式の人工呼吸では、新鮮ガスが患者の取り込みより少ない「不足」も選べ、リフレクタガス（O₂）が回路へ入っていくのが見えます。方式と合わせて 17 の場面があります。用手換気では、呼吸バッグを手で押して換気し、余ったガスは APL 弁（ボリュームリフレクタ式では PEEP/APL 弁）から排出されます。

![用手換気（上昇式ベローズ）：左は吸気でバッグを手で押す、右は呼気でバッグがふくらみ APL 弁が開く](docs/screenshot-manual.png)

![ピストン式の呼気②：ピストンが下がり、呼吸バッグのガスと新鮮ガスを吸い込む](docs/screenshot-piston.png)

![ボリュームリフレクタ式の呼気：呼気と新鮮ガスがリフレクタへ入り、奥の O₂ と古いガスが PEEP/APL 弁から排出装置へ](docs/screenshot-reflector.png)

![ブロワ（タービン）式の吸気：ファンが呼吸バッグのガスを吸収装置を通して引き、新鮮ガスと合わさって患者へ](docs/screenshot-blower.png)

## 使い方

`index.html` をブラウザで開くだけで動きます（インターネット接続も、ほかのファイルも要りません）。英語版は `en/index.html`、中国語（簡体字）版は `zh/index.html`、中国語（繁体字・台湾）版は `zh-tw/index.html` で、見出しの横のリンクで行き来できます。日本語版は、ブラウザの言語が日本語でないときに英語版（中国語のブラウザでは簡体字版か繁体字版）を 1 行で案内します（自動では移りません）。

公開ページは、閲覧数を Cloudflare Web Analytics で数えています（cookie を使わず、個人を特定する情報は集めません）。ファイルとして開いたとき、画像撮り用のコマ（`?t=`）では数えません。

初めて学ぶ人向けに、画面には図と操作だけを置き、説明は必要なときに重ねて出します。

- **使い方**：「使い方」ボタン（または <kbd>?</kbd> キー）で、画面の上を指が動いて操作を順に見せます。初めて開いたときは自動で出ます
- **見どころ**は10テーマ・32段です。「テーマ別に見る」から途中のテーマを開始できます。「部品一覧」では図の文字を押さずに解説を開けます。
- **同じ時刻で比較**を選ぶと一時停止し、方式を切り替えても経過時間を保ちます。「観察課題」ではピストン式の吸気1秒から始め、人工呼吸と用手換気の弁の動きを比べます。「この場面を最初から」は選択中の場面の追跡と交換履歴を消し、0秒で一時停止します。
- **この場面のリンク**で方式・換気・流量と呼吸内の時刻をコピーできます（例 `?type=pistonMan&phase=1`）。最初の呼吸で止まり、累計と交換履歴は引き継ぎません。ブロワ式の人工呼吸では15呼吸の比較表へのリンクも表示します。ローカルファイルのリンクは同じファイルの場所でのみ使えます。コマ撮りの `t` は0〜3600秒に対応します。
- **部品の名前をクリック**：点線の下線がある名前をクリックすると、その部品を拡大して、はたらきを短く説明します。「前へ・次へ」でガスの流れの順に部品をたどれます
- **時刻のバー**：吸気・呼気のバーを押すとその時刻で止まり、いま起きていることを説明します
- **くわしく**：人工呼吸器の分類と 4 つの方式の比較や、吸収剤の消費のくわしい説明
- **ほかのページへの埋め込み**：`<iframe src="https://anesthesia-sims.github.io/circleflow/" allowfullscreen>` で入れられます。iframe の中では、中身の高さを親のページへ `postMessage(['setHeight', 高さ(px)], '*')` で知らせるので、親のページで受けて iframe の高さを合わせれば縦のスクロールバーが出ません（東大麻酔科のサイトの AnesSimulator と同じ約束。受け方は「くわしく」の下の例）
- **スマートフォン**：縦向きでは図の右半分（呼吸回路）から始まり、「全体・ガス供給・呼吸回路」で表示範囲を切り替えられます。図は 2 本指で拡大、指でずらせます。横向きにすると図が大きく見え、「全画面」でブラウザの枠を消せます（勉強会のスクリーン投影にも）
- スペースキー：再生／一時停止
- ← →：0.1 秒ずつ送る
- Esc：説明を閉じる／粒の追跡をやめる
- `index.html?term=inspValve` のように開くと、その部品の説明を開いた状態になります（教科書やスライドから部品へ直接つなぐ用。名前は `src/page/terms.js` の `TERMS`）
- `index.html?type=pistonMan&t=1.5` のように開くと、その場面・時刻で止めた 1 コマになります（動画や図のコマ撮り用）。場面の名前は `bellows`・`bellowsLow`・`bellowsMan`・`bellowsLowMan`・`piston`・`pistonLow`・`pistonMan`・`pistonLowMan`・`reflector`・`reflectorLow`・`reflectorShort`・`reflectorMan`・`reflectorLowMan`・`blower`・`blowerLow`・`blowerMan`・`blowerLowMan` です。

親のページで受ける例（WordPress の「カスタム HTML」ブロックにそのまま貼れます）：

```html
<iframe id="circleflowFrame" src="https://anesthesia-sims.github.io/circleflow/" title="CircleFlow" style="width:100%;border:0;height:800px" allowfullscreen></iframe>
<script>window.addEventListener('message', function (e) {
  if (e.origin !== 'https://anesthesia-sims.github.io' || !Array.isArray(e.data) || e.data[0] !== 'setHeight') return;
  const frame = document.getElementById('circleflowFrame');
  if (!frame || e.source !== frame.contentWindow || !Number.isFinite(e.data[1])) return;
  frame.style.height = Math.max(400, Math.min(5000, e.data[1])) + 'px';
});</script>
```

## 作り直し方

図（SVG）と粒の経路データは Python のスクリプトが作り、粒の動きはブラウザの中で JavaScript が計算します。`src/` を直したら、次の 2 つで作り直して点検します。

```sh
./build.sh    # build/ に 17 の場面の図と経路データを日本語・英語・中国語（簡体字・繁体字）で作り、index.html・en/index.html・zh/index.html・zh-tw/index.html にまとめる（Python 3、標準ライブラリだけ）
./check.sh    # 17 の場面の粒の動きを点検する（Node.js）
```

版を上げるときは `VERSION` を直して作り直し、git のタグ（`v1.2.10` の形）を打ちます。4 言語の「更新記録」には、利用者にとっての主な変更をマイナーバージョンごとに 1 行でまとめます。リリース候補や修正版では同じ行を更新します。1.10.x では不具合の修正と説明の改善を行い、新しい学習機能やモデルの拡張は 1.11.0 で扱います。閲覧数を数えるための Cloudflare Web Analytics のトークンは `src/build.py` に書いてあります（`CIRCLEFLOW_CF_TOKEN= ./build.sh` で計測なしに作れます。複製して公開するときは自分のトークンに替えるか空にしてください）。

`check.sh` は場面ごとに、粒が管の外にはみ出していないこと、巻き戻しても同じ状態になること、1 回換気量（1 呼吸で肺胞へ入る粒の数）、吸収剤を使い切るまでの呼吸の数を表示します。 換気粒数、吸収剤の交換、APL 弁、4言語の経路も検査します。別途 Playwright（Chromium・WebKit）を使える環境では `node tests/browser.cjs` で画面を検査できます。

ブロワ式の人工呼吸では、吸収剤のメーターを押すと、吸収装置側の管の入口を通るオレンジの粒を、バッグ経由・バッグ手前で折り返し・呼気側から直接の 3 経路に分けて表示します。開始からの通過回数で、吸収剤を交換しても累計を保ちます。入口から吸収剤までの距離があるため、実際に吸収した粒数とはずれます。使い切った後も同じ粒が再度通れば数えます。

`node tools/blower_audit.cjs` で初期設定の内訳を独立に検算し、`node tools/blower_audit.cjs --sweep` で各条件を乱数種 1〜12 で調べます。列の意味と実験条件は [ブロワ式の検証](docs/blower-audit.md) を参照してください。

「15呼吸の比較を見る」で、ブロワ式の吸収装置側に進む量を[256分割と連続流近似](docs/blower-precision.md)で比較できます。画面の粒数については[分岐時刻の選び方と検証結果](docs/blower-sampling.md)を参照してください。

ブロワ式の人工呼吸で「吸気中も循環」を選ぶと、Yピースから呼気側へ戻る流れを比較できます。例は `index.html?type=blower&phase=1.6&insp=1`。計算条件と注意点は[吸気中の循環の検証](docs/blower-inspiration.md)にまとめています。

「くわしく」の「余剰ガスはどこで分かれる？」で、ブロワ式の排出分岐を動かして流量別に比較できます。[機種資料との照合と計算条件](docs/blower-outlet.md) を参照してください。

「くわしく」の「ブロワ式で、呼気はどこへ向かう？」で、呼気側の管容量、バッグ内の混合方法、準備呼吸数を変えて比較できます。[呼気の行き先と計算条件](docs/blower-mixing.md) を参照してください。

「くわしく」の末尾にある「ブロワ式で、粒を小さくすると何が変わる？」では、管内の移送と供給時刻の影響を比較できます。計算条件、結果の読み方、表の再生成方法は [粒の細分化と新鮮ガスの到達](docs/blower-resolution.md) を参照してください。

| ファイル | 役割 |
|---|---|
| `src/scenes.py` | 場面（17）と言語（4）の一覧。場面や言語を足すときはここに書く |
| `src/figure_bellows.py`・`src/figure_piston.py`・`src/figure_reflector.py`・`src/figure_blower.py` | ベローズ式（上昇式）／ピストン式／ボリュームリフレクタ式／ブロワ（タービン）式の図（SVG）と粒の経路データを作る（`low`：低流量、`short`：不足（リフレクタ式のみ）、`manual`：用手換気、`en`：英語、`zh`：中国語（簡体字）、`tw`：中国語（繁体字・台湾）） |
| `src/palette.py`・`src/svg.py`・`src/parts.py`・`src/geometry.py`・`src/breath.py` | 4 つの方式の図で共通の、色、SVG の道具、部品（弁・バッグ・肺胞など）の描き方、折れ線の計算、呼吸の式 |
| `src/gas_supply.py`・`src/patient.py` | 4 つの方式の図で同じ部分：左半分のガス供給機構と気化器／回路内圧計・気管と肺胞・Y ピース・吸収装置 |
| `src/labels_ja.py`・`src/labels_en.py`・`src/labels_zh.py`・`src/labels_tw.py`・`src/labels.py` | 図の中の文字の日本語・英語・中国語（簡体字・繁体字）。4 言語で同じキーを使い、文字の大きさと位置も言語ごとに調整する。`labels.py` がキーで引き、過不足があるとビルドを止める |
| `src/sim_common.js`・`src/sim_bellows.js`・`src/sim_piston.js`・`src/sim_reflector.js`・`src/sim_blower.js` | 粒の動きのシミュレーション（ブラウザで動く）。共通の土台 `SimBase` と、方式ごとの回路のつながり |
| `src/sim_view.js`・`src/figures.js` | 粒を図に描く部分／ページに詰めた図を、表示するときに SVG へ戻す部分 |
| `src/build.py`・`src/build_page.py` | `build.sh` の中身。全部の図を作る／1 つの言語のページにまとめる |
| `src/page/` | ページの素材：見た目（`page.css`）、HTML（`top.html`・`bottom.html`）、操作（`page.js`）、部品の解説（`terms.js`）と画面の文（`text.js`）（日本語） |
| `src/page_ja.py`・`src/page_en.py`・`src/page_zh.py`・`src/page_tw.py` | ページの日本語・英語・中国語（簡体字・繁体字）の文。HTML の文は `page/*.html` の `{{キー}}` に入り、キーが 4 言語でそろっていないとビルドが止まる。部品の解説・場面の説明・使い方は、日本語版だけ `src/page/` にある |
| `tests/all.cjs` | `check.sh` の中身。下の検査をまとめて並行に動かす |
| `tests/check.js`・`tests/golden.cjs` | 1 つの場面の粒の動きの点検／粒の動きが基準値（`tests/golden.json`）から変わっていないことの照合。動きを意図して変えたときだけ `node tests/golden.cjs --write` で作り直す |
| `tests/words.cjs` | 4 言語のページで、文の項目の抜けや日本語の残りがないかの点検 |
| `tools/text_list.py` | ページに出る解説文をすべて Markdown に書き出す |

## 模式図としての注意

- 教育用の模式図です。臨床の判断や、実際の麻酔器の操作・点検に用いるものではありません。内容について保証はありません。
- 部品の形・位置・弁の構成は機種によって異なります。ピストン式は Dräger Fabius 型、ボリュームリフレクタ式は Getinge（Maquet）Flow-i 型の構成を参考にしていますが、特定のメーカーや機種とは関係ありません。
- ガスの量（粒の数）や時間、吸収剤の容量は、見やすさのために縮めたり整えたりした値です。実際の機種どうしの性能の比較ではありません。
- 配管とボンベの識別色は日本の規格に従っています（配管：O₂ 緑・空気 黄・N₂O 青、ボンベ：O₂ 黒・そのほか灰）。識別色は国によって違います。ISO の規格（欧州など。中国の配管も同じ）では、配管は O₂ 白・空気 黒と白・N₂O 青、医療用のボンベは胴が白で肩にガスの色（O₂ 白・N₂O 青・空気 黒と白）です。米国では、配管は O₂ 緑・空気 黄・N₂O 青、ボンベは O₂ 緑・N₂O 青です。台湾の医療用ボンベは、日本と同じく O₂ 黒です（医療用 CO₂ 緑・医療用笑気 孔雀青）。

## 更新記録

| 版 | 日付 | 主な変更 |
|---|---|---|
| 1.10 | 2026-12-26 | 「同じ時刻で比較」と「観察課題」を追加。ブロワ式では吸気中の循環を切り替え、経路別の粒数と15呼吸の集計を比較できます。再生中の粒と時刻表示の更新を減らし、描画を軽くしました。 ページの大きさを約 1/3 にして、開くまでの時間を短くしました。 |
| 1.9 | 2026-11-08 | 中国語（繁体字・台湾）版を追加。 |
| 1.8 | 2026-11-08 | 中国語（簡体字）版を追加。 |
| 1.7 | 2026-11-05 | 平林剛先生の提案で、換気中の吸収剤交換と回路のガス不足を「見どころ」に追加。 |
| 1.6 | 2026-11-05 | ブロワ（タービン）式を追加し、4 方式・全 17 場面に拡充。 |
| 1.5 | 2026-11-05 | スマートフォンでの図の拡大・移動と表示範囲の切り替えに対応。 |
| 1.4 | 2026-11-05 | 方式や場面を自動で切り替えながら違いを解説する「見どころ」ツアーを追加。 |
| 1.3 | 2026-11-04 | ボリュームリフレクタ式のガス供給の図を改め、新鮮ガスが不足する場面を追加。 |
| 1.2 | 2026-11-03〜04 | ボリュームリフレクタ式に用手換気の場面を追加。 |
| 1.1 | 2026-11-03 | ボリュームリフレクタ式の人工呼吸の場面を追加。 |
| 1.0 | 2026-11-02 | 上昇式ベローズとピストン式の 8 場面を日本語と英語で公開。 |

現在の版は [VERSION](VERSION)、個別の修正は [変更履歴](https://github.com/anesthesia-sims/circleflow/commits/main/) で確認できます。

## ライセンス

- **プログラム**（`src/`・`tests/`・`build.sh`・`check.sh`、`index.html` の中の HTML・CSS・JavaScript）：[MIT ライセンス](LICENSE)
- **図と文章**（スクリプトが描く図そのもの、`docs/` の画像、ページと README の説明文）：[クリエイティブ・コモンズ 表示 4.0 国際（CC BY 4.0）](LICENSE-CONTENT)

図や文章を使うときは、次のように出典を示してください。

> 朝元雅明（Masaaki Asamoto）「CircleFlow：麻酔器と呼吸回路のガスの流れ」CC BY 4.0. https://doi.org/10.5281/zenodo.24050136

論文や教材で引用するときは、`CITATION.cff` の書式も使えます（GitHub のリポジトリの画面の「Cite this repository」）。ソースの各版は Zenodo に保存してあります（DOI 10.5281/zenodo.24050136 はすべての版をまとめたもので、版ごとの DOI は Zenodo の記録の画面にあります）。

## 著作者

朝元雅明（Masaaki Asamoto）、麻酔科医。東京大学大学院医学系研究科 麻酔科学（[ORCID 0000-0002-0770-2860](https://orcid.org/0000-0002-0770-2860)・[researchmap](https://researchmap.jp/masaaki_asamoto)）

## 謝辞

帝京大学医学部附属溝口病院 麻酔科の平林剛先生から、呼吸回路と人工呼吸器の方式について助言をいただきました。内容の誤りは著者の責任です。

もし間違いに気づかれましたら、[GitHub の Issue](https://github.com/anesthesia-sims/circleflow/issues/new) へ投稿していただくか、メール（[masaaki.asamoto@gmail.com](mailto:masaaki.asamoto@gmail.com?subject=CircleFlow)）でご連絡をお願いします。

---

<a id="english"></a>

# CircleFlow: Gas Flow in the Anesthesia Machine and Breathing Circuit

[日本語](#japanese) ｜ **English** ｜ [简体中文](#chinese) ｜ [繁體中文](#traditional-chinese)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24050136.svg)](https://doi.org/10.5281/zenodo.24050136)

An educational simulator that shows the gas inside an anesthesia machine as individual moving particles. From the gas supply and vaporizers, through the circle breathing system, the ventilator, the patient's dead space and alveoli, the CO₂ absorber and the scavenging system, you can follow how gas moves during one breath (6 s) on a single page. It was made for clinical engineers, medical students and residents.

**Open the simulator**: https://anesthesia-sims.github.io/circleflow/en/ (English) ／ https://anesthesia-sims.github.io/circleflow/ (Japanese) ／ https://anesthesia-sims.github.io/circleflow/zh/ (Simplified Chinese) ／ https://anesthesia-sims.github.io/circleflow/zh-tw/ (Traditional Chinese, Taiwan)

![One breath with ascending bellows: drive gas pushes the bellows down during inspiration, and the bellows rises during expiration. Orange particles are gas containing CO₂](docs/demo-en.gif)

**Highlight videos (YouTube, captions, no sound)**: [How the ventilator delivers gas](https://youtu.be/kYbh_VpUiB4) · [How the vaporizers differ](https://youtu.be/WtTrybtloyg) · [The first gas back into the alveoli is the previous breath](https://youtu.be/oHWHcVxsrgY) · [Where fresh gas goes during expiration](https://youtu.be/_iGxRY1Niag) · [Fresh gas during inspiration and tidal volume](https://youtu.be/s3WvODqBXBs) · [How the absorbent is used up and changed](https://youtu.be/OVKeCcPuaiM) · [When the circuit runs short of gas](https://youtu.be/wp1ReGx1z4I). Playlist in 4 languages: https://www.youtube.com/playlist?list=PLbPGX6JSmBkk

## What you can do

- **Compare four ventilator types**: anesthesia ventilators are classified by where the gas is stored and what pushes it: bellows (double circuit; ascending or descending), piston (single circuit), blower/turbine (single circuit) and volume reflector. This page covers all four: the bellows (ascending; drive gas pushes the bellows down), the piston type (a motor drives the piston; with a fresh gas decoupling valve), the blower (turbine) type (a motor-driven radial fan inside the circuit creates the flow and pressure; no decoupling valve, and the gas supply is an electronically controlled gas mixer), and the volume reflector type (reflector gas, O₂, pushes the gas stored in a long tube with no membrane between them; the gas supply is electronically controlled gas modules with an injection vaporizer). Switch between them with the tabs.
- **See CO₂ by color**: black particles are gas without CO₂, orange particles are gas with CO₂ (exhaled gas). Particles pick up CO₂ in the alveoli and lose it in the CO₂ absorber. Gray particles are the reflector gas (O₂) of the volume reflector type, in direct contact with the patient-side gas.
- **Follow a particle**: click a particle to show its path as a red trail.
- **Watch the absorbent being used up**: as the absorbent takes up CO₂, its indicator changes from white to purple (time is compressed; speed up to 4× or 16×). Once it is exhausted, CO₂ returns to the inspiratory side (hardly at all in the scenes with high fresh gas flow). Press Replace for fresh absorbent. The bellows figure also shows, closed, the absorber bypass found on some machines (a channel around the absorber for changing the absorbent without stopping ventilation).
- **Switch scenes**: fresh gas (High / Low flow) and ventilation (Ventilator / Manual). With the volume reflector on the ventilator you can also choose Too low, where fresh gas is less than the patient's uptake and reflector gas (O₂) is seen entering the circuit. Together with the four types, there are 17 scenes. In manual ventilation you squeeze the reservoir bag, and excess gas leaves through the APL valve (the PEEP/APL valve on the volume reflector type).

![Manual ventilation (ascending bellows): left, inspiration as the bag is squeezed; right, expiration as the bag inflates and the APL valve opens](docs/screenshot-manual-en.png)

![Piston type, Exp 2: the piston descends and draws in bag gas and fresh gas](docs/screenshot-piston-en.png)

![Volume reflector, expiration: exhaled and fresh gas enter the reflector, and O₂ and the oldest gas at the far end leave through the PEEP/APL valve to the scavenging system](docs/screenshot-reflector-en.png)

![Blower (turbine) type, inspiration: the fan draws bag gas through the absorber; it joins the fresh gas and goes to the patient](docs/screenshot-blower-en.png)

## How to use

Just open `en/index.html` (English), `index.html` (Japanese), `zh/index.html` (Simplified Chinese) or `zh-tw/index.html` (Traditional Chinese, Taiwan) in a browser; no internet connection or other files are needed. A link next to the title switches languages. When the Japanese page is opened in a browser whose language is not Japanese, it shows a one-line notice pointing to the English version, or to the Simplified or Traditional Chinese version in a Chinese-language browser (it does not redirect).

The published pages count page views with Cloudflare Web Analytics (no cookies, no personally identifying data). Opening the file locally or a still frame (`?t=`) is not counted.

For beginners, the screen shows only the figure and the controls; explanations appear on top only when you ask for them.

- **How to use**: the How to use button (or the <kbd>?</kbd> key) starts a tour in which a finger moves over the screen and shows each control. It starts automatically the first time.
- **Highlights** covers 10 topics in 32 steps. Browse topics jumps to a section. Parts opens a description without having to tap a small label.
- **Compare at same time** pauses playback and keeps elapsed time when switching types. Exercise starts one second into piston inspiration to compare manual and mechanical ventilation. Restart scene clears tracking and absorbent changes in the current scene and pauses at zero.
- **Link to scene** shows a copyable link with the type, mode, flow and time within the first breath (e.g. `?type=pistonMan&phase=1`). Running totals and absorbent changes are excluded. Mechanical blower scenes also offer a link to the 15-breath comparison. File links require the same local path. Frame capture accepts `t` from 0 to 3600 seconds.
- **Click a part name**: names with a dotted underline zoom in on that part and explain what it does. Prev / Next follow the parts in the order the gas flows.
- **Time bar**: press the inspiration / expiration bar to stop at that moment and see what is happening.
- **Learn more**: the classification of anesthesia ventilators, how the four types differ, and details of absorbent use.
- **Embedding in another page**: use `<iframe src="https://anesthesia-sims.github.io/circleflow/en/" allowfullscreen>`. Inside an iframe the page reports its content height to the parent with `postMessage(['setHeight', heightInPx], '*')`; set the iframe height from that message and no inner scroll bar appears (the same convention as AnesSimulator on the University of Tokyo anesthesiology site; see the example below).
- **On a phone**: in portrait the page starts with the right half of the figure (the breathing circuit); All / Gas supply / Circuit switch the view. Pinch to zoom and drag to move the figure. Turn the phone sideways for a larger figure, and use Full screen to hide the browser bars (also handy for projecting in class).
- Space: play / pause; ← →: step 0.1 s; Esc: close an explanation or stop following a particle.
- Open `en/index.html?term=inspValve` to start with that part's explanation open (for linking from textbooks or slides; the names are the keys of `TERMS` in `src/page/terms.js`).
- Open `en/index.html?type=pistonMan&t=1.5` to get a still frame of that scene at that time (for video or figure capture). Scene names: `bellows`, `bellowsLow`, `bellowsMan`, `bellowsLowMan`, `piston`, `pistonLow`, `pistonMan`, `pistonLowMan`, `reflector`, `reflectorLow`, `reflectorShort`, `reflectorMan`, `reflectorLowMan`, `blower`, `blowerLow`, `blowerMan`, `blowerLowMan`.

Example for the parent page (paste as is into a WordPress Custom HTML block):

```html
<iframe id="circleflowFrame" src="https://anesthesia-sims.github.io/circleflow/en/" title="CircleFlow" style="width:100%;border:0;height:800px" allowfullscreen></iframe>
<script>window.addEventListener('message', function (e) {
  if (e.origin !== 'https://anesthesia-sims.github.io' || !Array.isArray(e.data) || e.data[0] !== 'setHeight') return;
  const frame = document.getElementById('circleflowFrame');
  if (!frame || e.source !== frame.contentWindow || !Number.isFinite(e.data[1])) return;
  frame.style.height = Math.max(400, Math.min(5000, e.data[1])) + 'px';
});</script>
```

## Building

Python scripts draw the figures (SVG) and the particle paths; JavaScript computes the particle motion in the browser. After editing `src/`, rebuild and check with:

```sh
./build.sh    # builds the 17 scenes in Japanese, English, Simplified and Traditional Chinese and writes index.html, en/index.html, zh/index.html and zh-tw/index.html (Python 3, standard library only)
./check.sh    # checks the particle motion in all 17 scenes (Node.js)
```

To release a new version, update `VERSION`, rebuild, and tag the commit (`v1.2.10`). In all four languages, summarize the main changes for users in one row per minor version. Update that row for release candidates and patches. Use 1.10.x for bug fixes and clearer explanations. Reserve new learning features and model extensions for 1.11.0. The Cloudflare Web Analytics token for counting page views is set in `src/build.py` (run `CIRCLEFLOW_CF_TOKEN= ./build.sh` to build without it; if you publish a copy, use your own token or leave it empty).

For each scene, `check.sh` reports that no particle leaves its tube, that rewinding reproduces the same state, the tidal volume (particles entering the alveoli per breath), and the breath at which the absorbent is used up. The checks include tidal particle counts, absorbent replacement, APL motion and paths across languages. Run `node tests/browser.cjs` with Playwright, Chromium and WebKit for UI checks.

| File | Purpose |
|---|---|
| `src/scenes.py` | The list of scenes (17) and languages (4). Add a scene or language here |
| `src/figure_bellows.py`, `src/figure_piston.py`, `src/figure_reflector.py`, `src/figure_blower.py` | Draw the figure (SVG) and particle paths for each ventilator type, bellows (ascending) / piston / volume reflector / blower (`low`: low flow, `short`: too low (reflector only), `manual`: manual ventilation, `en`: English labels, `zh`: Simplified Chinese labels, `tw`: Traditional Chinese labels) |
| `src/palette.py`, `src/svg.py`, `src/parts.py`, `src/geometry.py`, `src/breath.py` | Shared by the figures of all four types: colors, SVG helpers, part drawings (valves, bag, alveoli, …), polyline math, breathing equations |
| `src/gas_supply.py`, `src/patient.py` | Areas that look the same in all four types: gas supply and vaporizers (left half) / pressure gauge, trachea and alveoli, Y-piece, absorber |
| `src/labels_ja.py`, `src/labels_en.py`, `src/labels_zh.py`, `src/labels_tw.py`, `src/labels.py` | Figure labels in Japanese, English, Simplified and Traditional Chinese, under the same keys, with per-language size and position. `labels.py` looks them up by key and stops the build if the keys differ |
| `src/sim_common.js`, `src/sim_bellows.js`, `src/sim_piston.js`, `src/sim_reflector.js`, `src/sim_blower.js` | Particle simulation (runs in the browser): the shared base class `SimBase` and how each type's circuit is connected |
| `src/sim_view.js`, `src/figures.js` | Draws the particles / restores the packed figures to SVG when a scene is first shown |
| `src/build.py`, `src/build_page.py` | What `build.sh` runs: draws all the figures / combines them into the page for one language |
| `src/page/` | Page sources: styles (`page.css`), HTML (`top.html`, `bottom.html`), interaction (`page.js`), and the Japanese part explanations (`terms.js`) and UI text (`text.js`) |
| `src/page_ja.py`, `src/page_en.py`, `src/page_zh.py`, `src/page_tw.py` | Page text in Japanese, English, Simplified and Traditional Chinese. HTML text goes into the `{{key}}` slots in `page/*.html`; the build stops if the keys differ between languages. The Japanese part explanations, scene narration and tour are in `src/page/` |
| `tests/all.cjs` | What `check.sh` runs: all of the checks below, in parallel |
| `tests/check.js`, `tests/golden.cjs` | Particle check for one scene / checks that the particle motion still matches the recorded baseline (`tests/golden.json`). Run `node tests/golden.cjs --write` only after changing the motion on purpose |
| `tests/words.cjs` | For the pages in all four languages, checks for missing or untranslated page text |
| `tools/text_list.py` | Writes all explanation text shown on a page to Markdown |

## Notes on the schematic

- This is an educational schematic. It is not for clinical decisions or for operating or checking real anesthesia machines, and comes with no warranty.
- The shape and position of parts and the valve arrangement vary between machines. The piston type is modeled on the Dräger Fabius layout and the volume reflector type on the Getinge (Maquet) Flow-i, but neither is affiliated with any manufacturer or model.
- Gas volumes (number of particles), timing and absorbent capacity are scaled or adjusted for clarity; they do not compare the performance of real machines.
- Gas color codes follow Japanese standards (pipelines: O₂ green, air yellow, N₂O blue; cylinders: O₂ black, others gray). Color codes differ by country. Under ISO standards (used in Europe and elsewhere; China's pipelines use the same colors), pipelines are O₂ white, air black and white and N₂O blue, and medical cylinders have a white body with the gas color on the shoulder (O₂ white, N₂O blue, air black and white). In the US, pipelines are O₂ green, air yellow and N₂O blue, and cylinders are O₂ green and N₂O blue. In Taiwan, medical cylinders are O₂ black as in Japan (medical CO₂ green, medical N₂O peacock blue).

## Changelog

| Version | Date | Highlights |
|---|---|---|
| 1.10 | 2026-12-26 | Added scene comparisons at the same time point, an exercise, and controls to toggle inspiratory circulation and compare route totals and 15-breath estimates in blower mode. Reduced redundant updates to particles and the time display during playback. Cut the page size to about one third so that it opens faster. |
| 1.9 | 2026-11-08 | Added Traditional Chinese (Taiwan). |
| 1.8 | 2026-11-08 | Added Simplified Chinese. |
| 1.7 | 2026-11-05 | At Dr. Go Hirabayashi’s suggestion, added absorbent changes during ventilation and gas shortages in the circuit to Highlights. |
| 1.6 | 2026-11-05 | Added the blower (turbine) type, bringing the total to 17 scenes across four types. |
| 1.5 | 2026-11-05 | Added pinch zoom, panning and a choice of views on phones. |
| 1.4 | 2026-11-05 | Added the Highlights tour, which switches between scenes to compare ventilator types. |
| 1.3 | 2026-11-04 | Revised the gas supply diagram for the volume reflector and added a scene with insufficient fresh gas. |
| 1.2 | 2026-11-03 to 04 | Added manual ventilation scenes for the volume reflector. |
| 1.1 | 2026-11-03 | Added mechanical ventilation scenes for the volume reflector. |
| 1.0 | 2026-11-02 | Released eight scenes in Japanese and English for the ascending bellows and piston types. |

See the [current version](VERSION) and [commit history](https://github.com/anesthesia-sims/circleflow/commits/main/) for details.

## License

- **Code** (`src/`, `tests/`, `build.sh`, `check.sh`, and the HTML, CSS and JavaScript in the pages): [MIT License](LICENSE)
- **Figures and text** (the figures drawn by the scripts, the images in `docs/`, and the explanatory text of the pages and this README): [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-CONTENT)

When you use the figures or text, please credit them as:

> Masaaki Asamoto, "CircleFlow: Gas Flow in the Anesthesia Machine and Breathing Circuit", CC BY 4.0. https://doi.org/10.5281/zenodo.24050136

To cite it in papers or teaching materials, you can also use `CITATION.cff` ("Cite this repository" on the GitHub repository page). Each release is archived on Zenodo (DOI 10.5281/zenodo.24050136 covers all versions; each version's DOI is listed on the Zenodo record page).

## Author

Masaaki Asamoto (朝元雅明), anesthesiologist, Department of Anesthesiology, Graduate School of Medicine, The University of Tokyo ([ORCID 0000-0002-0770-2860](https://orcid.org/0000-0002-0770-2860), [researchmap](https://researchmap.jp/masaaki_asamoto?lang=en))

## Acknowledgments

We thank Dr. Go Hirabayashi (Department of Anesthesiology, Teikyo University School of Medicine Hospital Mizonokuchi) for advice on the breathing circuit and ventilator types. Any errors are the author's own.

If you notice a mistake, please report it on [GitHub Issues](https://github.com/anesthesia-sims/circleflow/issues/new) or by email ([masaaki.asamoto@gmail.com](mailto:masaaki.asamoto@gmail.com?subject=CircleFlow)).

---

<a id="chinese"></a>

# CircleFlow：麻醉机与呼吸回路中的气体流动

[日本語](#japanese) ｜ [English](#english) ｜ **简体中文** ｜ [繁體中文](#traditional-chinese)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24050136.svg)](https://doi.org/10.5281/zenodo.24050136)

这是一个教学用模拟器，用一个个移动的粒子来显示麻醉机内流动的气体。从供气系统、蒸发器，到循环式呼吸回路（circle system）、呼吸机、患者的死腔和肺泡、二氧化碳吸收罐、废气清除系统，可以在一个页面上追踪一次呼吸（6 秒）期间气体的运动。供临床工程师、医学生、住院医师等学习使用。

**打开页面**：https://anesthesia-sims.github.io/circleflow/zh/ （简体中文）／ https://anesthesia-sims.github.io/circleflow/ （日本語）／ https://anesthesia-sims.github.io/circleflow/en/ （English）／ https://anesthesia-sims.github.io/circleflow/zh-tw/ （繁體中文）

![风箱式（上升式）的一次呼吸：吸气时驱动气体把风箱向下压，呼气时风箱上升。橙色粒子为含 CO₂ 的气体](docs/demo-zh.gif)

**看点视频（YouTube，字幕解说，无声）**：[送气的机制](https://youtu.be/1jT6aV-9gXY)、[蒸发器的区别](https://youtu.be/G5jntfZQ1JI)、[吸气开始时先回去的是上一次的呼出气](https://youtu.be/T1aONVGZo4I)、[呼气期新鲜气体的去向](https://youtu.be/Ej0VHtF9ks0)、[吸气期的新鲜气体与潮气量](https://youtu.be/jeVvQ8mgX3Q)、[吸收剂的消耗与更换](https://youtu.be/7bVceWcUe5I)、[回路中气体不足时](https://youtu.be/yVUNvxxHue0)。4 种语言的播放列表 https://www.youtube.com/playlist?list=PLbPGX6JSmBkk

## 功能

- **比较 4 种类型**：麻醉机的呼吸机按储存气体的位置和推动气体的力量，可分为风箱式（双回路，有上升式和下降式）、活塞式（单回路）、鼓风机（涡轮）式（单回路）和容量反射器式。本页面可用标签页切换比较：风箱式（上升式，驱动气体把风箱向下压）、活塞式（电机驱动活塞，带新鲜气体隔离阀）、鼓风机（涡轮）式（电机驱动的径向风扇在回路中产生气流和压力；没有隔离阀，供气为电子控制的气体混合器）、容量反射器式（反射器气体（O₂）在没有隔膜的情况下推出储存在长管中的气体；供气为电子控制的气体模块和注射式蒸发器）。
- **用颜色看含 CO₂ 的气体**：黑色粒子是不含 CO₂ 的气体，橙色粒子是含 CO₂ 的气体（呼出气）。气体在肺泡获得 CO₂，通过二氧化碳吸收罐时 CO₂ 被除去。灰色粒子是容量反射器式的反射器气体（O₂），它与患者侧的气体之间没有隔膜而直接接触。
- **追踪粒子**：点击粒子，会用红色足迹显示该粒子经过的路径。
- **观察吸收剂的消耗**：吸收了 CO₂ 的吸收剂，其指示剂颜色由白变紫（时间经过压缩显示，可用 4 倍、16 倍快进）。用尽后 CO₂ 会回到吸气侧（新鲜气体高流量的场景中几乎不会回来）。点击“更换”可换上新的吸收剂。风箱式的图中以关闭状态画出了部分机型所具有的吸收罐旁路（为不停止通气而更换吸收剂的绕行通路）。
- **切换场景**：可以切换新鲜气体（高流量／低流量）和通气方式（机械通气／手动通气）。容量反射器式的机械通气中还可以选择新鲜气体少于患者摄取量的“不足”，可以看到反射器气体（O₂）进入回路。加上类型，共有 17 个场景。手动通气时用手挤压储气囊进行通气，多余气体经 APL 阀（容量反射器式为 PEEP/APL 阀）排出。

![手动通气（风箱式（上升式））：左为吸气时用手挤压储气囊，右为呼气时储气囊膨胀、APL 阀开启](docs/screenshot-manual-zh.png)

![活塞式的呼气②：活塞下行，吸入储气囊内的气体和新鲜气体](docs/screenshot-piston-zh.png)

![容量反射器式的呼气：呼出气和新鲜气体进入反射器，远端的 O₂ 和旧气体经 PEEP/APL 阀排至废气清除系统](docs/screenshot-reflector-zh.png)

![鼓风机（涡轮）式的吸气：风扇经吸收罐抽取储气囊内的气体，与新鲜气体汇合后送往患者](docs/screenshot-blower-zh.png)

## 使用方法

用浏览器打开 `zh/index.html` 即可运行（不需要联网，也不需要其他文件）。日文版为 `index.html`，英文版为 `en/index.html`，繁体中文（台湾）版为 `zh-tw/index.html`，可通过标题旁的链接切换。日文版在浏览器语言不是日语时，会用一行提示介绍英文版（中文浏览器则介绍简体或繁体中文版），不会自动跳转。

公开页面使用 Cloudflare Web Analytics 统计浏览量（不使用 cookie，不收集可识别个人的信息）。以文件形式打开或打开静止画面（`?t=`）时不统计。

为了方便初学者，画面上只放图和操作，说明在需要时叠加显示。

- **使用说明**：点击“使用说明”按钮（或按 <kbd>?</kbd> 键），画面上会有手指移动，依次演示操作。第一次打开时会自动显示
- **看点**包含 10 个主题、32 步。可按主题查看，也可从部件列表打开说明。
- **在同一时刻比较**会暂停播放并在切换类型时保留时间。观察练习从活塞式吸气第 1 秒开始，比较机械通气和手动通气。重新开始此场景可清除当前场景的追踪和吸收剂更换记录，在 0 秒暂停。
- **场景链接**可复制类型、通气方式、流量和第一次呼吸内的时刻（如 `?type=pistonMan&phase=1`），不含累计值和更换记录。鼓风机式机械通气还提供前15次呼吸的比较表链接。本地链接需要相同的文件路径。截帧参数 `t` 的范围为 0 至 3600 秒。
- **点击部件名称**：点击带点状下划线的名称，会放大该部件并简要说明其作用。可用“上一个・下一个”按气体流动的顺序浏览部件
- **时间条**：点击吸气、呼气的时间条，会停在该时刻并说明此时发生的情况
- **详细说明**：呼吸机的分类与 4 种类型的比较、吸收剂消耗的详细说明
- **嵌入其他页面**：可用 `<iframe src="https://anesthesia-sims.github.io/circleflow/zh/" allowfullscreen>` 嵌入。在 iframe 中，页面会用 `postMessage(['setHeight', 高度(px)], '*')` 把内容高度通知父页面，父页面接收后调整 iframe 的高度，就不会出现纵向滚动条（接收方法见下例）
- **智能手机**：竖屏时从图的右半部分（呼吸回路）开始显示，可用“全图・供气・呼吸回路”切换显示范围。可用两指放大、单指拖动图。横屏时图显示得更大，“全屏”可以去掉浏览器边框（也适合学习会投影）
- 空格键：播放／暂停
- ← →：每次前进或后退 0.1 秒
- Esc：关闭说明／停止追踪粒子
- 用 `zh/index.html?term=inspValve` 这样的地址打开，会直接显示该部件的说明（用于从教科书或幻灯片直接链接到部件。名称为 `src/page/terms.js` 中 `TERMS` 的键）
- 用 `zh/index.html?type=pistonMan&t=1.5` 这样的地址打开，会显示该场景在该时刻的静止画面（用于视频或截取图片）。场景名称为 `bellows`・`bellowsLow`・`bellowsMan`・`bellowsLowMan`・`piston`・`pistonLow`・`pistonMan`・`pistonLowMan`・`reflector`・`reflectorLow`・`reflectorShort`・`reflectorMan`・`reflectorLowMan`・`blower`・`blowerLow`・`blowerMan`・`blowerLowMan`。

父页面的接收示例（可直接粘贴到 WordPress 的“自定义 HTML”区块）：

```html
<iframe id="circleflowFrame" src="https://anesthesia-sims.github.io/circleflow/zh/" title="CircleFlow" style="width:100%;border:0;height:800px" allowfullscreen></iframe>
<script>window.addEventListener('message', function (e) {
  if (e.origin !== 'https://anesthesia-sims.github.io' || !Array.isArray(e.data) || e.data[0] !== 'setHeight') return;
  const frame = document.getElementById('circleflowFrame');
  if (!frame || e.source !== frame.contentWindow || !Number.isFinite(e.data[1])) return;
  frame.style.height = Math.max(400, Math.min(5000, e.data[1])) + 'px';
});</script>
```

## 重新生成

图（SVG）和粒子的路径数据由 Python 脚本生成，粒子的运动在浏览器中由 JavaScript 计算。修改 `src/` 后，用以下两条命令重新生成并检查。

```sh
./build.sh    # 在 build/ 中用日文、英文、简体中文和繁体中文生成 17 个场景的图和路径数据，并合成 index.html・en/index.html・zh/index.html・zh-tw/index.html（Python 3，仅用标准库）
./check.sh    # 检查 17 个场景的粒子运动（Node.js）
```

发布新版本时，修改 `VERSION` 后重新生成，并打上 git 标签（`v1.2.10` 的形式）。四种语言的“更新记录”按次版本各用一行概括主要变化。候选版和修订版沿用同一行。1.10.x 用于修复问题和改进说明，1.11.0 用于新增学习功能和扩展模型。统计浏览量用的 Cloudflare Web Analytics 令牌写在 `src/build.py` 中（用 `CIRCLEFLOW_CF_TOKEN= ./build.sh` 可生成不统计的版本；复制后公开时，请换成自己的令牌或留空）。

`check.sh` 对每个场景显示：粒子没有跑出管道、倒回后状态相同、潮气量（每次呼吸进入肺泡的粒子数）、吸收剂用尽前的呼吸次数。 另检查潮气量粒子数、吸收剂更换、APL 阀和四种语言的路径。可用 Playwright（Chromium、WebKit）运行 `node tests/browser.cjs` 检查界面。

| 文件 | 作用 |
|---|---|
| `src/scenes.py` | 场景（17 个）和语言（4 种）的一览。增加场景或语言时写在这里 |
| `src/figure_bellows.py`・`src/figure_piston.py`・`src/figure_reflector.py`・`src/figure_blower.py` | 生成风箱式（上升式）／活塞式／容量反射器式／鼓风机（涡轮）式的图（SVG）和粒子路径数据（`low`：低流量，`short`：不足（仅容量反射器式），`manual`：手动通气，`en`：英文，`zh`：简体中文，`tw`：繁体中文） |
| `src/palette.py`・`src/svg.py`・`src/parts.py`・`src/geometry.py`・`src/breath.py` | 四种类型的图共用的颜色、SVG 工具、部件（阀、储气囊、肺泡等）的画法、折线计算、呼吸公式 |
| `src/gas_supply.py`・`src/patient.py` | 四种类型的图中相同的部分：左半部的供气系统和蒸发器／回路压力表、气管和肺泡、Y 形接头、吸收罐 |
| `src/labels_ja.py`・`src/labels_en.py`・`src/labels_zh.py`・`src/labels_tw.py`・`src/labels.py` | 图中的日文、英文、中文（简体・繁体）文字。四种语言使用相同的键，字号和位置也按语言调整。`labels.py` 按键查找，键不一致时停止生成 |
| `src/sim_common.js`・`src/sim_bellows.js`・`src/sim_piston.js`・`src/sim_reflector.js`・`src/sim_blower.js` | 粒子运动的模拟（在浏览器中运行）：共用的基类 `SimBase` 和各类型回路的连接方式 |
| `src/sim_view.js`・`src/figures.js` | 把粒子画到图上／首次显示场景时把压缩在页面中的图还原为 SVG |
| `src/build.py`・`src/build_page.py` | `build.sh` 的内容：生成全部的图／合成一种语言的页面 |
| `src/page/` | 页面的素材：样式（`page.css`）、HTML（`top.html`・`bottom.html`）、操作（`page.js`）、部件说明（`terms.js`）和画面文字（`text.js`）（日文） |
| `src/page_ja.py`・`src/page_en.py`・`src/page_zh.py`・`src/page_tw.py` | 页面的日文、英文、中文（简体・繁体）文字。HTML 中的文字填入 `page/*.html` 的 `{{键}}` 处；四种语言的键不一致时生成会停止。部件说明、场景说明和使用说明的日文版在 `src/page/` 中 |
| `tests/all.cjs` | `check.sh` 的内容：并行运行以下检查 |
| `tests/check.js`・`tests/golden.cjs` | 检查一个场景的粒子运动／核对粒子运动与基准值（`tests/golden.json`）一致。只有在有意改变运动时才用 `node tests/golden.cjs --write` 重新生成 |
| `tests/words.cjs` | 检查页面文字有无遗漏或残留日文 |
| `tools/text_list.py` | 把页面上的全部说明文字输出为 Markdown |

## 示意图的注意事项

- 本图为教学用示意图，不用于临床判断，也不用于实际麻醉机的操作或检查。对内容不作任何保证。
- 部件的形状、位置和阀的构成因机型而异。活塞式参考 Dräger Fabius 型，鼓风机式参考 Dräger Perseus 型，容量反射器式参考 Getinge（Maquet）Flow-i 型的构成，但与特定厂商或机型无关。
- 气体的量（粒子数）、时间和吸收剂的容量都是为了便于观看而缩小或调整过的数值，并非实际机型之间的性能比较。
- 管道和气瓶的识别色采用日本的标准（管道：O₂ 绿、空气 黄、N₂O 蓝；气瓶：O₂ 黑、其他灰）。识别色因国家而异。中国的医用气体管道与 ISO 标准相同（GB 50751：O₂ 白、空气 黑白、N₂O 蓝），气瓶按 GB/T 7144（O₂ 淡蓝、空气 黑）。ISO 32 的医用气瓶为白色瓶身、肩部涂气体颜色（O₂ 白、N₂O 蓝、空气 黑白）。美国的管道为 O₂ 绿、空气 黄、N₂O 蓝，气瓶为 O₂ 绿、N₂O 蓝。台湾的医用气瓶与日本相同，O₂ 为黑色（医用二氧化碳 绿、医用笑气 孔雀蓝）。

## 更新记录

| 版本 | 日期 | 主要变化 |
|---|---|---|
| 1.10 | 2026-12-26 | 新增“在同一时刻比较”和“观察练习”。鼓风机式可切换吸气时的循环，并查看各路径粒子数和前15次呼吸的比较表。减少播放时粒子和时间显示的重复更新，降低渲染开销。页面大小减到约三分之一，打开更快。 |
| 1.9 | 2026-11-08 | 新增中文（繁体・台湾）版。 |
| 1.8 | 2026-11-08 | 新增中文（简体）版。 |
| 1.7 | 2026-11-05 | 根据平林刚医生的建议，在“看点”中加入通气期间更换吸收剂和回路气体不足的说明。 |
| 1.6 | 2026-11-05 | 新增鼓风机（涡轮）式，共 4 种类型、17 个场景。 |
| 1.5 | 2026-11-05 | 支持在智能手机上缩放、拖动示意图和切换显示范围。 |
| 1.4 | 2026-11-05 | 新增“看点”导览，自动切换类型和场景，展示各类型的差异。 |
| 1.3 | 2026-11-04 | 更新容量反射器式的供气图，新增新鲜气体不足的场景。 |
| 1.2 | 2026-11-03〜04 | 新增容量反射器式的手动通气场景。 |
| 1.1 | 2026-11-03 | 新增容量反射器式的机械通气场景。 |
| 1.0 | 2026-11-02 | 发布日文版和英文版，包含上升式风箱和活塞式的 8 个场景。 |

当前版本见 [VERSION](VERSION)，具体修改见[提交历史](https://github.com/anesthesia-sims/circleflow/commits/main/)。

## 许可

- **程序**（`src/`・`tests/`・`build.sh`・`check.sh`，以及 `index.html` 中的 HTML・CSS・JavaScript）：[MIT 许可](LICENSE)
- **图和文字**（脚本绘制的图本身、`docs/` 中的图片、页面和 README 的说明文字）：[知识共享 署名 4.0 国际（CC BY 4.0）](LICENSE-CONTENT)

使用图或文字时，请按如下方式注明出处。

> 朝元雅明（Masaaki Asamoto），《CircleFlow：麻醉机与呼吸回路中的气体流动》，CC BY 4.0. https://doi.org/10.5281/zenodo.24050136

在论文或教材中引用时，也可以使用 `CITATION.cff` 的格式（GitHub 仓库页面上的“Cite this repository”）。各版本的源代码存档于 Zenodo（DOI 10.5281/zenodo.24050136 涵盖所有版本，各版本的 DOI 见 Zenodo 记录页面）。

## 作者

朝元雅明（Masaaki Asamoto），麻醉科医生，东京大学大学院医学系研究科 麻醉科学（[ORCID 0000-0002-0770-2860](https://orcid.org/0000-0002-0770-2860)，[researchmap](https://researchmap.jp/masaaki_asamoto?lang=en)）

## 致谢

感谢帝京大学医学部附属沟口医院麻醉科的平林刚医生在呼吸回路和呼吸机类型方面提供的建议。内容中的错误由作者负责。

如发现错误，请在 [GitHub Issues](https://github.com/anesthesia-sims/circleflow/issues/new) 中提出，或发送电子邮件（[masaaki.asamoto@gmail.com](mailto:masaaki.asamoto@gmail.com?subject=CircleFlow)）联系。

---

<a id="traditional-chinese"></a>

# CircleFlow：麻醉機與呼吸迴路中的氣體流動

[日本語](#japanese) ｜ [English](#english) ｜ [简体中文](#chinese) ｜ **繁體中文**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24050136.svg)](https://doi.org/10.5281/zenodo.24050136)

這是一個教學用模擬器，以一顆顆移動的粒子呈現麻醉機內流動的氣體。從供氣系統、揮發器，到循環式呼吸迴路（circle system）、呼吸器、病人的死腔與肺泡、二氧化碳吸收罐、廢氣排除系統，可以在一個頁面上追蹤一次呼吸（6 秒）期間氣體的移動。供臨床工程師、醫學生、住院醫師等學習使用。

**開啟頁面**：https://anesthesia-sims.github.io/circleflow/zh-tw/ （繁體中文）／ https://anesthesia-sims.github.io/circleflow/ （日本語）／ https://anesthesia-sims.github.io/circleflow/en/ （English）／ https://anesthesia-sims.github.io/circleflow/zh/ （简体中文）

![風箱式（上升式）的一次呼吸：吸氣時驅動氣體把風箱向下壓，吐氣時風箱上升。橙色粒子為含 CO₂ 的氣體](docs/demo-tw.gif)

**重點影片（YouTube，字幕解說，無聲）**：[送氣的機制](https://youtu.be/Ds_UqghfZiE)、[揮發器的差異](https://youtu.be/zEw3NsTKOqs)、[吸氣開始時先回去的是上一次的吐氣](https://youtu.be/jOffN9Kklhg)、[吐氣期新鮮氣體的去向](https://youtu.be/XBRrUSCCSTs)、[吸氣期的新鮮氣體與潮氣容積](https://youtu.be/TjJxKgGH3dU)、[吸收劑的消耗與更換](https://youtu.be/6Y7V59dTgTQ)、[迴路中氣體不足時](https://youtu.be/pr1Sh_6a9EI)。4 種語言的播放清單 https://www.youtube.com/playlist?list=PLbPGX6JSmBkk

## 功能

- **比較 4 種類型**：麻醉機的呼吸器依儲存氣體的位置與推動氣體的力量，可分為風箱式（雙迴路，有上升式與下降式）、活塞式（單迴路）、鼓風機（渦輪）式（單迴路）與容積反射器式。本頁面可用分頁切換比較：風箱式（上升式，驅動氣體把風箱往下壓）、活塞式（馬達驅動活塞，具新鮮氣體隔離閥）、鼓風機（渦輪）式（馬達驅動的徑向風扇在迴路中產生氣流與壓力；沒有隔離閥，供氣為電子控制的氣體混合器）、容積反射器式（反射器氣體（O₂）在沒有隔膜的情況下推出儲存在長管中的氣體；供氣為電子控制的氣體模組與注射式揮發器）。
- **用顏色看含 CO₂ 的氣體**：黑色粒子是不含 CO₂ 的氣體，橙色粒子是含 CO₂ 的氣體（吐氣）。氣體在肺泡獲得 CO₂，通過二氧化碳吸收罐時 CO₂ 被移除。灰色粒子是容積反射器式的反射器氣體（O₂），它與病人側的氣體之間沒有隔膜而直接接觸。
- **追蹤粒子**：點選粒子，會以紅色足跡顯示該粒子經過的路徑。
- **觀察吸收劑的消耗**：吸收了 CO₂ 的吸收劑，其指示劑顏色會由白變紫（時間經過壓縮顯示，可用 4 倍、16 倍快轉）。耗盡後 CO₂ 會回到吸氣側（新鮮氣體高流量的情境中幾乎不會回來）。點選「更換」可換上新的吸收劑。風箱式的圖中以關閉狀態畫出部分機型具有的吸收罐旁路（為了不中斷通氣而更換吸收劑的繞行通路）。
- **切換情境**：可以切換新鮮氣體（高流量／低流量）與通氣方式（機械通氣／手動通氣）。容積反射器式的機械通氣中還可以選擇新鮮氣體少於病人攝取量的「不足」，可以看到反射器氣體（O₂）進入迴路。加上類型，共有 17 個情境。手動通氣時以手擠壓呼吸袋進行通氣，多餘氣體經 APL 閥（容積反射器式為 PEEP/APL 閥）排出。

![手動通氣（風箱式（上升式））：左為吸氣時以手擠壓呼吸袋，右為吐氣時呼吸袋膨脹、APL 閥開啟](docs/screenshot-manual-tw.png)

![活塞式的吐氣②：活塞下行，吸入呼吸袋內的氣體與新鮮氣體](docs/screenshot-piston-tw.png)

![容積反射器式的吐氣：吐氣與新鮮氣體進入反射器，遠端的 O₂ 與舊氣體經 PEEP/APL 閥排至廢氣排除系統](docs/screenshot-reflector-tw.png)

![鼓風機（渦輪）式的吸氣：風扇經吸收罐抽取呼吸袋內的氣體，與新鮮氣體匯合後送往病人](docs/screenshot-blower-tw.png)

## 使用方法

用瀏覽器開啟 `zh-tw/index.html` 即可執行（不需要連網，也不需要其他檔案）。日文版為 `index.html`，英文版為 `en/index.html`，簡體中文版為 `zh/index.html`，可透過標題旁的連結切換。日文版在瀏覽器語言不是日語時，會以一行提示介紹英文版（中文瀏覽器則介紹簡體或繁體中文版），不會自動跳轉。

公開頁面使用 Cloudflare Web Analytics 統計瀏覽量（不使用 cookie，不蒐集可識別個人的資訊）。以檔案形式開啟或開啟靜止畫面（`?t=`）時不統計。

為了方便初學者，畫面上只放圖與操作，說明在需要時才疊加顯示。

- **使用說明**：點選「使用說明」按鈕（或按 <kbd>?</kbd> 鍵），畫面上會有手指移動，依序示範操作。第一次開啟時會自動顯示
- **重點**包含 10 個主題、32 步。可依主題查看，也可從零件清單開啟說明。
- **在同一時刻比較**會暫停播放並在切換類型時保留時間。觀察練習從活塞式吸氣第 1 秒開始，比較機械通氣與手動通氣。重新開始此情境可清除目前情境的追蹤與吸收劑更換紀錄，在 0 秒暫停。
- **情境連結**可複製類型、通氣方式、流量與第一次呼吸內的時刻（如 `?type=pistonMan&phase=1`），不含累計值與更換紀錄。鼓風機式機械通氣另提供前15次呼吸的比較表連結。本機連結需要相同的檔案路徑。擷取畫面參數 `t` 的範圍為 0 至 3600 秒。
- **點選部件名稱**：點選帶有點狀底線的名稱，會放大該部件並簡要說明其作用。可用「上一個・下一個」依氣體流動的順序瀏覽部件
- **時間軸**：點選吸氣、吐氣的時間軸，會停在該時刻並說明此時發生的情況
- **詳細說明**：呼吸器的分類與 4 種類型的比較、吸收劑消耗的詳細說明
- **嵌入其他頁面**：可用 `<iframe src="https://anesthesia-sims.github.io/circleflow/zh-tw/" allowfullscreen>` 嵌入。在 iframe 中，頁面會以 `postMessage(['setHeight', 高度(px)], '*')` 把內容高度通知父頁面，父頁面接收後調整 iframe 的高度，就不會出現垂直捲軸（接收方法見下例）
- **智慧型手機**：直向時從圖的右半部（呼吸迴路）開始顯示，可用「全圖・供氣・呼吸迴路」切換顯示範圍。可用兩指放大、單指拖曳圖。橫向時圖顯示得更大，「全螢幕」可以去掉瀏覽器邊框（也適合讀書會投影）
- 空白鍵：播放／暫停
- ← →：每次前進或後退 0.1 秒
- Esc：關閉說明／停止追蹤粒子
- 以 `zh-tw/index.html?term=inspValve` 這樣的網址開啟，會直接顯示該部件的說明（用於從教科書或投影片直接連結到部件。名稱為 `src/page/terms.js` 中 `TERMS` 的鍵）
- 以 `zh-tw/index.html?type=pistonMan&t=1.5` 這樣的網址開啟，會顯示該情境在該時刻的靜止畫面（用於影片或擷取圖片）。情境名稱為 `bellows`・`bellowsLow`・`bellowsMan`・`bellowsLowMan`・`piston`・`pistonLow`・`pistonMan`・`pistonLowMan`・`reflector`・`reflectorLow`・`reflectorShort`・`reflectorMan`・`reflectorLowMan`・`blower`・`blowerLow`・`blowerMan`・`blowerLowMan`。

父頁面的接收範例（可直接貼到 WordPress 的「自訂 HTML」區塊）：

```html
<iframe id="circleflowFrame" src="https://anesthesia-sims.github.io/circleflow/zh-tw/" title="CircleFlow" style="width:100%;border:0;height:800px" allowfullscreen></iframe>
<script>window.addEventListener('message', function (e) {
  if (e.origin !== 'https://anesthesia-sims.github.io' || !Array.isArray(e.data) || e.data[0] !== 'setHeight') return;
  const frame = document.getElementById('circleflowFrame');
  if (!frame || e.source !== frame.contentWindow || !Number.isFinite(e.data[1])) return;
  frame.style.height = Math.max(400, Math.min(5000, e.data[1])) + 'px';
});</script>
```

## 重新產生

圖（SVG）與粒子的路徑資料由 Python 指令碼產生，粒子的運動則在瀏覽器中由 JavaScript 計算。修改 `src/` 後，以下列兩條指令重新產生並檢查。

```sh
./build.sh    # 在 build/ 中以日文、英文、簡體中文與繁體中文產生 17 個情境的圖與路徑資料，並合成 index.html・en/index.html・zh/index.html・zh-tw/index.html（Python 3，僅用標準函式庫）
./check.sh    # 檢查 17 個情境的粒子運動（Node.js）
```

發布新版本時，修改 `VERSION` 後重新產生，並加上 git 標籤（`v1.2.10` 的形式）。四種語言的「更新紀錄」按次版本各用一列概述主要變更。候選版與修訂版沿用同一列。1.10.x 用於修正問題與改進說明，1.11.0 用於新增學習功能與擴充模型。統計瀏覽量用的 Cloudflare Web Analytics 權杖寫在 `src/build.py` 中（以 `CIRCLEFLOW_CF_TOKEN= ./build.sh` 可產生不統計的版本；複製後公開時，請換成自己的權杖或留空）。

`check.sh` 會對每個情境顯示：粒子沒有跑出管路、倒轉後狀態相同、潮氣容積（每次呼吸進入肺泡的粒子數）、吸收劑耗盡前的呼吸次數。 另檢查潮氣容積粒子數、吸收劑更換、APL 閥與四種語言的路徑。可用 Playwright（Chromium、WebKit）執行 `node tests/browser.cjs` 檢查介面。

| 檔案 | 作用 |
|---|---|
| `src/scenes.py` | 情境（17 個）與語言（4 種）的一覽。增加情境或語言時寫在這裡 |
| `src/figure_bellows.py`・`src/figure_piston.py`・`src/figure_reflector.py`・`src/figure_blower.py` | 產生風箱式（上升式）／活塞式／容積反射器式／鼓風機（渦輪）式的圖（SVG）與粒子路徑資料（`low`：低流量，`short`：不足（僅容積反射器式），`manual`：手動通氣，`en`：英文，`zh`：簡體中文，`tw`：繁體中文） |
| `src/palette.py`・`src/svg.py`・`src/parts.py`・`src/geometry.py`・`src/breath.py` | 四種類型的圖共用的顏色、SVG 工具、部件（閥、呼吸袋、肺泡等）的畫法、折線計算、呼吸公式 |
| `src/gas_supply.py`・`src/patient.py` | 四種類型的圖中相同的部分：左半部的供氣系統與蒸發器／迴路壓力表、氣管與肺泡、Y 形接頭、吸收罐 |
| `src/labels_ja.py`・`src/labels_en.py`・`src/labels_zh.py`・`src/labels_tw.py`・`src/labels.py` | 圖中的日文、英文、中文（簡體・繁體）文字。四種語言使用相同的鍵，字級與位置也依語言調整。`labels.py` 依鍵查找，鍵不一致時停止產生 |
| `src/sim_common.js`・`src/sim_bellows.js`・`src/sim_piston.js`・`src/sim_reflector.js`・`src/sim_blower.js` | 粒子運動的模擬（在瀏覽器中執行）：共用的基底類別 `SimBase` 與各類型迴路的連接方式 |
| `src/sim_view.js`・`src/figures.js` | 把粒子畫到圖上／首次顯示情境時把壓縮在頁面中的圖還原為 SVG |
| `src/build.py`・`src/build_page.py` | `build.sh` 的內容：產生全部的圖／合成一種語言的頁面 |
| `src/page/` | 頁面的素材：樣式（`page.css`）、HTML（`top.html`・`bottom.html`）、操作（`page.js`）、部件說明（`terms.js`）與畫面文字（`text.js`）（日文） |
| `src/page_ja.py`・`src/page_en.py`・`src/page_zh.py`・`src/page_tw.py` | 頁面的日文、英文、中文（簡體・繁體）文字。HTML 中的文字填入 `page/*.html` 的 `{{鍵}}` 處；四種語言的鍵不一致時產生會停止。部件說明、情境說明與使用說明的日文版在 `src/page/` 中 |
| `tests/all.cjs` | `check.sh` 的內容：平行執行以下檢查 |
| `tests/check.js`・`tests/golden.cjs` | 檢查一個情境的粒子運動／核對粒子運動與基準值（`tests/golden.json`）一致。只有在刻意改變運動時才以 `node tests/golden.cjs --write` 重新產生 |
| `tests/words.cjs` | 檢查頁面文字有無遺漏或殘留日文 |
| `tools/text_list.py` | 把頁面上的全部說明文字輸出為 Markdown |

## 示意圖的注意事項

- 本圖為教學用示意圖，不用於臨床判斷，也不用於實際麻醉機的操作或檢查。對內容不作任何保證。
- 部件的形狀、位置與閥的構成因機型而異。活塞式參考 Dräger Fabius 型，鼓風機式參考 Dräger Perseus 型，容積反射器式參考 Getinge（Maquet）Flow-i 型的構成，但與特定廠商或機型無關。
- 氣體的量（粒子數）、時間與吸收劑的容量，都是為了便於觀看而縮小或調整過的數值，並非實際機型之間的性能比較。
- 管路與鋼瓶的識別色採用日本的標準（管路：O₂ 綠、空氣 黃、N₂O 藍；鋼瓶：O₂ 黑、其他灰）。識別色因國家而異。臺灣的醫用鋼瓶與日本相同，O₂ 為黑色（醫用二氧化碳 綠、醫用一氧化二氮 孔雀藍）。中國大陸的醫用氣體管路與 ISO 標準相同（GB 50751：O₂ 白、空氣 黑白、N₂O 藍），鋼瓶依 GB/T 7144（O₂ 淡藍、空氣 黑）。ISO 32 的醫用鋼瓶為白色瓶身、肩部塗氣體顏色（O₂ 白、N₂O 藍、空氣 黑白）。美國的管路為 O₂ 綠、空氣 黃、N₂O 藍，鋼瓶為 O₂ 綠、N₂O 藍。

## 更新紀錄

| 版本 | 日期 | 主要變更 |
|---|---|---|
| 1.10 | 2026-12-26 | 新增「在同一時刻比較」與「觀察練習」。鼓風機式可切換吸氣時的循環，並查看各路徑粒子數與前15次呼吸的比較表。減少播放時粒子和時間顯示的重複更新，降低繪製負擔。頁面大小減到約三分之一，開啟更快。 |
| 1.9 | 2026-11-08 | 新增中文（繁體・臺灣）版。 |
| 1.8 | 2026-11-08 | 新增中文（簡體）版。 |
| 1.7 | 2026-11-05 | 依平林剛醫師的建議，在「重點」中加入通氣期間更換吸收劑與迴路氣體不足的說明。 |
| 1.6 | 2026-11-05 | 新增鼓風機（渦輪）式，共 4 種類型、17 個情境。 |
| 1.5 | 2026-11-05 | 支援在智慧型手機上縮放、拖曳示意圖與切換顯示範圍。 |
| 1.4 | 2026-11-05 | 新增「重點」導覽，自動切換類型與情境，呈現各類型的差異。 |
| 1.3 | 2026-11-04 | 更新容積反射器式的供氣圖，新增新鮮氣體不足的情境。 |
| 1.2 | 2026-11-03〜04 | 新增容積反射器式的手動通氣情境。 |
| 1.1 | 2026-11-03 | 新增容積反射器式的機械通氣情境。 |
| 1.0 | 2026-11-02 | 發布日文版與英文版，包含上升式風箱與活塞式的 8 個情境。 |

目前版本見 [VERSION](VERSION)，個別修正請見[提交紀錄](https://github.com/anesthesia-sims/circleflow/commits/main/)。

## 授權

- **程式**（`src/`・`tests/`・`build.sh`・`check.sh`，以及 `index.html` 中的 HTML・CSS・JavaScript）：[MIT 授權](LICENSE)
- **圖與文字**（指令碼繪製的圖本身、`docs/` 中的圖片、頁面與 README 的說明文字）：[創用 CC 姓名標示 4.0 國際（CC BY 4.0）](LICENSE-CONTENT)

使用圖或文字時，請依下列方式註明出處。

> 朝元雅明（Masaaki Asamoto），《CircleFlow：麻醉機與呼吸迴路中的氣體流動》，CC BY 4.0. https://doi.org/10.5281/zenodo.24050136

在論文或教材中引用時，也可以使用 `CITATION.cff` 的格式（GitHub 儲存庫頁面上的「Cite this repository」）。各版本的原始碼典藏於 Zenodo（DOI 10.5281/zenodo.24050136 涵蓋所有版本，各版本的 DOI 請見 Zenodo 紀錄頁面）。

## 作者

朝元雅明（Masaaki Asamoto），麻醉科醫師，東京大學大學院醫學系研究科 麻醉科學（[ORCID 0000-0002-0770-2860](https://orcid.org/0000-0002-0770-2860)，[researchmap](https://researchmap.jp/masaaki_asamoto?lang=en)）

## 致謝

感謝帝京大學醫學部附屬溝口醫院麻醉科的平林剛醫師就呼吸迴路與呼吸器的類型提供建議。內容中的錯誤由作者負責。

如發現錯誤，請在 [GitHub Issues](https://github.com/anesthesia-sims/circleflow/issues/new) 中提出，或寄送電子郵件（[masaaki.asamoto@gmail.com](mailto:masaaki.asamoto@gmail.com?subject=CircleFlow)）聯絡。
