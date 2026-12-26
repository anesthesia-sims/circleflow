#!/bin/sh
# SPDX-License-Identifier: MIT
# build.sh で作った 17 の場面を点検する（検査の一覧は tests/all.cjs）。必要なもの：Node.js
cd "$(dirname "$0")" && exec node tests/all.cjs
