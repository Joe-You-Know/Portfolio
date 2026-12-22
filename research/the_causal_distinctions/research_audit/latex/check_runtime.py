"""Recompute paired wall savings in milliseconds, positive pairs and first sustained crossing."""
import csv
from statistics import median
from pathlib import Path
rows=list(csv.DictReader((Path(__file__).parent/'measurements/paired.csv').open()))
assert len(rows)==528
for series in dict.fromkeys(r['series'] for r in rows):
    results=[]
    for n in [0,1,2,3,4,8]:
        trials=[r for r in rows if r['series']==series and int(r['routes'])==n]
        assert sorted(int(r['pair']) for r in trials)==list(range(1,12))
        diff=[int(r['ordinary_wall_ns'])-int(r['session_wall_ns']) for r in trials]
        wins=sum(v>0 for v in diff)
        results.append((n,median(diff)/1000000,wins))
    crossed=next((n for i,(n,_,_) in enumerate(results) if all(m>0 and w>=8 for _,m,w in results[i:])),None)
    print(series,crossed,results)

import json
controls=json.loads((Path(__file__).parent/'measurements/controls.json').read_text())
for design,record in controls.items():
    for field in ['wall_ns','path_ns']:
        series=[record[design+'_ablation'+suffix] for suffix in ('','_replay')]
        counts=sorted(map(int,series[0]))
        ok=[all(s[str(n)][field][0]>0 and s[str(n)][field][1]>=8 for s in series) for n in counts]
        print('Matched',design,field,next((n for i,n in enumerate(counts) if all(ok[i:])),None))
a=controls['fixed']
assert sum(r[3] for key in ['fixed_peak','fixed_peak_replay'] for r in a[key])==37
