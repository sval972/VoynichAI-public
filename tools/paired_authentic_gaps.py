"""Numeric-only comparison of already released model fields, without reader execution."""
import json
from fractions import Fraction
from itertools import product
from math import log,isfinite
from pathlib import Path
from hashlib import sha256

ROOT=Path('results/preparation/phase1')
Q=ROOT/'paired_grade_switch'
F=ROOT/'paired_key_mixture'
def read(p):return json.loads(p.read_bytes())
def table(gaps):
    return dict(ties=sum(x==0 for x in gaps),reversals=sum(x<0 for x in gaps),
                positive=sum(x>0 for x in gaps),at20=sum(x>=log(20) for x in gaps),
                minimum=min(gaps,default=None))
def tiny():
    tau=lambda x:1-x
    def prob(x,s):
        return Fraction(3,4) if x==s else Fraction(1,4)
    for s in (0,1):
        def twin(x,y):return prob(tau(x),tau(s))*prob(tau(y),tau(x))
        assert sum(twin(x,y) for x,y in product(range(2),repeat=2))==1
    # Asymmetric kernel also distinguishes permuting the starts from holding them fixed.
    kernel=((Fraction(2,3),Fraction(1,3)),(Fraction(1,5),Fraction(4,5)))
    for s in (0,1):
        assert sum(kernel[tau(s)][tau(x)]*kernel[tau(x)][tau(y)] for x,y in product(range(2),repeat=2))==1
    assert kernel[1][1]!=kernel[0][1]
def main():
    tiny()
    results=[]
    forecast=read(F/'forecast.json')
    assert sha256((F/'forecast.json').read_bytes()).hexdigest()==(F/'forecast.sha256').read_text()
    for case in read(Q/'prepare.json')['cases']:
        v=read(Q/(case['label']+'.json'))
        cases=[]
        assert len(v['rows'])+v['excluded']==325
        assert [(x['swap'],x['changed']) for x in v['rows']]==[(x['swap'],x['changed']) for x in case['eligible']]
        for x in v['rows']:
            g={}
            for w in ['IT','ZL']:
                a=forecast[case['handle']][w]
                b=x['views'][w]
                assert a['call']==b['call'] and a['call'] in ('F','L') and a['events']==b['events']==134
                assert all(r['reason']=='graded' and isfinite(r['model']) and
                           r['ratios']==[r['model']-q for q in r['rivals']] for r in (a,b))
                g[w]=a['model']-b['model']
            cases.append(dict(swap=x['swap'],joint_rival_pass=x['joint'],gaps=g))
        per={w:table([x['gaps'][w] for x in cases]) for w in ('IT','ZL')}
        results.append(dict(passage=case['label'],pairs=cases,views=per,
              joint_threshold=sum(min(x['gaps'].values())>=log(20) for x in cases),
              tie_either=sum(0 in x['gaps'].values() for x in cases),
              reversal_either=sum(min(x['gaps'].values())<0 for x in cases)))
    assert sum(len(r['pairs']) for r in results)==52
    with (Q/'paired_authentic_gaps.json').open('x') as f:json.dump(results,f,allow_nan=False)
    for r in results:print(r['passage'],len(r['pairs']),r['views'],r['joint_threshold'])
    print('survivors',[(r['passage'],p['swap'],p['gaps']) for r in results for p in r['pairs'] if p['joint_rival_pass']])
if __name__=='__main__':main()
