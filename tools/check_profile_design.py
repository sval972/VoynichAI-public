"""Invented designs and brute-force references only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profile_design import *
from profile_sensitivity import sensitivity,restrictions
from profile_exact import synthetic,fixtures

def checks():
    # Every factor level connected by a chain of shared categories; no separation of hand and variety.
    connected=['1AH','2BH']
    assert not design(connected)['tests']['H12']['ok']
    assert not design(connected)['tests']['LAB']['ok']
    x=['1AH','2AH','2BH']
    res=compare(x)
    assert res['add']['tests']['H12']['1BH-2BH']['ok']
    assert not res['HL']['tests']['H12']['1BH-2BH']['ok']
    assert res['HI']['tests']['H12']['1BH-2BH']['ok']
    assert not design(x)['tests']['H15']['ok']
    assert design(x)['tests']['H12']['ok']
    assert not any(t['ok'] for t in design([])['tests'].values())
    assert len(restrictions(x))==0
    y=x+['1BH']
    assert len(restrictions(y))==1
    s=sensitivity(y)['sensitivity']
    assert s['H12']['l1']=='2'
    assert sensitivity(['1AH','1AT','2AT','2BT'])['sensitivity']['H12']['min_terms']==2
    assert sensitivity(['1AH','1AT','2AT','2BT'])['sensitivity']['LAB']['l1']=='2'
    # A chain via a third hand costs four times the error bound.
    z=['1AH','3AH','3BT','2BT']
    assert sensitivity(z)['sensitivity']['H12']['l1']=='4'
    for i in range(5):
        for subset in powers(list(combinations('abcde'[:i],2))):
            answer=packing(set(subset))['maximum']
            brute=max(len(s) for s in powers(subset) if len(set(sum(s,())))==2*len(s))
            assert brute==answer
    shared=[('x','q','1AH'),('x','q','2AH')]
    assert direct(shared,'H12')['sheet']['maximum']==0
    assert adjustment(shared,'sheet')['tests']['H12']['ok']
    shared.append(('y','q','2AH'))
    assert direct(shared,'H12')['sheet']['maximum']==1
    assert direct(shared,'H12')['separate']['maximum']==0
    assert direct(shared,'H12')['gathering']['maximum']==0
    # All carrier patterns on 3 units for 3 profiles; all physical deletions.
    keys=('H12','LAB')
    sets=[set(a) for a in powers('abc') if a]
    profiles=['1AH','2BH','2AH']
    for carriers in product(sets,repeat=3):
        bank=dict(zip(profiles,carriers))
        calc=losing(bank,keys)
        for k in keys:
            failures={t:[] for t in ('any','arm','alias')}
            for D in powers('abc'):
                ps={p for p in profiles for u in bank[p] if u not in D}
                matrix=[code(p) for p in ps]
                if integer_rank(matrix+[C[k]])>integer_rank(matrix):
                    missing=any(all(p[FACTORS.index(k[0])]!=v for p in ps) for v in k[1:])
                    failures['any'].append(D)
                    failures['arm' if missing else 'alias'].append(D)
            for t,v in failures.items():
                assert [list(x) for x in v if len(x)==len(v[0])]==calc[k][t]
    print('models, dual certificates, packing and 343 carrier fixtures verified')
if __name__=='__main__':
    assert __debug__
    synthetic()
    fixtures()
    checks()
