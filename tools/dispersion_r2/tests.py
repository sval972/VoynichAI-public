"""Synthetic unit, custody and release checks only. No Git, owner entry or payload."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys,json
ROOT = Path(__file__).absolute().parents[2]
sys.path[:0] = [str(ROOT/'tools'/d) for d in ('dispersion_r2','dispersion_pair')]
import binding,fixtures,guarded,output,prior,second,mass
from output import canonical,validate

denials = 0


def deny(f,*args):
    global denials
    try:
        f(*args)
    except (ValueError,AssertionError,KeyError,PermissionError,OSError):
        denials += 1
        return
    raise AssertionError


def direct(rows,K):
    # Unshifted group tuples. Mixture by explicit enumeration of rate menus.
    coords = [dict(enumerate(w,o)) for o,w in rows]
    pop = [x for x in product(*coords) if sum(x)==K]
    laws = []
    for menu in ((1,),(1,16),(2,8)):
        law = dict.fromkeys(pop,F())
        for rates in product(menu,repeat=len(rows)):
            den = prod(sum(r**i*w for i,w in row.items()) for row,r in zip(coords,rates))
            for x in pop:
                law[x] += F(prod(row[k]*r**k for row,r,k in zip(coords,rates,x)),den)
        laws.append({x:p/sum(law.values()) for x,p in law.items()})
    scores = dict.fromkeys(pop,0)
    signs = {x:[0,0,0] for x in pop}
    for i,row in enumerate(coords):
        if len(row)==1:
            continue
        mu = sum(x[i]*p for x,p in laws[0].items())
        v = sum((x[i]-mu)**2*p for x,p in laws[0].items())
        base = F(sum(t*p for t,p in row.items()),sum(row.values()))
        for x in pop:
            signs[x][0 if x[i]>base else 1 if x[i]<base else 2]+=1
            if v:
                scores[x] += min(16,int((x[i]-mu)**2/v))
    return laws,scores,{x:tuple(s) for x,s in signs.items()}


def tiny():
    tests = 0
    for seq in [(),((3,),),((1,4,1),)*4,((1,19),(1,1)),((1,2,3),(1,2),(1,4,1),(2,)),
                ((1,8,18,8,1),(1,4,1),(2,1)),((1,1),(1,1),(1,1))]:
        rows = sorted(enumerate(seq),key=lambda p:-len(p[1]))
        shift = sum(o for o,w in rows)
        for k in range(1+sum(len(w)-1 for o,w in rows)):
            K = shift+k
            laws,score,signs = direct(rows,K)
            for s in set(signs.values()):
                r = mass.check(rows,k,s)
                assert r==second.check(rows,K,s)
                good = {x for x in score if signs[x]==s}
                assert set(r[1])=={score[x] for x in good}
                for (full,part),law in zip(r[0],laws):
                    assert full=={j:sum(p for x,p in law.items() if score[x]==j) for j in set(score.values())}
                    assert part=={j:sum(law[x] for x in good if score[x]==j) for j in r[1]}
                code = prior.classify([full for full,part in r[0]])
                for x in good:
                    assert code[score[x]]==sum((i+1) for i in range(2) if 20*sum(
                        p for y,p in laws[i].items() if (-1)**i*(score[y]-score[x])>=0)<=1)
                for j,b in r[1].items():
                    pos=0
                    for i,(_,w) in enumerate(rows):
                        if len(w)>1:
                            for value in sorted({x[i] for x in score}):
                                pos+=1
                                assert bool(b>>pos&1)==any(x[i]==value and score[x]==j for x in good)
                if seq==((1,19),(1,1)) and k==1:
                    assert set(code)=={0,32} and code[32]&1
                    assert prior.alarm(31,r[1][32],[2,2])==[False,True]
                tests+=1
    print("Cartesian cases",tests)


def exercise():
    for stage in ('prior','flags'):
        deny(binding.authorize,ROOT,'0'*64,stage)
        deny(guarded.job,stage,'0'*64,False,False)
    raw = (ROOT/'tools/dispersion_pair/historical.disabled.json').read_bytes()
    objects,spec,sizes,deny_keys,ref = binding.constants(raw)
    assert len(objects)==2 and sizes==dict(train=47,validation=28,test=26)
    assert spec['IT_EVA'][-1]==(22,4,0) and spec['ZL_EVA'][-1]==(14,0,2)
    deny(binding.constants,raw+b' ')
    assert not {'pair','auditor','producer','flagsonly'}&set(sys.modules)
    data,spec,sizes,ref = fixtures.make(opaque=True)
    limits = dict.fromkeys(('IT','ZL'),(2,'gap'))
    def invoke(mod,data,spec,ref,fault=''):
        objects,read,calls = fixtures.transport(data,False,fault)
        b = mod.run(read,objects,spec,sizes,fixtures.DENY,ref,limits)
        assert len(calls)==6 and fixtures.SECRET.encode() not in b
        return b
    result = invoke(prior,data,spec,ref)
    assert set(json.loads(result)['logical'].values())=={'never'}
    for defect in ('tree','late','digest','duplicate'):
        deny(invoke,prior,data,spec,ref,defect)
    for s in ((2,0,0),(0,1,0)):
        deny(invoke,prior,data,dict(spec,IT_EVA=spec['IT_EVA'][:-1]+(s,)),ref)
    deny(invoke,prior,data,spec,fixtures.SCALE)
    data[1]['configurations'][0]['by_group']['train0']['observed']=False
    assert invoke(prior,data,spec,ref)==result
    bad = json.loads(result)
    bad['IT']['sign_alarm']=[True,0]
    deny(validate,canonical(bad),'prior',limits)
    assert not {'pair','auditor','producer','flagsonly'}&set(sys.modules)
    import flagsonly
    data,spec,sizes,ref = fixtures.make()
    flags = invoke(flagsonly,data,spec,ref)
    assert len(json.loads(flags))==3 and b'"J"' not in flags and b'upper' not in flags
    deny(invoke,flagsonly,data,spec,fixtures.SCALE)
    for fault in ('tree','late','digest','duplicate'):
        deny(invoke,flagsonly,data,spec,ref,fault)
    deny(validate,result,'flags',limits)
    deny(validate,flags,'prior',limits)
    for key,value in [('J',0),('reject_wide',1),('reject_common',1)]:
        d=json.loads(flags)
        d['ZL'][key]=value
        deny(validate,canonical(d),'flags',limits)
    for z,i in product(range(4),repeat=2):
        b=canonical({name:{'reject_common':bool(a&1),'reject_wide':bool(a&2)}
                     for name,a in (('ZL',z),('IT',i),('shared',z&i))})
        if z!=3 and i!=0:
            assert validate(b,'flags',binding.LIMITS)==b
        else:
            deny(validate,b,'flags',binding.LIMITS)
    assert output.interval(F(1,3),F(1,3))==['0.333333333','0.333333334']
    assert output.probability(F(1,10**20))=='0.000000000'
    assert output.probability(F(0))=='0.000000000!'
    assert output.probability(1-F(1,10**20))=='1.000000000'
    assert output.probability(1)=='1.000000000!'
    assert prior.ranges([F(1,4)]*4,[F(1,4)]*4)['common']==output.interval(0,F(1,2))
    print("Refusals",denials)


if __name__=='__main__':
    assert __debug__
    tiny()
    exercise()
