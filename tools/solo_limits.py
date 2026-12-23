"""Whole-line denominator optimization, independent root check, idealized credit power."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from math import ceil
def mean(v):
    v=list(v)
    return sum(v,F())/len(v) if v else None
def extremum(groups,sign):
    # Optimize sign * score. Each option is (twice credit, count).
    required=[];optional=[]
    for h,lines in groups.items():
        states={0:(0,0)}
        for opts in lines:
            new={}
            for n,(s,b) in states.items():
                for j,(v,m) in enumerate(opts):
                    r=s+sign*v
                    if n+m not in new or r>new[n+m][0]:
                        new[n+m]=(r,b+j)
            states=new
        choices=[(F(s,2*n),n,b) for n,(s,b) in states.items() if n]
        if choices:
            z,n,b=max(choices)
            (optional if 0 in states else required).append((z,h,n,b))
    opt=sorted(optional,reverse=True)
    if not opt and not required:return None
    z,j=max((mean(t[0] for t in required+opt[:j]),j) for j in range(len(opt)+1) if required or j)
    wit={h:[str(sign*t),n,b] for t,h,n,b in required+opt[:j]}
    return dict(value=str(sign*z),mandatory=len(required),optional=len(opt),included=j,witness=wit)
def ratio(options):
    # At trial value r maximize sum(score - count*r). Enforce a nonempty choice.
    r=F()
    for _ in range(500):
        selected=[]
        rescue=[]
        for line in options:
            v=[(F(s,2)-r*n,n,s) for s,n in line]
            best=max(v)
            selected.append(best)
            rescue.extend(t for t in v if t[1])
        if not rescue:return None
        if not sum(t[1] for t in selected):selected=[max(rescue)]
        nxt=F(sum(t[2] for t in selected),2*sum(t[1] for t in selected))
        if nxt==r:return r
        r=nxt
    raise ArithmeticError
def solve(groups):
    ans=[]
    for sign in (-1,1):
        best=extremum(groups,sign)
        options=[]
        for lines in groups.values():
            z=ratio([[(sign*v,n) for v,n in opts] for opts in lines])
            if z!=None: options.append([(z*2,1)]+([(0,0)] if all(any(n==0 for _,n in opts) for opts in lines) else []))
        b=ratio(options)
        assert (best==None and b==None) or (best and sign*F(best['value'])==b)
        ans.append(best)
    return ans
def whole(A,lists):
    m,n=[{(p,j,k):h for p,j,k,h in v} for v in A]
    assert not any(x[:2] in {(p,j) for p,j,k in n} for x in m.keys()-n.keys())
    assert all(m[x]==n[x] for x in m.keys()&n.keys())
    tab=[]
    for items,rows in zip(lists,(m,n)):
        t=defaultdict(list)
        for d,v in items:
            assert rows[d.row]==d.sheet
            t[d.row].append(v)
        tab.append(t)
    groups=defaultdict(list)
    for x in sorted(set(tab[0])|set(tab[1])):
        line=[]
        for i,dic in enumerate((m,n)):
            if x in dic:
                t=tab[i][x]
                line.append((sum(t),len(t)))
        groups[m.get(x,n.get(x))].append(line)
    return solve(groups)
def power(D):
    by=Counter(d.sheet for d in D)
    out={}
    for unit in ('line','sheet','gathering'):
        weights=Counter()
        for d in D:
            u={'line':d.row,'sheet':d.sheet,'gathering':d.sheet.split('-')[0]}[unit]
            weights[u]+=F(1,by[d.sheet])
        assert sum(weights.values())==len(by)
        def calc(p,upper):
            counts=[1]
            K=512
            for w in weights.values():
                k=ceil(w*K) if upper else int(w*K)
                new=[0]*(len(counts)+k)
                for j,v in enumerate(counts):
                    if v:
                        new[j]+=v*(p.denominator-p.numerator)
                        new[j+k]+=v*p.numerator
                counts=new
            assert sum(counts)==p.denominator**len(weights)
            return float(F(sum(counts[ceil(F(14,25)*K*len(by)):]),sum(counts)))
        out[unit]=dict(units=len(weights),limits={str(p):[calc(p,b) for b in (False,True)] for p in [F(1,2),F(3,5),F(3,4)]})
    return out
