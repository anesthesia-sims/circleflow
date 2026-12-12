# SPDX-License-Identifier: MIT
"""node tools/blower_reference.cjs | python3 tools/reference_table.py > src/blower_reference.json"""
from pathlib import Path
import csv
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(sys.stdin))
result = {}
for name in ('blower', 'blowerLow'):
    g = json.loads((ROOT / 'build/ja' / (name + '.json')).read_text())
    parameters = {k:g[k] for k in ['CYC','TI','FG_RATE','VT_P','tubeCapacity','CIRC','NG_FULL','exhale']}
    values = [r for r in rows if r['scene'] == name]
    assert len(values) == 293
    assert all(abs(float(r['maxVtError'])) < 1e-7 and abs(float(r['maxStockError'])) < 1e-7 for r in values)
    base = [r for r in values if r['mode']=='continuous' and r['hz']=='1920']
    assert len(base) == 1
    table = {}
    for div in [1,2,4,8,16,32,64,128,256]:
        pair = []
        for mode in ['pulse','fine']:
            runs = [r for r in values if r['mode']==mode and int(r['div'])==div and int(r['hz'])==div*120]
            assert sorted(float(r['phase']) for r in runs)==[(i+.5)/16 for i in range(16)]
            percents = [float(r['arrivalPct']) for r in runs]
            assert all(math.isfinite(x) and 60 <= x <= 100+1e-8 for x in percents)
            pair.append([round(min(percents),6),round(max(percents),6)])
        table[div] = pair
    result[name] = dict(parameters=parameters, continuous=round(float(base[0]['arrivalPct']),6), ranges=table)
print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
