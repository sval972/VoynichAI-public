"""Coherent attainable denominators. Pure invented-input and in-memory arithmetic."""
import sys,itertools,random
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cut_ranges as fast
import cut_reference as slow
def frontier(a,b):
    # Max cardinality can be counted greedily. Take the earliest available
    # adjacent link: if skipped in an optimum, exchange its second endpoint.
    states={('',0,0):''}
    for x,y in zip(a,b,strict=True):
        new={}
        for p,q in itertools.product(fast.v.options(x),fast.v.options(y)):
            t=fast.v.symbol(p,q);u=t if t in ('A','B') else ''
            for (last,d,l),wit in states.items():
                match=bool(last and u and last!=u)
                key=('' if match else u,d+bool(u),l+match)
                new.setdefault(key,wit+t)
        states=new
    witnesses={(d,l):t for (_,d,l),t in states.items()}
    for (d,l),t in witnesses.items():
        v,_=fast.v.binary(t)
        assert v[1]==l and 2*l+v[2]+v[3]==d
    return sorted(witnesses)
def independent(a,b):
    # Longest links via parity of maximal alternating stretches, scanned backward.
    layer={('',0):{(0,0)}}
    for i in reversed(range(len(a))):
        z=defaultdict(set)
        for p in ('01' if a[i]=='?' else a[i]):
            for q in ('01' if b[i]=='?' else b[i]):
                c='' if p==q else p
                for (last,n),paths in layer.items():
                    close=not c or last==c
                    state=(c,int(bool(c)) if close else n+1)
                    z[state].update((d+int(p!=q),l+(n//2 if close else 0)) for d,l in paths)
        layer=z
    return sorted({(d,l+n//2) for (_,n),s in layer.items() for d,l in s})
def row(a,b):
    x,y,I,U=fast.bounds(a,b)
    assert (x,y,I,U)==slow.factor(a,b)
    V=frontier(a,b)
    assert V==independent(a,b)
    # Reversal of the editions swaps directions but preserves undirected mass.
    lo,hi,P,Q=fast.bounds(b,a)
    for d,e in [(x,lo),(y,hi)]:
        assert all(d[j]==e[j] for j in ('common','neither','discordant','links','ways','residual','forced','possible'))
        assert d['right_min']==e['left_min'] and d['right_max']==e['left_max']
        assert d['IT']==e['ZL'] and d['leftoverIT']==e['leftoverZL']
    assert {(j,i) for i,j in I}==P and {(j,i) for i,j in U}==Q
    for n,A in enumerate((x,y)):
        pick=(min,max)[n]
        for k,values in [('discordant',[d for d,l in V]),('links',[l for d,l in V]),
                ('residual',[d-2*l for d,l in V])]:
            assert A[k]==pick(values)
        A['margin']=pick(4*l-d for d,l in V)
        A['discord_rows']=int(A['discordant']>0)
        A['link_rows']=int(A['links']>0)
        A['ambiguous_rows']=int(A['ways']>1)
        A['universal']=len(I);A['universalR']=sum(i<j for i,j in I);A['universalL']=len(I)-A['universalR']
        A['ever']=len(U)
    return x,y,tuple(V)
def ratio(hist,sign):
    if not any(any(d for d,l in v) for v in hist):return None
    d,l=1,0;seen=set()
    while True:
        assert (d,l) not in seen
        seen.add((d,l))
        # Each row chooses one jointly attainable point. Prefer larger D on ties.
        choices=Counter()
        for v,k in hist.items():
            choices[max(v,key=lambda t:(sign*(t[1]*d-t[0]*l),t[0]))]+=k
        D=sum(u*k for (u,v),k in choices.items());L=sum(v*k for (u,v),k in choices.items())
        if D==0:
            # If the initial bound is below all positive ratios and D=0 is
            # attainable, initialize with a feasible nonzero point instead.
            D=sum(max(v)[0]*k for v,k in hist.items())
            L=sum(max(v)[1]*k for v,k in hist.items())
        assert D>0
        if d*L==D*l:
            # Independent optimality certificate on each distinct frontier.
            r=F(2*L,D)
            assert sum(k*max(sign*(2*v*r.denominator-u*r.numerator) for u,v in s) for s,k in hist.items())==0
            return r,D,L,sorted((u,v,k) for (u,v),k in choices.items())
        d,l=D,L
def equal(ranges):
    # Each sheet is independently completable. A sheet with D=0 contributes
    # no defined ratio. Optimize over every possible set of undefined sheets.
    mandatory=[(a,b) for req,a,b in ranges if req]
    maybe=[(a,b) for req,a,b in ranges if not req and a is not None]
    res=[]
    for j in (0,1):
        v=sum((x[j] for x in mandatory),F())
        n=len(mandatory);opts=[v/n] if n else []
        for z in sorted([x[j] for x in maybe],reverse=bool(j)):
            n+=1;v+=z;opts.append(v/n)
        res.append((min,max)[j](opts) if opts else None)
    return tuple(res),[len(mandatory),len(mandatory)+len(maybe)]
def brute():
    for n in range(5):
        for z in itertools.product('01?',repeat=n*2):
            a=''.join(z[:n]);b=''.join(z[n:])
            V=sorted({(d['discordant'],d['links']) for x,y in slow.resolutions(a,b) for d,I,U in [slow.actual(x,y,slow.brute)]})
            assert V==frontier(a,b)==independent(a,b)
    g=random.Random(214007)
    for i in range(300):
        sheets=[]
        for _ in range(1+g.randrange(4)):
            A=[''.join(g.choices('01?',k=4)) for _ in range(2)]
            sheets.append(row(*A)[2])
        combos=list(itertools.product(*sheets))
        r=[F(2*sum(l for d,l in t),sum(d for d,l in t)) for t in combos if any(d for d,l in t)]
        z=[[F(2*l,d) for d,l in t if d] for t in combos]
        e=[sum(v)/len(v) for v in z if v]
        eq,size=equal([(all(d for d,l in t),min(V,default=None),max(V,default=None))
                      for t in sheets for V in [[F(2*l,d) for d,l in t if d]]])
        lengths=list(map(len,z))
        assert size==[min(lengths),max(lengths)]
        assert eq==(min(e,default=None),max(e,default=None))
        for sign,ff in [(-1,min),(1,max)]:
            result=ratio(Counter(sheets),sign)
            assert (result[0] if result else None)==ff(r,default=None)
    # Separate extremal division and link counts can give impossible quotients.
    A=row('100','0?0')
    assert ratio(Counter([A[2]]),1)[0]==1 and 2*A[1]['links']/A[0]['discordant']==2
if __name__=='__main__':
    assert __debug__
    brute();print('joint denominator and optional-sheet checks passed')
