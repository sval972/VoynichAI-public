"""Exact tests under independent labeled permutations conditional on margins."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_margins import *
def conv(A,B):
    C=Counter()
    for x,t in A.items():
        for y,v in B.items():C[x+y]+=v*t
    return C
def mu(H):return F(sum(n*w for n,w in H.items()),sum(H.values()))
def hist(a,b):
    H=Counter(sum(x==y for x,y in zip(a,p)) for p in itertools.permutations(b))
    lo,hi,m=limits(a,b)
    assert (min(H),max(H),mu(H))==(lo,hi,m)
    return H
def law(C):
    G={};counts=defaultdict(int)
    for v in C:
        if v['kind']!='mobile':continue
        a,b,h=v['a'],v['b'],v['q']
        G[h]=conv(G.get(h,{0:1}),hist(a,b))
        counts[h]+=len(a)
    Z={0:1}
    for V in G.values():Z=conv(Z,V)
    return G,Z,counts
def tail(H,j):return F(sum(n for m,n in H.items() if m>=j),sum(H.values()))
def eligible(H,j,n):return j-mu(H)>=F(n,10) and tail(H,j)<=F(1,20)
def power(G,Z,n,t):
    # Keep total matches and largest individual gathering excess.
    P={(0,None):1}
    for H in G.values():
        U=Counter();m=mu(H)
        for (v,d),a in P.items():
            for j,b in H.items():
                U[v+j,j-m if d is None else max(d,j-m)]+=a*b*t**j
        P=U
    tot=sum(P.values());m=mu(Z)
    assert tot==sum(x*t**j for j,x in Z.items())
    return F(sum(z for (v,d),z in P.items() if eligible(Z,v,n) and v-m>d),tot)
def exact(C):
    G,Z,N=law(C);n=sum(N.values())
    poss=[j for j in Z if eligible(Z,j,n)]
    return dict(by=G,hist=Z,n=N,cut=min(poss) if poss else None,null=str(power(G,Z,n,1)),plant=str(power(G,Z,n,9)))
def control():
    T=read('margins')
    G={w:exact(T[w]['cells']) for w in W}
    V={}
    for k in ['null','plant']:
        a,b=[F(G[w][k]) for w in W]
        V[k]=list(map(str,[max(F(0),a+b-1),min(a,b)]))
    V['passed']=all(F(z['null'])<=F(1,20) and F(z['plant'])>=F(4,5) for z in G.values())
    save('booksC',G);save('gateC',V);print(V)
    for w,x in G.items():print(w,x['cut'],float(F(x['null'])),float(F(x['plant'])))
def events(L,X):
    a,b=[index(L,X,k) for k in 'rv']
    out={}
    for z in sorted(a.keys()&b.keys()):
        out[z]=(location(a[z]),location(b[z]),tuple(sorted(a[z])),tuple(sorted(b[z])))
    return out
def classes(V):
    J=group(V,cell)
    return [(dict(q=k[0][0],a=a,b=b,kind=category(a,b)),T) for k,T in J.items()
            for a,b in [(sorted(V[t][0] for t in T),sorted(V[t][1] for t in T))]]
def evaluate(L,V):
    C=classes(V)
    Z=[t for m,T in C if m['kind']=='mobile' for t in T]
    def matches(J):
        n=sum(V[t][0]==V[t][1] for t in J)
        other=sum(V[t][0]!=V[t][1] and L[V[t][0]]['h']==L[V[t][1]]['h'] for t in J)
        return [len(J),n,other,len(J)-n-other]
    l=sum(limits(m['a'],m['b'])[0] for m,T in C)
    M=matches(Z)
    H=law([m for m,T in C])[1]
    return dict(total=matches(V),forced=l,constant=matches([t for t in V if t not in Z]),
        variable=M,cells=sum(m['kind']=='mobile' for m,T in C),expected=str(mu(H)),minimum=min(H),maximum=max(H),
        gain=str((M[1]-mu(H))/len(Z)) if Z else None,tail=str(tail(H,M[1])) if Z else None)
def grade(L,V,common):
    C=classes(V);D0={};by={};omit={}
    for i,(m,T) in enumerate(C):D0[i]=sum(V[t][0]==V[t][1] for t in T)
    for h in sorted({q(t['h']) for t in L.values()}):
        by[h]=evaluate(L,{z:v for z,v in V.items() if z[0][0]==h})
        omit[h]=evaluate(L,{z:v for z,v in V.items() if z[0][0]!=h})
    for h in sorted({t['h'] for t in L.values()}):
        omit[h]=evaluate(L,{z:v for z,v in V.items() if h not in [L[i]['h'] for i in v[:2]]})
    for i in L:omit['leaf '+str(i)]=evaluate(L,{z:v for z,v in V.items() if i not in v[:2]})
    T=evaluate(L,V)
    others={'once':evaluate(L,{z:v for z,v in V.items() if len(v[2])==len(v[3])==1}),
            'common':evaluate(L,{z:v for z,v in V.items() if z in common})}
    gates=[F(T['gain'])>=F(1,10),F(T['tail'])<=F(1,20),all(omit[h]['gain'] and F(omit[h]['gain'])>0 for h in by)]
    return dict(all=T,by=by,omit=omit,others=others,M=D0,gates=gates,ok=all(gates))
def measure():
    guard('preC');begin('measureC');L,I=data();R,X=project()
    U=read('margins')
    for w in W:assert count(L,census(L,X[w]))==U[w]
    Y={w:events(L,X[w]) for w in W}
    common={z for z in Y['IT'].keys()&Y['ZL'].keys() if Y['IT'][z]==Y['ZL'][z]}
    from dl_checkC import audit
    out={}
    for w,V in Y.items():
        assert [m for m,T in classes(V)]==U[w]['cells']
        t=grade(L,V,common);audit(L,X,w,t)
        out[w]=t;print(w,t['all'],t['gates'])
    save('outC',out);save('auditC',{'ok':True})
def fixture():
    testC()
    H=hist('ABBC','AABC')
    assert H=={0:6,1:10,2:4,3:4} and mu(H)==F(5,4)
    assert sum((x-mu(H))**2*k for x,k in H.items())/24==F(49,48)
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1]!='test':
        guard('scope','intake','masks','lockC')
        if sys.argv[1]=='cal':control()
        elif sys.argv[1]=='real':measure()
        else:raise ValueError
