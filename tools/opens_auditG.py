import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from opens_live import gate
import numpy as np
def seed(*key):return int.from_bytes(hashlib.sha256(str(('space22',*key)).encode()).digest(),'big')
def fake(T,t,k,p=90,scope='G'):
    V=[]
    alphabet=sorted(set(old.ABC)-set('pfkt'))
    for a in T:
        l,b=a['shape'];v=a['key'];r=a['line']
        if l==1:V.append('*');continue
        def d(tag):return seed(scope,k,tag,v)
        j=d('choice')>>252
        if t=='favorite' and d('use')>>255:j=seed(scope,k,'fav',a['o']+a['shape'])>>252
        if t in ('plant','opposed'):
            if t=='opposed':r^=seed(scope,k,'orientation',[a['q'],l,b])>>255
            r^=d('prefer')*100>=p*2**256
            j=8*r+j//2
        s0=alphabet[0]*(l-2)+alphabet[j]
        V.append(s0[:b]+'*'+s0[b:])
    return V
def audit(G,X,K,key):
    T=G['T'];E=G['E'];groups=defaultdict(list)
    for i,a in enumerate(T):groups[tuple(a['o'])].append(i)
    line=np.array([t['line'] for t in T]);M=np.tile(line,(200,1))
    for a,L in groups.items():
        v=np.random.Generator(np.random.PCG64(seed('Gswap',key,a))).integers(2,size=199,dtype=np.int8)
        M[1:,L]^=v[:,None]
    # Direct training counts across all sites for each frame minus its local gathering.
    def keyids(U):
        d={};return np.array([d.setdefault(a,len(d)) for a in U])
    i,j=np.array(E).T
    A=keyids(X);B=keyids([(u['q'],f) for u,f in zip(T,X)])
    def training(J):
        m=int(max(J))+1
        return np.bincount((J+np.arange(200)[:,None]*m).ravel(),weights=M.ravel(),minlength=200*m).reshape(200,m).astype(np.int64)[:,np.r_[J[i],J[j]]],np.bincount(J)[np.r_[J[i],J[j]]]
    a,b=training(A);c,d=training(B)
    n1=a-c;n0=(b-d)-n1
    h=len(i);assert np.all(M[:,i]+M[:,j]==1)
    dif=(2*n0[:,:h]+1)*(2*n1[:,h:]+1)-(2*n0[:,h:]+1)*(2*n1[:,:h]+1)
    y=1+np.sign(dif)*(1-2*M[:,i])
    R=defaultdict(lambda:defaultdict(list))
    for l,u in enumerate(i):R[T[u]['h']][tuple(T[u]['o'])].append(l)
    weights=[F()]*h
    for V in R.values():
        for ids in V.values():
            for u in ids:weights[u]=F(1,len(R)*len(V)*len(ids))
    assert all((v*K['den']/2).denominator==1 for v in weights)
    results=y@np.array([int(v*K['den']/2) for v in weights],dtype=np.int64)
    assert results.tolist()==K['scores'] and F(int(results[0]),K['den'])==F(K['main'])
    if 'credits' in K:assert y[0].tolist()==K['credits']
    # A second algorithm for omissions, subtract a whole gathering's counter and the query gathering.
    total=Counter();by=defaultdict(Counter)
    for a,x in zip(T,X):
        f=(x,a['line']);total[f]+=1;by[a['q']][f]+=1
    loo={}
    for omit in by:
        def values(x,z):
            def n(b):return 1+2*(total[x,b]-by[omit][x,b]-by[z][x,b])
            return n(0),n(1)
        P=[]
        for hh,V in R.items():
            if q(hh)==omit:continue
            score=[]
            for ids in V.values():
                v=0
                for l in ids:
                    a,b=values(X[i[l]],q(hh));c,d=values(X[j[l]],q(hh))
                    v+=int(a*d>=c*b)+int(a*d>c*b)
                score.append(F(v,2*len(ids)))
            P.append(mean(score))
        loo[omit]=mean(P)
    assert {h:str(v) for h,v in loo.items()}==K['drop']
    rank=int(sum(results>=results[0]))
    g=[int(results[0])*100>=K['den']*56,min(loo.values())>F(1,2),loo['q20']>F(1,2),rank/200<=.05]
    assert g==K['gates'] and rank==K['rank'] and all(g)==K['hit']
if __name__=='__main__':
    safe();M=get('maskG')
    def case(t,k,A):
        for w in W:audit(M[w],fake(M[w]['T'],t,k),A[w],(t,k))
    if sys.argv[1:]==['controls']:gate('G',['flat','favorite','opposed','plant'],40,2,32,case)
    else:
        assert sys.argv[1:]==['result'];check('lockG','auditG')
        for w in W:audit(M[w],get('responsesG')[w],get('resultG')[w],('real',))
