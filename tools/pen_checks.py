"""Independent checks on the mathematical paths, truth, and cases."""
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import combinations,product
def truthcheck(a,t):
    X,Y,P,Q=a
    assert len(t)==len(P)==32 and len(set((z['law'],z['side']) for z in t))==32
    for im,q,z in zip(P,Q,t):
        hits=[]
        for k,row in enumerate(z['rows']):
            parts=row['parts'];text=bytes(v['c'] for v in parts)
            for j in range(len(text)-7):
                if bytes(q)==text[j:j+8]:hits.append([k,j])
            for u in parts:
                assert u['retained']==len(u['owner']) and all(im.flat[r] for r in u['owner'])
        assert hits==list(map(list,z['match']))
        assert len(hits)=={'duplicate':2,'absent':0,'wrong':0}.get(z['law'],1)
    for c in ('same','stretch','clean','adverse','scale'):
        i,j=[next(j for j,x in enumerate(t) if (x['law'],x['side'])==(c,v)) for v in (0,1)]
        assert np.array_equal(Q[i],Q[j]) and t[i]['hand']==t[j]['hand']
        if c=='same':assert np.array_equal(P[i],P[j])
        if c=='stretch':assert np.array_equal(P[i,:,:352].repeat(2,1),P[j])
        if c=='clean':
            r,b=t[i]['match'][0]
            for n,(u,v) in enumerate(zip(t[i]['rows'],t[j]['rows'])):
                for h,(l,m) in enumerate(zip(u['parts'],v['parts'])):
                    assert m['origin'][0]-l['origin'][0]==6*(n==r and h>b+3)
                    assert np.array_equal(np.array(l['owner'])+6*(n==r and h>b+3),np.array(m['owner']))
    return True
def dpcheck():
    import pen_path as p
    rng=np.random.default_rng(72)
    for n in range(3,8):
        L=[(i,j,0,0) for i,j in combinations(range(n),2) if j-i<3]
        for T in range(1,5):
            for C in [np.zeros((T,len(L))),rng.integers(0,5,(T,len(L)))]:
                for whole in (False,True):
                    V=[]
                    for seq in combinations(range(n),T+1):
                        if whole and (seq[0]!=0 or seq[-1]!=n-1):continue
                        if any(b-a>2 for a,b in zip(seq,seq[1:])):continue
                        ids=tuple(L.index((a,b,0,0)) for a,b in zip(seq,seq[1:]))
                        V.append((sum(C[j,k] for j,k in enumerate(ids)),ids))
                    assert p.best(L,C,n,whole)==sorted(V)[:2]
    a=(1.,0,(1,),[]);b=(1.,0,(2,),[])
    assert p.decide([a,b],2.,0.)[0]=='ambiguous'
    assert p.decide([a],.9,.1)[0]=='none'
    assert p.decide([a],1.,.1)[0]=='found'
def strips():
    # Identical full observed binary arrays. One dot is attached to opposite bodies.
    A=np.zeros((9,25),int);A[2:7,2:7]=1;A[2:7,15:20]=1;A[4,9]=1
    y,x=np.where(A)
    own1=x<12;own2=x<9
    D=[min(x[~u])-max(x[u])-1 for u in (own1,own2)]
    assert D==[5,2] and (D[0]>4>D[1])
    assert max([len(s) for s in ''.join('1' if v else '0' for v in A.any(0)).split('1')])==5
    # Connected components fail for a pair connected by a crossbar and one broken stem.
    def components(M):
        Z=set(zip(*np.where(M)));n=0
        while Z:
            n+=1;S=[Z.pop()]
            for a,b in S:
                for i,j in product(range(-1,2),repeat=2):
                    if (a+i,b+j) in Z:Z.remove((a+i,b+j));S.append((a+i,b+j))
        return n
    A[4,2:20]=1
    assert components(A)==1
    A[:]=0;A[1:8,1]=1;A[4,1]=0
    assert components(A)==2
    # A fixed-width cover leaks the expansion via translated downstream ink.
    u=np.zeros((9,50),int);u[1:8,2:10]=1;u[1:8,20:24]=1;u[1:8,35:38]=1
    v=u.copy();v[:,20:]=0;v[:,26:]=u[:,20:-6]
    for p in (u,v):p[:,9:31]=0
    assert not np.array_equal(u,v)
    assert np.array_equal(u[:,:9],v[:,:9]) and np.array_equal(u[:,35:44],v[:,41:50])
    assert np.array_equal(np.fliplr(np.fliplr(u)),u)
if __name__=='__main__':
    dpcheck();strips()
    import pen_judge
    pen_judge.tests()
