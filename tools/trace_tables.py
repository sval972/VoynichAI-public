"""Read only frozen aggregate, capacity and audit. No measurements or re-ranking."""
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trace_missing import bounds

def tables():
    p=Path(__file__).resolve().parents[1]/'reports/trace_separation'
    c=p/'capacity.json'
    m=p/'attempt/summary.json'
    a=json.loads((p/'attempt/audit.json').read_bytes())
    assert sha256(c.read_bytes()).hexdigest()=='22380a78e0926f1b2c0103b5b07914835966c7fd9ca538bf63977e347d65da91'
    assert sha256(m.read_bytes()).hexdigest()==a['summary']=='0c4a889ba73e72f4d656113bf638135f9d446291b486b00bbf33216697ae18df'
    inv=json.loads(c.read_bytes())
    s=json.loads(m.read_bytes())
    out=['# E2417 | Tables for the [decision](../E2417_TRACE_DECISION.md)','',
        'Credit is 1 for a larger separation at the kept site and ½ for equality. Box credit is 0.5 and every box comparison ties, including every deletion and stratum. Gains are trace minus box credit. The omission columns remove just the named sheet.','',
        '|Sheet|Pairs|Line-disjoint|Trace ties|Trace|Box|Gain|Omit trace|Omit gain|',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    rows=[]
    credits={}
    for k,v in sorted(inv['by_sheet'].items()):
        n=v.get('eligible',0)
        u=v.get('unknown',0)
        if not n:
            rows.append((0,u,0))
            continue
        x=s['by_sheet'][k]
        t=x['ties'][0]
        assert n==x['pairs']==x['ties'][1]
        g=x['credits']
        total=F(round(g[0]*n*2),2)
        assert float(total/n)==g[0] and (total-t*F(1,2)).denominator==1
        rows.append((n,u,total))
        credits[k]=total/n
        delete=s['omissions'][k]
        out.append('|'+k+'|'+str(n)+'|'+str(v['disjoint'])+'|'+str(t)+'|'+'|'.join(f'{q:.6f}' for q in g+[delete[0],delete[2]])+'|')
    assert len(credits)==a['sheets']==18
    assert sum(r[0] for r in rows)==a['pairs']==935
    assert sum(r[1] for r in rows)==656
    assert float(sum(credits.values())/18)==s['stats']['all']['credits'][0]
    assert all(float((sum(credits.values())-z)/17)==s['omissions'][k][0] for k,z in credits.items())
    out+=['','## Descriptive strata','',
          'Trust is ordered by the kept site, then the omitted site. At each site both adjacent letters have the same trust code here. No eligible between-word case. Each row weights its represented sheets equally. Strata overlap in sheets.','',
          '|Stratum|Sheets|Pairs|Trace ties|Trace|Box|Gain|','|---|---:|---:|---:|---:|---:|---:|']
    for key,x in sorted(s['stats'].items()):
        if key.startswith('trust/'):
            _,u,v,w,z=key.split('/')
            assert u==v and w==z
            key='trust '+u+' / '+w
        out.append('|'+key+'|'+str(x['sheets'])+'|'+str(x['pairs'])+'|'+str(x['ties'][0])+'|'+'|'.join(f'{q:.6f}' for q in x['credits'])+'|')
    out+=['','## Outer bounds for unknown membership','',
          'These use the [missingness proof](MISSING.md) and the sheet credit totals above. The hypothetical additions can change both numerator and denominator. They do not change the observed decision.','']
    for label,group in [('Currently represented sheets',[(n,u,t) for n,u,t in rows if n]),('All potentially represented sheets',rows)]:
        lo,hi=map(float,bounds(group))
        out.append(f'* {label} allow {lo:.6f} to {hi:.6f} trace credit under the conservative completion envelope.')
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    assert __debug__
    print(tables(),end='')
