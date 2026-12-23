"""Render verified aggregate evidence without reading letter strings."""
import sys,csv,json,statistics
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parents[1]/'reports/passage'
if not __debug__:raise SystemExit(2)
meta=json.loads((P/'support.json').read_bytes())
result=json.loads((P/'run/verified.json').read_bytes())
loc=json.loads((P/'run/locations.json').read_bytes())
def save(k,rows):
    with (P/k).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
tables=[]
for w in ('IT','ZL'):
    r=result[w]
    lookup=meta[w]['rows']
    pairs=set()
    for x,y,equal in loc[w]:
        assert x[2]-x[1]==y[2]-y[1]>=15
        pairs.add((x[0],y[0]))
    assert len(pairs)==r['summary']['line_pairs']
    both=set(map(tuple,loc['shared']))
    q=lambda k:lookup[k]['q']
    n=sum({q(i),q(j)}=={'q13','q20'} for i,j in pairs)
    print(w,'13/20',n,'pairs without both lines eligible across views',
          sum(not all(meta[v]['rows'].get(k,{}).get('status') in ('strict','spacing') for v in meta for k in pair)
              for pair in pairs-both))
    for k,obs in enumerate(r['observed']):
        row=dict(view=w,omit=(['none']+r['order'])[k],observed=obs)
        for a in ('tri','word'):
            d=r[a]
            row[a+'_mean']=([d['mean']]+d['omission_means'])[k]
            row[a+'_excess']=d['excess'][k]
            assert abs(1000*(obs-row[a+'_mean'])-row[a+'_excess'])<1e-9
        tables.append(row)
save('omissions.csv',tables)
draws=[]
for case in range(4):
    ds=json.loads((P/f'synthetic{case}.json').read_bytes())
    assert len(ds)==20
    for i,arm in enumerate(('original','cuts','noise')):
        r=dict(case=case,arm=arm)
        for k in ds[0][0]:
            vals=[v[i][k] for v in ds]
            r[k]=statistics.mean(vals)
            r[k+'_sd']=statistics.stdev(vals)
        r['word_abs_shift']=statistics.mean(abs(v[i]['word']-v[0]['word']) for v in ds)
        draws.append(r)
save('inventions.csv',draws)
