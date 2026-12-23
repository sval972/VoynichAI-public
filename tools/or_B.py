"""Like minus unlike length comparisons."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from or_coherent import *
arms=['null','plant','fixed','alternating','drift']
def terms4(v):
    n=len(v[0]);T=[]
    for i,j in ((0,1),(2,3),(0,2),(1,3)):
        d=sum(a==b for a,b in zip(v[i],v[j]));a=Counter(v[i]);b=Counter(v[j])
        t=sum(k*b[m] for m,k in a.items())
        T.extend([F(d,n),F(t-d,n*(n-1))])
    return [(T[0]-T[1]+T[2]-T[3]-T[4]+T[5]-T[6]+T[7])/2,*T]
def widths(M,a,I,v):
    return [[M[W[b]][x]['L'][i] for i in I] for b,x in zip(v,window(a))]
def generate(R,arm,i):
    if arm=='real':return {a:r['L'] for a,r in R.items()}
    Y={}
    for run in runs(R,'B'):
        size=max(len(R[a]['L']) for a in run)
        state=[sd('B',i,run[0],j,'init').randrange(2) for j in range(size)]
        for t,a in enumerate(run):
            r=sd('B',i,a)
            if arm=='plant' and t:state=[x^(r.randrange(4)==0) for x in state]
            if arm=='alternating' and t:state=[1-x for x in state]
            if arm=='null':L=[r.randrange(2) for _ in state]
            elif arm=='drift':L=[r.random()<.1+.8*(t/(len(run)-1) if x else 1-t/(len(run)-1)) for x in state]
            else:L=state
            Y[a]=[3+2*x for x in L]
    return Y
def plan(R):
    J=cases(R,'B');H=[R[a]['h'] for a in J]
    rows=sorted({v for a in J for v in window(a)})
    slots=[(v,j) for v in rows for j in R[v]['I']]
    ix={x:i for i,x in enumerate(slots)}
    L=[[ix[v,j] for j in R[v]['I']] for v in rows]
    den=math.lcm(*(2*len(I)*(len(I)-1) for I in J.values()))
    F0=[]
    for n,S in group(list(enumerate(J)),lambda v:len(J[v[1]])).items():
        F0.append((np.array([i for i,a in S]),den//(2*n*(n-1)),
                   np.array([[[ix[step(a,t),j] for j in J[a]] for i,a in S] for t in range(4)])))
    assert den*4<2**62
    def evaluate(X):
        Z=np.zeros(len(H),dtype=np.int64)
        for T,d,K in F0:
            A=X[K]
            def num(i,j):
                x=A[i];y=A[j]
                return x.shape[1]*(x==y).sum(1)-(x[:,:,None]==y[:,None,:]).sum((1,2))
            Z[T]=d*(num(0,1)+num(2,3)-num(0,2)-num(1,3))
        return Z.tolist()
    return J,H,slots,L,den,evaluate
CACHE={}
def fun(M,arm,i):
    real=arm=='real';Z={}
    for w,R in M.items():
        if w not in CACHE:CACHE[w]=plan(R)
        J,H,slots,L,den,evaluate=CACHE[w];g=sd('B',i,w,arm,'disrupt')
        Y=generate(R,arm,i);X=np.array([Y[a][j] for a,j in slots])
        W0,d=weights(H)
        N=evaluate(X);draws=[];move=[]
        for _ in range(199 if real else 39):
            Q=list(range(len(slots)))
            for group0 in L:
                t=group0.copy();g.shuffle(t)
                Q[group0[0]:group0[-1]+1]=t
            A=X[Q]
            move.append(int(np.count_nonzero(X!=A)))
            draws.append(F(sum(x*y for x,y in zip(W0,evaluate(A))),d*den))
        z=assess('B',H,N,den,draws,move,real)
        if real:
            V=[terms4(widths(M,a,I,[W.index(w)]*4)) for a,I in J.items()]
            assert [v[0] for v in V]==list(map(F,z['scores']))
            z.update(groups=describe('B',H,[v[0] for v in V],V,list(keys(R,J,joint(M,'B')))),
                     pool=len(slots),movable=sum(len(t) for t in L if np.ptp(X[t])),windows=list(J))
        Z[w]=z
    if real:Z['range']=envelope(M,'B',lambda a,I,v:terms4(widths(M,a,I,v))[0])
    return Z
def fixtures():
    fixture_dp()
    x=[[int(c) for c in s] for s in ('225','255','552','522')]
    assert terms4(x)[0]==1
    x[1],x[2]=x[2],x[1];assert terms4(x)[0]==-1
    R={addr('t',i):dict(h='q3-a',z='inside' if i<6 else None,L=[1]*7,I=([1,3,4,5] if i%2 else [1,2,3,5])) for i in range(7)}
    J,H,S,L,d,ev=plan(R)
    for arm in arms:
        Y=generate(R,arm,22)
        Z=ev(np.array([Y[a][t] for a,t in S]))
        for (a,I),v in zip(J.items(),Z):
            assert terms4([[Y[t][j] for j in I] for t in window(a)])[0]==F(v,d)
if __name__=='__main__':run('B',arms,fun,fixtures)
