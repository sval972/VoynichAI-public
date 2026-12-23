"""Split versus whole. Only permissions in the research assignment."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_offers import *
def cells(M,sheet=False):
    R=M['records']
    return list(group(range(len(R)),lambda i:tuple(R[i]['cell'])+((R[i]['h'],) if sheet else ())).values())
def maps(M,g,n,sheet=False):
    L=cells(M,sheet)
    for _ in range(n):
        z=list(range(len(M['records'])))
        for G in L:
            p=G.copy();g.shuffle(p)
            for i,j in zip(G,p):z[i]=j
        yield z
def design(M):
    R=M['records'];E=M['edges']
    drops=[set([R[x]['h'],R[y]['h'],q(R[x]['h']),q(R[y]['h'])]) for x,y in E]
    def weights0(L):
        n=Counter(R[E[i][0]]['c'] for i in L)
        return [(i,1/(len(n)*n[R[E[i][0]]['c']])) for i in L]
    return weights0(range(len(E))),{h:weights0([i for i,T in enumerate(drops) if h not in T]) for h in sorted(set.union(*drops))}
def dot(g,x):return math.fsum(g[i]*w for i,w in x)
def grade(P,G,C,D0):
    wt,omit=P
    v=dot(G,wt);credit=dot(C,wt);t=1+sum(x>=v-1e-12 for x in D0)
    V={h:dot(G,L) for h,L in omit.items()}
    gates=[v>=.01,credit>=.55,min(V.values())>0,t<=(len(D0)+1)//20]
    return dict(value=v,credit=credit,rank=t,ties=sum(abs(x-v)<=1e-12 for x in D0),omit=V,draws=D0,gates=gates,ok=all(gates))
def cue(M,P,w,i,arm):
    R=M['records'];E=M['edges']
    L=[sd('A',i,r['a'],r['i'],r['n']).randrange(100) for r in R]
    c=[int(t<50 if arm=='null' else (t<85)==(r['n']==2)) for t,r in zip(L,R)]
    D0=[];g=sd('A',w,i,arm,'perm')
    values=[math.log2(2/17),0,math.log2(32/17)]
    for z in maps(M,g,39):
        D0.append(dot([values[c[z[b]]-c[z[a]]+1] for a,b in E],P[0]))
    V=[c[b]-c[a]+1 for a,b in E]
    t=grade(P,[values[x] for x in V],[x/2 for x in V],D0)
    return dict(t,cue=c)
def controls():
    A=read('offers');P={w:design(M) for w,M in A.items()}
    Z={a:[{w:cue(M,P[w],w,i,a) for w,M in A.items()} for i in range(40)] for a in ['null','plant']}
    G=calibration(Z);save('booksA',Z);save('gateA',G);print(G)
def bank(R,X):
    D0=defaultdict(list)
    for a,(_,V) in X.items():
        for i in V:
            if i+1 in V:D0[R[a]['h']].append((V[i],V[i+1]))
    return D0
def counts(L):
    C=Counter()
    for a,b in L:
        for j,(t,e) in enumerate([(b,a),(a,b)]):
            C[j]+=1;C[j,None,e]+=1
            for key in (t,shape(t)):C[j,key]+=1;C[j,key,e]+=1
    return C
def train(D0):
    all0=counts(itertools.chain.from_iterable(D0.values()))
    local={h:counts(V) for h,V in D0.items()}
    def fold(deny):
        def n(*key0):return all0[key0 if len(key0)>1 else key0[0]]-sum(local[h][key0 if len(key0)>1 else key0[0]] for h in deny if h in local)
        size=[sum(n(j,None,e)>0 for e in {v[j] for L in D0.values() for v in L}) for j in [0,1]]
        def prob(t,e,j):
            u=F(n(j,None,e)+1,n(j)+size[j]+1)
            z=shape(t);s0=(n(j,z,e)+8*u)/(n(j,z)+8)
            return s0,(n(j,t,e)+8*s0)/(n(j,t)+8),int(not n(j,None,e))
        return prob
    return fold
def ratios(model,c,seam,ext):
    v=[]
    for j,t in enumerate((c[:seam],c[seam:])):
        S,A,u=model(t,ext[j],j);B,D0,_=model(c,ext[j],j)
        v.extend([S/B,A/D0,u])
    return tuple(v)
@lru_cache(300000)
def scores(a,b):
    def p(x,y):return y/(x+y)
    s0=p(a[0]*a[3],b[0]*b[3]);v=p(a[1]*a[4],b[1]*b[4])
    return [math.log2(v/s0),(int(v>=F(1,2))+int(v>F(1,2)))/2,-math.log2(s0),-math.log2(v),
        int(s0==F(1,2)),int(v==F(1,2)),int((s0*2-1)*(v*2-1)<0),
        math.log2(p(a[1],b[1])/p(a[0],b[0])),math.log2(p(a[4],b[4])/p(a[3],b[3])),
        a[2]+a[5]+b[2]+b[5],(int(s0>=F(1,2))+int(s0>F(1,2)))/2]
def keys0(X,sites,U,M):
    def key1(s0):
        a,i,n=s0;words=X[a][0]
        return (a,''.join(words),tuple(sum(map(len,words[:t])) for t in (i-1,i,i+n,i+n+1)),U[s0][1:3])
    return [(key1(sites[a]),key1(sites[b])) for a,b in M['edges']]
def material(R,X,M,sites,U):
    E=M['edges'];G=cells(M);by={i:v for v in G for i in v}
    D0=bank(R,X);fit=train(D0)
    avail,_=occurrences(R,X)
    ext=[tuple(X[a][1][t] for t in [i-1,i+n]) for a,i,n in sites]
    S={};Q={};F0={};ID=[]
    for i,(a,b) in enumerate(E):
        h,c,_,k=U[sites[a]];t,c0,seam,m=U[sites[b]]
        assert (t,c)==(h,c0) and m!=k
        deny=tuple(sorted([m,k]));ID.append(deny)
        F0.setdefault(deny,[]).append(i)
    for deny,J in F0.items():
        for outer in (False,True):
            ban=set(deny)
            if outer:
                if any(q(h)=='q20' for h in deny):continue
                ban.update(h for h in D0 if q(h)=='q20')
            f=fit(ban)
            for i in J:
                a,b=E[i];_,c,t,_=U[sites[b]]
                if outer:
                    if all(any(q(h)!='q20' and h not in ban for h in avail[x]) for x in (c,c[:t],c[t:])):
                        Q[i]=scores(*(ratios(f,c,t,ext[j]) for j in [a,b]))
                else:
                    key0=(deny,M['records'][a]['c'])
                    if key0 not in S:S[key0]={}
                    for j in by[a]:
                        if j not in S[key0]:S[key0][j]=ratios(f,c,t,ext[j])
    return [S[h,M['records'][E[i][0]]['c']] for i,h in enumerate(ID)],Q,ext
def main(w,R,X,M,sites,U,common):
    E=M['edges'];L=M['records'];P=design(M)
    S,Q,ext=material(R,X,M,sites,U)
    obs=[scores(t[a],t[b]) for t,(a,b) in zip(S,E)]
    K=defaultdict(list);freq=Counter(L[a]['c'] for a,b in E)
    top=min(freq,key=lambda t:(-freq[t],t))
    for i,(a,b) in enumerate(E):
        x,y=L[a],L[b]
        for key0,keep in [('all',True),('strict',x['strict'] and y['strict']),('common',i in common),
           ('same gathering',q(x['h'])==q(y['h'])),('four distinct',len(set(ext[a]+ext[b]))==4),
           ('without largest',x['c']!=top),('outside',i in Q),('center '+str(x['c']),True),(x['split']+'/'+y['split'],True)]:
            if keep:K[key0].append(i)
    def desc(key0,T):
        J=group(T,lambda i:L[E[i][0]]['c'])
        V=Q if key0=='outside' else obs
        return [len(T),len(J)]+[mean(mean(V[i][j] for i in rows) for rows in J.values()) for j in range(11)]+[sum(V[i][j] for i in T) for j in [4,5,6,9]]
    report={k:desc(k,t) for k,t in K.items()}
    Z={}
    for sheet in [False,True]:
        D0=[];mv=[];G=cells(M,sheet)
        for z in maps(M,sd('A',w,-1,'real',sheet),199,sheet):
            T=[scores(t[z[a]],t[z[b]]) for t,(a,b) in zip(S,E)]
            D0.append(dot([t[0] for t in T],P[0]))
            mv.append([sum(i!=j for i,j in enumerate(z)),sum(ext[i]!=ext[j] for i,j in enumerate(z)),
                sum(t[9] for t in T),sum(t[x][d]!=t[z[x]][d] for t,e in zip(S,E) for x in e for d in (2,5))])
        Z[str(sheet)]=dict(grade(P,[x[0] for x in obs],[x[1] for x in obs],D0),move=mv,
            movable=sum(len(v) for v in G if len(set(ext[i] for i in v))>1))
    return dict(result=Z,stats=report,offers=obs,subset=K,outside=Q)
def measure():
    guard('preA');begin('measureA')
    M,X=project();A=read('offers');Y={};K={}
    for w in W:
        Z,sites,U=prepare(M[w],X[w]);assert src.encode(Z)==src.encode(A[w])
        K[w]=keys0(X[w],sites,U,Z);assert len(K[w])==len(set(K[w]))
        Y[w]=sites,U
    common=set.intersection(*(set(x) for x in K.values()))
    out={}
    from dl_checkA import independent
    for w in W:
        Z=main(w,M[w],X[w],A[w],*Y[w],{i for i,t in enumerate(K[w]) if t in common})
        independent(w,M[w],X[w],A[w],*Y[w],Z)
        out[w]=Z
        print(w,Z['stats']['all'],Z['result']['False']['rank'])
    save('outA',out);save('auditA',dict(ok=True))
def fixture():
    B={'a':[('x','u')]*3,'b':[('v','y')],'c':[('r','e'),('r','e'),('e','abc')]}
    x=train(B)({'a','b'});y=train({'c':B['c']})(set())
    for j in [0,1]:
        assert x('a','x',j)==y('a','x',j)
        for t in ['q','abc','r']:
            for i in [0,1]:assert sum(x(t,e,j)[i] for e in {p[j] for p in B['c']}|{'OTHER'})==1
    a,b=[ratios(x,'abc',1,e) for e in [('e','e'),('u','abc')]]
    assert abs(2**(-scores(a,b)[3])+2**(-scores(b,a)[3])-1)<1e-13
if __name__=='__main__':
    safe();fixture();cmd=sys.argv[1]
    if cmd!='test':
        guard('scope','intake','lockA')
        if cmd=='cal':controls()
        elif cmd=='real':measure()
        else:raise ValueError
