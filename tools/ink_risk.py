import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
"""N. Bounds on invented signs over the IT-only graph. No sampled trial."""
from ink_exposure import loss,test
from ink_sign import k,tail,Q
from math import comb
def bound(f,p):
    n=f+1
    while tail(n,f+1,p)<Q(19,20):n+=1
    # Independently check the lower tail with integers.
    a,b=p.numerator,p.denominator
    low=lambda x:20*sum(comb(x,j)*a**j*(b-a)**(x-j) for j in range(f+1))<=b**x
    assert low(n) and not low(n-1)
    return n
def study():
    V=get('ledger');assert build()==V
    R,S,P=V['lines'],V['sites'],V['pairs']
    _,meta=s.scope()
    def tag(i,c):
        a=S[i];r=R[a['line']]
        return {'site':i,'line':a['line'],'sheet':r['sheet'],'gathering':r['gathering'],'hand':meta[r['page']][3] or 'unassigned','string':a['type']}[c]
    N=get('cert00')
    def risk(L):
        # Starting with all margins +1, reduce a split by 2 or increase a join by 2.
        E=[sorted(P[p],key=lambda i:-S[i]['cuts'][3]) for p in L]
        out={}
        for c in ['site','line','sheet','gathering','hand','string']:
            pairs=[tuple(tag(i,c) for i in e) for e in E]
            dirs=[Counter(x[i] for x in pairs if x[0]!=x[1]) for i in [0,1]]
            out[c]=dict(units=len(set(itertools.chain.from_iterable(pairs))),
                       common=[max(t.values(),default=0) for t in dirs],
                       missing=[loss(pairs,j) for j in range(1,4)] if c in ('site','sheet') else [loss(pairs,1)])
            if c in ('hand','gathering'):
                out[c]['assigned']=[max([v for k,v in t.items() if k!='unassigned'] or [0]) for t in dirs]
                out[c]['unknown_pairs']=sum('unassigned' in p for p in pairs)
                assert out[c]['common']==[max(sum(1+sign*2*((a==x)-(b==x))<0 for a,b in pairs)
                     for x in set(itertools.chain.from_iterable(pairs))) for sign in [-1,1]]
        return out
    A={'all':risk(P)}
    for name in ['sheet','omit q20','omit q13']:
        for i,(L,_) in enumerate(N[name]):A[name+str(i)]=risk(L)
    curves={}
    for n in range(14,21):
        curves[n]={}
        for j in range(4):
            m=n-j
            # need wins to survive arbitrary flips with n held fixed, or arbitrary removals.
            curves[n][j]=dict(flip=k(n)+j,missing=k(m)+j if m>=14 else None,
              power80=str(tail(n,k(n)+j,Q(4,5))),fixed=k(n),remaining=m)
            for x in range(n+1):
                if n==14 or j==1:
                    y=[1]*x+[0]*(n-x)
                    lo=min(x-sum(y[i] for i in h) for h in itertools.combinations(range(n),j))
                    assert lo==max(x-j,0)
    samples={pct:[bound(j,Q(pct,100)) for j in range(3)] for pct in (1,2,5,10)}
    print(samples)
    for k0,v in A.items():
        print(k0,v['site']['missing'],v['sheet']['missing'],v['string']['units'],*[v[t]['common']+[v[t]['missing'][0]] for t in ('gathering','hand')])
    return json.loads(encode(dict(risk=A,curves=curves,sample=samples)))
if __name__=='__main__':
    safe();test();v=study()
    if sys.argv[1:]==['write']:save('risk',v)
    else:assert sys.argv[1:]==['verify']
    assert get('risk')==v
