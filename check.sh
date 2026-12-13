#!/bin/sh
# SPDX-License-Identifier: MIT
# build.sh で作った 17 の場面を点検する。必要なもの：Node.js
set -e
cd "$(dirname "$0")"
status=0
for name in bellows bellowsLow bellowsMan bellowsLowMan piston pistonLow pistonMan pistonLowMan reflector reflectorLow reflectorShort reflectorMan reflectorLowMan blower blowerLow blowerMan blowerLowMan; do
  node tests/check.js "build/ja/$name.json" || status=1
done
node tests/model.cjs || status=1
node tools/blower_audit.cjs --inspiration || status=1
node tests/reference.cjs || status=1
node tests/precision.cjs || status=1
node tests/mixing.cjs || status=1
node tests/outlet.cjs || status=1
exit $status
