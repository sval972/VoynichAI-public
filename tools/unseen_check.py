"""Oracle on small tables and independent extraction of matched comparison positions."""
import sys,math,random
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product,combinations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unseen_frame as f,unseen_walk as u
def brute(C,w,c,perm=None):
    d=Counter()
    for t in C.values():d.update(t)
    return (F(d[c],sum(d.values()))+sum(
          F(n*C[z].get(b,0)*C[y].get(c,0),sum(C[w].values())*d[b]*sum(C[y].values()))
          for b,n in C[w].items() for z in C for y in [perm[z] if perm else z]))/2
def odds(q,words,gaps):
    a,b=(math.prod(q(v[i],c) for i,g in enumerate(gaps) for c in g) for v in (words,words[::-1]))
    return math.log2(a/b)
def tests():
    C={'abc':{1:1,3:100},'adc':{2:2,3:99},'axc':{1:2,4:3},'azc':{2:2,5:3},'hub':{3:10000},'lone':{6:1}}
    C={w:Counter({('L','x'+str(c)+'x'):n for c,n in b.items()}) for w,b in C.items()}
    for w in C:assert sum(brute(C,w,('L','x'+str(k)+'x')) for k in range(1,7))==1
    a,b,c=[('L','x'+str(k)+'x') for k in (4,5,6)]
    names=('abc','adc')
    pairs=[]
    for gaps in [((a,),(b,)),((a,a),(c,)),((c,),(c,)),((a,),(a,))]:
        pairs.extend(product([names,names[::-1]],[gaps,gaps[::-1]]))
    out,move=u.predict(C,pairs,'test',4)
    assert out[0]['log_odds'][0]>0 and out[4]['log_odds'][0]>0 and out[8]['zero']==4
    assert all(abs(x['log_odds'][1])<1e-12 for x in out)
    for (words,gaps),pred in zip(pairs,out):
        for perm,d in zip(u.maps(u.dimensions(C)[0],'test',4)[0],[pred['log_odds'][0],*pred['log_odds'][2:]]):
            assert abs(odds(lambda w,c:brute(C,w,c,perm),words,gaps)-d)<1e-10
        for flag in [1,-1]:assert abs(2**u.logp(flag*pred['log_odds'][0])+2**u.logp(-flag*pred['log_odds'][0])-1)<1e-12
        assert sum(u.accuracy(j*pred['log_odds'][0]) for j in [1,-1])==1
    assert not u.maps({'abc':1,'long':4},'test',2)[1]['movable']
    try:u.predict(C,[(names,((('L','x1x'),),(a,)))],'test')
    except AssertionError:pass
    else:raise AssertionError
    print('PASS exact probabilities, exchange, hub, disconnected, pooled, disruption, zero path, label symmetry')
def close(x,y):
    if len(x)==len(y):return sum(u!=v for u,v in zip(x,y))<2
    if len(x)>len(y):return close(y,x)
    return len(y)==len(x)+1 and any(y[:k]+y[k+1:]==x for k in range(len(y)))
def independent(rows,fold,arm):
    table=defaultdict(Counter);owner=defaultdict(set)
    centers=defaultdict(list)
    for r in rows:
        if arm=='strict' and r.rule!='strict':continue
        a=r.slots
        for i,t in enumerate(a):
            if t is None:continue
            clues=[(side,a[j]) for side,j in [('L',i-1),('R',i+1)] if 0<=j<len(a) and a[j]]
            if r.fold!=fold:
                if clues:owner[t].add(r.sheet);table[t].update(clues)
            elif len(clues)==2 and len(t)>=3:centers[r.page,r.kind,len(t),t[0],t[-1]].append(((r.loc,r.kind,i),t,clues))
    present=set().union(*table.values())
    result={}
    for values in centers.values():
        for (i,x,g),(j,y,h) in combinations(sorted(values),2):
            if i[0]==j[0] or x==y or min(len(owner[x]),len(owner[y]))<=1:continue
            keep=lambda k:k in present and not (table[x][k]+table[y][k]) and not close(k[1],x) and not close(k[1],y)
            a,b=tuple(filter(keep,g)),tuple(filter(keep,h))
            if a and b:result[i,j]=((tuple(sorted([x,y])),(a,b)),x<y)
    return table,result
def audit(rows,fold,arm,C,questions,answers,positions,pred):
    D,r=independent(rows,fold,arm)
    assert D==C and len(r)==len(questions)==len(positions)
    degree=Counter(x for e in r for x in e)
    assert {e:(q,t) for e,q,t in zip(positions,questions,answers)}==r
    pooled=defaultdict(Counter)
    for z,val in D.items():
        for (kind,y),n in val.items():pooled[z][kind,len(y),y[0],y[-1]]+=n
    for i in range(min(6,len(pred))):
        k=i*len(pred)//min(6,len(pred))
        w,g=questions[k]
        for d,co in enumerate([D,pooled]):
            memo={}
            cols=Counter()
            for b in co.values():cols.update(b)
            def score(x,c):
                j=(c[0],len(c[1]),c[1][0],c[1][-1]) if d else c
                val=F(cols[j],sum(cols.values()))
                for z,t in co.items():
                    if j not in t:continue
                    val+=sum(F(co[x][u]*t[u]*t[j],sum(co[x].values())*cols[u]*sum(t.values()))
                             for u in co[x].keys()&t.keys())
                return val/2
            assert abs(odds(score,w,g)-pred[k]['log_odds'][d])<1e-9
    return degree
if __name__=='__main__':
    assert __debug__
    tests()
