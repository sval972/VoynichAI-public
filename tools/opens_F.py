import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from opens_live import admitted
import numpy as np
tags=['iid','opening','shape','plant']
def seed(*key):return int(hashlib.sha256(repr(('space22',*key)).encode()).hexdigest(),16)
def cells(G):
    return list(group(range(len(G['T'])),lambda i:tuple(G['T'][i]['o']+G['T'][i]['shape'])).values())
def generate(G,t,k):
    T=G['T'];Y=[None]*len(T)
    for v in cells(G):
        a=T[v[0]]
        p=.33
        if t in ('opening','shape'):
            p=.1 if seed('prop',t,k,a['o'],a['shape'] if t=='shape' else [])%2==0 else .56
        for j,i in enumerate(v):
            if t=='plant' and len(v)>1:p=.85-.8*j/(len(v)-1)
            Y[i]=int(seed('Fsite',k,T[i]['key'])/2**256<p)
    return Y
def bysheet(T,E,Y):
    O=group(E,lambda e:tuple(T[e[0]]['o']))
    H=group(O,lambda a:T[O[a][0][0]]['h'])
    v={a:F(sum(Y[i]-Y[j] for i,j in u),len(u)) for a,u in O.items()}
    return {h:mean(v[a] for a in K) for h,K in H.items()},v,H
def weights(T,E):
    M=Counter(tuple(T[i]['o']) for i,j in E)
    N=Counter({tuple(T[i]['o']):T[i]['h'] for i,j in E}.values())
    C=[F() for i in T]
    for i,j in E:
        a=T[i];f=F(1,len(N)*N[a['h']]*M[tuple(a['o'])])
        C[i]+=f;C[j]-=f
    return C
def variance(C,m):
    n=len(C)
    if n==1:return F()
    return F(m*(n-m),n*(n-1))*sum((x-mean(C))**2 for x in C)
def run(G,Y,key,real=False):
    T=G['T'];E=G['E'];C=weights(T,E)
    assert len(Y)==len(T) and set(Y)<={0,1}
    z=sum(c*y for c,y in zip(C,Y))
    V,O,H=bysheet(T,E,Y);assert z==mean(V.values())
    drop={h:mean(x for k,x in V.items() if h not in (q(k),k)) for h in set(V)|set(map(q,V))}
    D0=math.lcm(*(v.denominator for v in C));a=[int(c*D0) for c in C]
    assert sum(map(abs,a))<2**62
    r=np.random.default_rng(seed('Fshuffle',key));R=np.zeros(999,dtype=np.int64);v=F()
    for L in cells(G):
        assert sum(a[i] for i in L)==0
        if len(L)==1:continue
        m=sum(Y[i] for i in L)
        v+=variance([C[i] for i in L],m)
        choices=[sum(a[i] for i in u) for u in itertools.combinations(L,m)]
        R+=np.array(choices,dtype=np.int64)[r.integers(len(choices),size=999)]
    high=int((R>=int(z*D0)).sum());g=[z>=F(1,10),high<=49,min(drop.values())>0,drop['q20']>0]
    out=dict(main=str(z),variance=str(v),den=D0,ref=R.tolist(),upper=high+1,ties=int((R==int(z*D0)).sum()),gates=g,hit=all(g),drop={k:str(v) for k,v in drop.items()})
    if real:
        def report(B):
            s0=bysheet(T,B,Y)[0];return [len(B),len(s0),str(mean(s0))] if B else None
        out['other']={'sep'+str(d):report([(i,j) for i,j in E if T[j]['seg']-T[i]['seg']>=d]) for d in (2,3)}
        for k in ('prior','strict'):out['other'][k]=report([e for e in E if T[e[0]][k]])
        out['other']['common']=report([e for e,b in zip(E,G['common']) if b])
        out['other']['ends']=report([(u[0],u[-1]) for u in cells(G) if len(u)>1])
        out['omitOpening']=[str(mean(bysheet(T,[e for e in E if tuple(T[e[0]]['o'])!=b],Y)[0].values())) for b in O]
        out['opposite']=str(-z)
    return out
def tests():
    for n in range(2,8):
        for m in range(n+1):
            C=[F(n-1-2*i,n) for i in range(n)]
            vals=[sum(C[i] for i in t) for t in itertools.combinations(range(n),m)]
            assert mean(vals)==0 and mean(v*v for v in vals)==variance(C,m)
    T=[dict(o=[1],h='x')]*3
    assert weights(T,[(0,1),(0,2),(1,2)]*2)==[F(2,3),0,F(-2,3)]
def sim():
    check('lockF');V=get('maskF')
    for t in tags:
        for k in range(60):
            name='F'+t+str(k)
            if not (D/(name+'.json')).exists():put(name,{w:run(G,generate(G,t,k),(t,k,w)) for w,G in V.items()})
        print(t,flush=True)
def once():
    V=get('maskF');Y=admitted('F')
    put('resultF',{w:run(G,Y[w],('real',w),True) for w,G in V.items()})
if __name__=='__main__':
    safe();tests();{'test':lambda:None,'sim':sim,'once':once}[sys.argv[1]]()
