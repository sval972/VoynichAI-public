"""Binomial inversion and total-specific deletion ceilings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_scope import *
from dl_leaves import data,pages
import dl_C as c
def combine(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,v in enumerate(a):
        for j,w in enumerate(b):out[i+j]+=v*w
    return out
def invert(a,b):
    n=len(a);F0=[1];A=Counter(a);B=Counter(b)
    for x in set(a)&set(b):
        F0=combine(F0,[math.comb(A[x],k)*math.comb(B[x],k)*math.factorial(k) for k in range(1+min(A[x],B[x]))])
    out=[0]*len(F0)
    for k in reversed(range(len(out))):
        out[k]=math.factorial(n-k)*F0[k]-sum(math.comb(j,k)*out[j] for j in range(k+1,len(out)))
    assert min(out)>=0 and sum(out)==math.factorial(n)
    return out
def mean0(v):return F(sum(i*x for i,x in enumerate(v)),sum(v))
def tails(v,m):return F(sum(v[m:]),sum(v))
def dct(v):return {str(i):x for i,x in enumerate(v) if x}
def check(C,G):
    B={};n=0
    for t in C:
        v=invert(t['a'],t['b'])
        if len(dct(v))==1:
            assert t['kind']!='mobile';continue
        assert t['kind']=='mobile'
        h=t['q'];B[h]=combine(B.get(h,[1]),v)
        n+=len(t['a'])
    assert {h:dct(v) for h,v in B.items()}==G['by']
    z=[1]
    for a in B.values():z=combine(z,a)
    assert dct(z)==G['hist']
    cut=[m for m,x in enumerate(z) if x and tails(z,m)<=F(1,20) and (m-mean0(z))*10>=n]
    assert min(cut,default=None)==G['cut']
    allowed={}
    for m in cut:
        t=[1]
        for h,v in B.items():
            # For a fixed total m, no omitted group may absorb the entire excess.
            t=combine(t,[x if m-j>mean0(z)-mean0(v) else 0 for j,x in enumerate(v)])
        allowed[m]=t[m]
    for r,k in [(1,'null'),(9,'plant')]:
        assert F(G[k])==F(sum(x*r**m for m,x in allowed.items()),sum(x*r**m for m,x in enumerate(z)))
def reconstruct(L,X):
    Y=defaultdict(lambda:[{},{}])
    for i,t in L.items():
        for j,p in enumerate(pages(i)):
            for a,(_,U) in X.items():
                if a.partition('.')[0]!=p:continue
                for k,s0 in U.items():
                    z=tuple(t['cell']),s0
                    Y[z][j].setdefault(i,set()).add((a,k))
    return {z:tuple((next(iter(u)),frozenset(next(iter(u.values())))) for u in P)
             for z,P in Y.items() if list(map(len,P))==[1,1]}
def verify(L,V,t):
    G=defaultdict(list)
    for (s0,v),((a,_),(b,_)) in V.items():G[s0,v[0],v[-1],len(v)].append((a,b))
    z=[1];m=0;n=0;l=0;other=0;r=0
    for P in G.values():
        a,b=zip(*P);h=invert(a,b);l+=next(i for i,x in enumerate(h) if x)
        if sum(x>0 for x in h)>1:
            z=combine(z,h);n+=len(P);r+=1;m+=sum(x==y for x,y in P)
            other+=sum(x!=y and L[x]['h']==L[y]['h'] for x,y in P)
    assert t['total'][0]==len(V) and t['total'][1]==sum(a[0]==b[0] for a,b in V.values())
    assert t['forced']==l and t['cells']==r and t['variable']==[n,m,other,n-m-other]
    assert F(t['expected'])==mean0(z) and t['maximum']==len(z)-1
    assert t['minimum']==next(i for i,x in enumerate(z) if x)
    if n:assert F(t['tail'])==tails(z,m) and F(t['gain'])==(m-mean0(z))/n
    else:assert t['tail']==t['gain']==None
def audit(L,X,w,t):
    V=reconstruct(L,X[w]);Z=reconstruct(L,X[W[1-W.index(w)]])
    verify(L,V,t['all'])
    for h,r in t['by'].items():verify(L,{z:v for z,v in V.items() if z[0][0]==h},r)
    for h,r in t['omit'].items():
        drop={i for i,v in L.items() if h in ['leaf '+str(i),v['h'],q(v['h'])]}
        verify(L,{z:v for z,v in V.items() if not drop.intersection(i for i,u in v)},r)
    verify(L,{z:v for z,v in V.items() if v==Z.get(z)},t['others']['common'])
    verify(L,{z:v for z,v in V.items() if all(len(u)==1 for i,u in v)},t['others']['once'])
    full=t['all'];M=full['variable'][1]
    g=[10*(M-F(full['expected']))>=full['variable'][0],20*F(full['tail'])<=1,
       all(M-a['variable'][1]>F(full['expected'])-F(a['expected']) for a in t['by'].values())]
    assert t['gates']==g and t['ok']==all(g)
def fixture():
    c.fixture()
    for a,b in itertools.product(itertools.combinations_with_replacement('abc',4),repeat=2):
        assert c.hist(a,b)=={int(k):v for k,v in dct(invert(a,b)).items()}
    C=[dict(a=[1,2],b=[1,2],kind='mobile',q=str(i//2)) for i in range(6)]
    z=c.exact(C);check(C,json.loads(src.encode(z)))
    for r,k in [(9,'plant'),(1,'null')]:
        a=b=0
        for x in itertools.product([0,2],repeat=6):
            m=sum(x);b+=r**m
            if m>=z['cut'] and min(m-x[t]-x[t+1] for t in [0,2,4])>4:a+=r**m
        assert F(a,b)==F(z[k])
    L={i:dict(h='q%d-1'%(i//2),cell=['q%d'%(i//2),'1','H','A']) for i in range(2,8)}
    T={p+'.3':([],{1:'a'+str(i%2)+'x',2:'b'+str(i%2)+'x'}) for i in L for p in pages(i)}
    V=c.events(L,T)
    audit(L,dict(IT=T,ZL=T),'IT',c.grade(L,V,set(V)))
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1]=='cal':
        G=read('booksC')
        for w,t in read('margins').items():check(t['cells'],G[w])
        print('Conditional laws and both power calculations verified')
    else:assert sys.argv[1]=='test'
