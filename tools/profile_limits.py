"""Independent checks using only the certified incidence and invented numbers."""
from pathlib import Path
import json,sys
from fractions import Fraction as F
from itertools import product
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profile_exact import integer_rank
D=Path(__file__).resolve().parents[1]/'reports/attribution'

def rank(rows):
    return integer_rank([[int(p[i]==k) for i,S in enumerate(('1235','AB','BHPST')) for k in S] for p in rows])

def check():
    a=json.loads((D/'algebra.json').read_bytes())
    d=json.loads((D/'all.json').read_bytes())
    ps=a['order']
    rest={'1AH','1AT','2BH','2BT'}
    for z in [d['initial']]+[v for family in d['deletions'].values() for v in family.values()]:
        assert (len(z['order'])-rank(z['order']))==int(rest.issubset(z['order']))==len(z['identities'])
    dom=[''.join(p) for p in product('1235','AB','BHPST')]
    x,y=[{p:F(1,2)+s*F(p=='1BH',4) for p in dom} for s in (1,-1)]
    assert all(x[p]==y[p] for p in ps)
    assert x['1BH']-x['2BH']==F(1,4)==y['2BH']-y['1BH']
    # Explicit dual in H,L,I coordinates. Unit constraints on every observed row.
    dual=lambda p:dict(zip('1235',[3,-1,0,0]))[p[0]]-2*(p[1]=='A')+dict(zip('BHPST',[1,0,-1,1,0]))[p[2]]
    w={'1AT':1,'2BT':-1,'3AS':-1,'3BS':1}
    assert max(abs(dual(p)) for p in ps)==1
    assert all(dual(p)==s for p,s in w.items())
    assert dual('1AH')-dual('2AH')==sum(map(abs,w.values()))==4
    assert sum(s*(50+dual(p)) for p,s in w.items())==4
    assert all(v['l1']==v['sparse_l1']==str(v['min_terms']) for v in a['sensitivity'].values())
    # Correctly labelled synthetic arms. A has sheets with counts 9,1,1. B has three one-panel sheets.
    A=[('a','x',1)]*9+[('b','y',0),('c','y',0)]
    B=[(s,'x',F(2,5)) for s in 'def']
    def average(rows,j):
        if j is None:return mean(F(r[-1]) for r in rows)
        return mean(mean(F(r[-1]) for r in rows if r[j]==u) for u in set(r[j] for r in rows))
    assert [average(A,j)-average(B,j) for j in (None,0,1)]==[F(23,55),-F(1,15),F(1,10)]
    # A nuisance profile can be populated only via a copied attribution.
    for n in (1,4,100):
        actual=['1AH']*n+['2BH']*n
        assert rank(actual)==2
        assert rank(actual+['1BH'])==3
        assert rank(actual+['1BH']*n)==3
        assert rank(['1AH']*n+['1BH']*n)==2
        assert mean([1]*n)-mean([0]*n)==1
    print('Restrictions, counterfactuals, dual, weighting and label-error checks passed')
if __name__=='__main__':check()
