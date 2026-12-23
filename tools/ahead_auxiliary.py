"""Independent exact checks, no native scoring."""
import sys,json,math
from pathlib import Path
from itertools import product,permutations
from statistics import fmean
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ahead_frame as a
def selection():
    X=[(i,j) for i,j in product(range(2),repeat=2) for _ in range(2)]
    score=lambda i,j:math.log2(4/3 if i==j else 2/3)
    run=lambda v:fmean(score(*t) for t in v)
    visible=X[:3]+X[4:5]+X[6:]
    assert len(visible)==6 and sum(i==j for i,j in visible)==4
    a1=[run(visible+[(0,i),(1,j)]) for i,j in product(range(2),repeat=2)]
    assert abs(min(a1)-run(X))<1e-12
    return [run(visible),run(X),min(a1),max(a1)]
def cue(x):
    return F(int(x[-2]==3))-F(x[:-1].count(3),len(x)-1)
def history():
    seq=list(product((2,3,4),(2,3,4),(3,4)))
    for v in seq:
        assert cue(v)==-cue((v[1],v[0],v[2]))
    def tab(v):
        return [str(sum(map(cue,v))/len(v)),str(sum(cue(x)*(x[2]==3) for x in v)/len(v))]
    alt=[(2,3,3),(3,2,4)]
    assert tab(alt)==['0','1/4']
    # Visible if last span agrees with the outcome. No effect in the complete population.
    keep=[x for x in seq if (x[1]==3)==(x[2]==3)]
    return {name:[len(v),*tab(v)] for name,v in dict(uniform=seq,selected=keep,
          repeated=[(3,3,3),(4,4,4)],local=alt,reverse=[(3,2,3),(2,3,4)]).items()}
def power(n):
    # Illustrative one-sided inclusive exact binomial on independent cluster signs.
    tail=lambda k,p:sum(F(math.comb(n,j))*p**j*(1-p)**(n-j) for j in range(k,n+1))
    k=next(j for j in range(n+2) if tail(j,F(1,2))<=F(1,20))
    assert tail(k,F(1,2))<=F(1,20)<tail(k-1,F(1,2))
    return dict(units=n,need=k,size=float(tail(k,F(1,2))),power75=float(tail(k,F(3,4))))
def support():
    v,h,f=a.layout()
    out={}
    for w in a.V:
        z={}
        C=list(a.forward(v[w],h,f))
        # Availability only. No native mark value.
        measurable={k for k,(_,why) in a.grades(v[w],C).items() if why in ('0','1')}
        for lab,test in [('two',lambda m:True),('mixed_all',lambda m:len(set(m))==2),
                         ('mixed_last2',lambda m:m[-1]!=m[-2])]:
            for mode in ('prospective','graded'):
                t=[c for c in C if len(c.history)>=2 and test([i==c.k+1 for i in c.history])
                   and (mode=='prospective' or c.key in measurable)]
                groups=a.Counter(a.q(c.row) for c in t)
                pages=set(c.row.page for c in t)
                z[lab+mode]=dict(n=len(t),page=power(len(pages)),gathering=power(len(groups)),byq=groups,
                            sheets=len(set(c.row.sheet for c in t)),maxpage=max(a.Counter(c.row.page for c in t).values(),default=0))
                assert len(t)==a.load('roster')[w]['history'].get(lab+':all',{}).get(mode,0)
        out[w]=z
    return out
def pair_examples():
    def addresses(seq,k):
        return [(sum(seq[:i])+k,int(n==k+1)) for i,n in enumerate(seq[:-1]) if n>k]
    assert [addresses(x,2) for x in [[3,5,1],[4,3,1],[3,1,4,1]]]==[[(2,1),(5,0)],[(2,0),(6,1)],[(2,1),(6,0)]]
    for seq in product(range(1,7),repeat=5):
        for k in range(1,5):
            for (a1,y),(b,z) in zip(addresses(seq,k),addresses(seq,k)[1:]):
                assert b-a1!=k+1 or y
if __name__=='__main__':
    pair_examples()
    out=dict(selection=selection(),histories=history(),support=support())
    print(out)
    a.put('auxiliary',out)
