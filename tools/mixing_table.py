# SPDX-License-Identifier: MIT
"""python3 tools/mixing_table.py mixing.csv settled.csv > src/blower_mixing.json"""
import csv
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
rows = {}
for filename, warm in zip(sys.argv[1:], [6,60], strict=True):
    with open(filename, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            key = (r['scene'], float(r['capacity']), float(r['mix']), int(r['warm']))
            assert key not in rows and key[-1] == warm and int(r['hz']) == 480
            assert float(r['maxBalanceError']) < 1e-7
            assert abs(float(r['load']) + float(r['ventLoad']) + float(r['stockDelta']) - 135) < 1e-7
            rows[key] = r
assert len(rows) == 780
data = {}
for scene in ['blower','blowerLow']:
    g = json.loads((root/'build/ja'/f'{scene}.json').read_text())
    par = {k:g[k] for k in ['CYC','TI','FG_RATE','VT_P','tubeCapacity','CIRC','NG_FULL','exhale']}
    first = rows[scene,12,1,6]
    result = dict(parameters=par, full=round(float(first['fullAt']),6), load={}, vent=[], profile=[])
    for i in range(65):
        capacity = 8+i/8
        r = rows[scene,capacity,1,6]
        vent = float(r['ventLoad'])
        samples = [20*float(r[f'bin{j}']) for j in range(80)]
        assert all(0<=x<=5 for x in samples)
        assert abs(sum(samples)/20*15-vent)<1e-6
        result['profile'].append([round(x,3) for x in samples])
        result['vent'].append(round(vent,5))
        for warm in [6,60]:
            for m in [1,0.5,0]:
                row = rows[scene,capacity,m,warm]
                assert abs(float(row['fullAt'])-result['full'])<1e-6
                assert abs(float(row['ventLoad'])-vent)<1e-6
                if warm==6:
                    assert all(abs(20*float(row[f'bin{j}'])-v)<1e-6 for j,v in enumerate(samples))
                result['load'].setdefault(f'{warm}/{m}',[]).append(round(float(row['load']),5))
    data[scene]=result
print(json.dumps(data,allow_nan=False,separators=(',',':')))
