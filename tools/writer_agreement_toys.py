"""Inventions only. No input reader, no corpus routines."""
from itertools import product,combinations,permutations
from collections import Counter
from fractions import Fraction as F
from statistics import mean

def choose2(x):return x*(x-1)//2
def table(x,y):
    xy=Counter(zip(x,y,strict=True))
    n=choose2(len(x))
    both=sum(map(choose2,xy.values()))
    p=sum(map(choose2,Counter(x).values()))
    q=sum(map(choose2,Counter(y).values()))
    return (both,p-both,q-both,n-p-q+both)

def pairs(x,y):
    counts=[0]*4
    for i,j in combinations(range(len(x)),2):
        counts[2*(x[i]!=x[j])+(y[i]!=y[j])]+=1
    return tuple(counts)

def optimum(x,y):
    # Small balanced-label alphabet; calculate *post hoc* match only as a diagnostic.
    a,b=sorted(set(x)),sorted(set(y))
    assert len(a)==len(b)
    hist=Counter(zip(x,y,strict=True))
    return max(sum(hist[k] for k in zip(z,b)) for z in permutations(a))

def review(events,mapping):
    # events: key, physical group, unambiguous reference or None, prediction or None.
    assert len({e[0] for e in events})==len(events)
    whole=[r for r in events if r[2] is not None]
    called=[r for r in whole if r[3] in mapping]
    success=lambda t:t[2]==mapping[t[3]]
    n=len(called)
    x=[t[2] for t in called]
    y=[mapping[t[3]] for t in called]
    score=sum(map(success,called))
    def balanced(j):
        return mean(F(sum(success(t) for t in called if t[j]==a),sum(t[j]==a for t in called))
                    for a in {t[j] for t in called}) if n else None
    tp,fn,fp,tn=table(x,y)
    assert (tp,fn,fp,tn)==pairs(x,y)
    return dict(roster=len(events),single=len(whole),called=n,correct=score,
        available=F(n,len(whole)) if whole else None,raw=F(score,n) if n else None,
        all_single=F(score,len(whole)) if whole else None,equal_group=balanced(2),equal_sheet=balanced(1),
        pair=F(tp+tn,choose2(n)) if n>=2 else None,counts=(tp,fn,fp,tn))

def tests():
    n=0
    for k in range(1,7):
        for x in product('AB',repeat=k):
            for y in product('xy',repeat=k):
                assert table(x,y)==pairs(x,y)
                if len(set(x))==len(set(y)):
                    assert optimum(x,y)==max(sum(a==m.get(b) for a,b in zip(x,y))
                        for m in [dict(x='A',y='B'),dict(x='B',y='A')])
                n+=1
    print('all binary cross-tables via',n,'ordered histories')
    def case(x,y,s,m):
        return review(list(zip(range(len(x)),s,x,y,strict=True)),m)
    fixed=dict(x='A',y='B')
    a=case('AABB','yyxx','1122',fixed)
    assert a['raw']==0 and a['pair']==1 and optimum('AABB','yyxx')==4
    b=case('AABB','xyxy','1122',fixed)
    assert b['counts']==(0,2,2,2) and b['pair']==F(1,3) and optimum('AABB','xyxy')==2
    c=case('A'*18+'BB','x'*20,'1'*18+'23',fixed)
    assert (c['raw'],c['equal_group'],c['equal_sheet'],c['pair'])==(F(9,10),F(1,2),F(1,3),F(154,190))
    # Two absent reference items have distinct reasons: mixed and second-roster only.
    first={'a':'A','b':'B','c':'C','d':'A','e':None,'f':'B'}
    second={'a':'x','b':'y','c':'z','d':None,'e':'x','g':'x'}
    common=sorted(first.keys()&second.keys())
    d=review([(k,k,first[k],second[k]) for k in common],fixed)
    assert len(first.keys()|second.keys())==7 and d['single']==4 and d['called']==2
    assert d['raw']==d['pair']==1 and d['available']==d['all_single']==F(1,2)
    assert review([],fixed)['raw'] is None
    print('rename, membership, imbalance and partial coverage cases passed')
    # Independent balanced binary assignments on four named evaluation units.
    # Under a null of independent random balance, report the mean credit from post-hoc relabeling.
    perms=set(permutations('xxyy'))
    credit=[sum(t==fixed[p] for t,p in zip('AABB',y)) for y in perms]
    assert sorted(credit)==[0,2,2,2,2,4]
    assert F(sum(credit),24)==F(1,2) and F(sum(max(j,4-j) for j in credit),24)==F(2,3)
    print('six allocations, independent mapping 1/2, reuse for mapping 2/3')
if __name__=='__main__':
    assert __debug__
    tests()
