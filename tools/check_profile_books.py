"""Summarize frozen output; check errors, moments and denominator integrity."""
import json,statistics
from fractions import Fraction as F
from pathlib import Path
rows=json.loads((Path(__file__).resolve().parents[1]/'reports/attribution/books.json').read_bytes())
assert len(rows)==len({tuple(o[k] for k in ('wide','common','varies','unit','method')) for o in rows})==72
for o in rows:
    e=list(map(F,o.get('errors',[])))
    assert len(e)==o['n']==64-o['refused']
    if e:
        assert abs(statistics.mean(e)-o['bias'])<1e-8 and abs(statistics.pvariance(e)-o['sd']**2)<1e-8
        assert sum(abs(x)<=4 for x in e)==o['within4']
    else:assert o['method']=='local' and not o['wide'] and 'bias' not in o
for i in range(0,len(rows),3):
    t=rows[i:i+3]
    d=t[0]
    assert [o['method'] for o in t]==['pool','span','local']
    def fmt(o):
        return ('%.2f / %.2f / %d'%(o['bias'],o['sd'],o['within4'])) if o['n'] else 'refused'
    print('|'+ '|'.join([['original','wide'][d['wide']],str(d['common']),str(d['varies']),['none','sheet','gathering'][d['unit']],*map(fmt,t)])+'|')
