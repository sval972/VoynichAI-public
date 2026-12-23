import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import numpy as np
def expected(G):
    T=G['T'];n=np.array([t['n'] for t in T]);size=max(max(t['pairs']) for t in T)+1
    X=np.array([np.bincount(t['pairs'],minlength=size) for t in T],float)
    M=group(range(len(T)),lambda i:T[i]['q'])
    # Separate held variance, state, model variance and unequal shrinkage bias.
    C={};A={};H=defaultdict(list)
    for key,ids in M.items():
        S=np.zeros((size,size))
        for r in G['runs']:
            if T[r[0]]['q']!=key:continue
            corr=.6**np.abs(np.subtract.outer(r,r))
            S+=X[r].T@corr@X[r]
        A[key]=X[ids].sum(0);C[key]=S
    for key,ids in M.items():
        a=sum(v for g,v in A.items() if g!=key)
        c=sum(v for g,v in C.items() if g!=key)
        f=X[ids]/n[ids,None]/(a+20);b=20*f.sum(1)/(a.sum()+2)
        w=f+b[:,None]
        assert np.allclose(w@a+2*b,1)
        model=(w@(.0225*c+np.diag(.1491*a)))@w.T
        bias=.56*b
        m={u:i for i,u in enumerate(ids)}
        for run in G['runs']:
            if run[0] not in m:continue
            for j in range(len(run)-3):
                K=run[j:j+4];V=[]
                for lag in (1,2,3):
                    pairs=[]
                    for u,v in zip(K,K[lag:]):
                        i,k=m[u],m[v]
                        pairs.append([.0225*(1-.6**lag),.1491*(1/n[u]+1/n[v])/2,
                                      (model[i,i]+model[k,k]-2*model[i,k])/2,(bias[i]-bias[k])**2/2])
                    V.append(np.mean(pairs,axis=0))
                H[T[K[0]]['h']].append(1.6*V[1]-V[0]-.6*V[2])
    z=np.mean([np.mean(v,axis=0) for v in H.values()],axis=0)
    assert abs(z[0]-.0225*(.6-1.6*.36+.6*.216))<1e-12
    return [*map(float,z),float(z.sum())]
if __name__=='__main__':
    safe()
    assert abs((.07*.93+.37*.63)/2-.1491)<1e-12
    z={w:expected(g) for w,g in get('graphB').items()}
    print(z);put('expectedB',z)
