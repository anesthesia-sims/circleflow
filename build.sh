#!/bin/sh
# SPDX-License-Identifier: MIT
# 17 の場面の図と経路データを作り、4 言語のページにまとめる（場面と言語の一覧は src/scenes.py、手順は src/build.py）。必要なもの：Python 3（標準ライブラリだけ）
cd "$(dirname "$0")" && exec python3 src/build.py
