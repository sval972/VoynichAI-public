"""Whole profile permutations, exhaustive small controls, oracle disagreements and serialization."""
from collections import Counter,defaultdict
from itertools import permutations,product
from pathlib import Path
from fractions import Fraction as F
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import herb_match as m
import herb_audit as a
from herb_frame import KEYS,shape
def make(groups):
    return {k:{f'q{j+1}-{i+1}':Counter((shape(w),w) for w in sheet.split()) for i,sheet in enumerate(cell)}
            for j,(k,cell) in enumerate(zip(KEYS,groups,strict=True))}
def check(s):
    truth=m.calculate(s)
    z=truth['table']
    for kind in ['shape','occupancy']:
        groups=defaultdict(list)
        hit=Counter(x for k in KEYS[2:] for v in s[k].values() for x in v)
        for name,n in hit.items():
            if name[0] in z:groups[name[0],n if kind=='occupancy' else 0].append(name)
        vals=[]
        for repl in product(*(permutations(g) for g in groups.values())):
            mp={t:r for g,b in zip(groups.values(),repl) for t,r in zip(g,b)}
            # Apply one name exchange to every sheet and both cells.
            data={k:{h:Counter({mp.get(u,u) if k in KEYS[2:] else u:v for u,v in t.items()})
                  for h,t in r.items()} for k,r in s.items()}
            vals.append(m.calculate(data,False)['D'])
        mu=sum(vals)/F(len(vals))
        var=sum((v-mu)**2 for v in vals)/len(vals)
        orig=truth['controls'][kind]
        assert [orig[k] for k in ('mean','variance','low','high')]==[mu,var,min(vals),max(vals)]
    return truth
def main():
    n=0
    for l in range(1,4):
        for x,y in product(product((-1,0,1),repeat=l),repeat=2):
            vals=[sum(a*b for a,b in zip(x,r)) for r in permutations(y)]
            mu=F(sum(vals),len(vals))
            expect=dict(mean=mu,low=min(vals),high=max(vals),variance=sum((v-mu)**2 for v in vals)/len(vals))
            assert m.moment(x,y)==expect
            assert all(a.block(list(map(F,x)),list(map(F,y)))[k]==v for k,v in expect.items())
            n+=1
    mixed=make([['aaa aaa aaa aba','aaa'],['aba'],['aaa','aaa aca'],['aba aba','aca']])
    assert check(mixed)['controls']['occupancy']['variance']>0
    ex=make([['aaa aaa aaa aba','aaa'],['aba'],['aaa','aaa'],['aba aba']])
    ans=check(ex)
    assert ans['scores'][0]==1000*F(7,8)
    assert ans['D']>0 and min(ans['margins'])>0
    assert ans['controls']['shape']['variance']>0 and ans['controls']['occupancy']['variance']==0
    y=make([['ada'],['aaa'],['aca'],['aaa']])
    assert check(y)['D']==1000 and check(y)['margins']==[0,0]
    y=make([['aaa'],['aba'],['aca'],['aca']])
    assert check(y)['D']==check(y)['controls']['shape']['variance']==0
    y=make([['aaa'],['aba'],['xxz'],['xyz']])
    assert check(y)['weight']==0
    y=make([['aaa xxz'],['aba xxz'],['aaa xxz'],['aaa xyz']])
    assert check(y)['D']==0
    uneven=make([['aaa aaa aaa xxz'],['aba xxz'],['aaa xxz'],['aba xxz']])
    assert check(uneven)['weight']==F(3,4)
    assert check(uneven)['D']==1000
    changed={k:{h:dict(reversed(list(t.items()))) for h,t in reversed(list(v.items()))} for k,v in reversed(list(ex.items()))}
    assert m.calculate(changed)==ans
    ren={k:{h:{(z,t[::-1].replace('b','z')):n for (z,t),n in r.items()} for h,r in cell.items()} for k,cell in ex.items()}
    # These three invented names are palindromes.
    assert all(m.calculate(ren)[k]==ans[k] for k in ('D','controls','scores','weight','margins'))
    saved={}
    for w,arm in product(('IT','ZL'),('local','strict')):
        for j,c in enumerate(KEYS):
            for i in range(2):
                words='aaa bbb ccc ddd' if j%2==0 else 'aba bab cac dad'
                saved[w,arm,c,f'q{j+1}-{i}']=Counter({t:25 for t in words.split()})
    _,bank=m.coded(saved)
    res={}
    meta={}
    for w in bank:
        arms={k:m.panel(m.interpret(v)) for k,v in bank[w].items()}
        res[w]=dict(arms=arms,checks=m.decisions(arms['local'],arms['strict']))
        meta[w]={k:dict(shapes={c:{h:{z:n for z,t,n in r} for h,r in v.items()} for c,v in x.items()}) for k,x in bank[w].items()}
        assert arms['local']['q4']['out'] is None
    view=m.convert(res)
    assert a.audit(bank,view,meta)
    view['IT']['arms']['local']['q2-1']['out']['D']='-10'
    try:a.audit(bank,view,meta)
    except AssertionError:pass
    else:raise ValueError('corruption')
    print('PASS',n,'exact blocks, both whole-profile controls, ordering, identity, dominance, support, deletions and corruption')
if __name__=='__main__':
    assert __debug__
    main()
