"""Independent link counts, direct signs, weights and blocked omissions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_leaves import *
def verify(L,I,Z,V):
    M={i:list(map(F,z)) for i,z in V.items()}
    assert set(I)==set(M)
    def combine(J,j):
        N=Counter(bunch(L,i) for i in J)
        return sum(M[i][j]/N[bunch(L,i)] for i in J)/len(N)
    T,D=combine(I,0),combine(I,1)
    assert [T,D]==[F(Z['T']),F(Z['D'])]
    G=group(I,lambda i:bunch(L,i))
    delta=[combine(J,1) for J in G.values()]
    k=math.lcm(*(v.denominator for v in delta))
    nums=[int(v*k) for v in delta]
    signs=[0]
    for j in nums:signs=[v+u for v in signs for u in (j,-j)]
    n=sum(x>=sum(nums) for x in signs)
    assert Z['sign']==[n,len(signs)]
    groups=set(G)|set.union(*(hs(L,i) for i in I))
    assert groups==set(Z['omit'])
    for h in groups:
        assert F(Z['omit'][h])==combine([i for i in I if h not in hs(L,i) and h!=bunch(L,i)],1)
    gates=[D*1000>=1,T>0,all(F(v)>0 for v in Z['omit'].values()),n*20<=len(signs)]
    assert Z['gates']==gates and Z['ok']==all(gates)
def audit(L,I,P,X,w,Z):
    for mode in ['full','shape','strict','common']:
        R={p:[] for n in L for p in pages(n)}
        for a,(_,t) in X[w].items():
            p=a.split('.')[0]
            if p not in R:continue
            for i,v in t.items():
                if mode=='strict' and not P[w][p][a,i]:continue
                if mode=='common' and not all(i in X[b].get(a,(None,{}))[1] for b in W):continue
                R[p].append((len(v),v[0],v[-1]) if mode=='shape' else v)
        assert Z['counts'+mode]=={p:len(t) for p,t in R.items()}
        seen={}
        for i in I:
            a,b,c,d=(R[p] for p in link(i))
            if not min(map(len,(a,b,c,d))):continue
            def K(x,y):return F(sum(v==u for v in x for u in y),len(x)*len(y))
            J=K(a,b),K(c,d),K(b,c),K(a,d)
            T=(J[0]+J[1])/2-J[2];D=(J[0]+J[1]-3*J[2]+J[3])/2
            seen[i]=[T,D,*J]
        assert seen=={i:list(map(F,v)) for i,v in Z['terms'+mode].items()}
    verify(L,I,Z,Z['termsfull'])
def controls():
    G=read('booksB');L,I=data()
    for books in G.values():
        for b in books:
            for z in b.values():verify(L,I,z,{int(k):v for k,v in z['terms'].items()})
    assert read('gateB')==calibration(G)
    print('All sign assignments and omissions verified')
def fixture():
    import dl_B as b
    b.testB()
    L={n:dict(h='q%d-1'%(n//2),label='train',cell=['q%d'%(n//2)],counts={w:[2,2] for w in W}) for n in range(8)}
    I=list(range(0,8,2));Y={p:{(p+'.1',1):True,(p+'.1',2):False} for n in L for p in pages(n)}
    V={p+'.1':([],{1:'a',2:'abc' if p.endswith('r') else 'z'}) for p in Y}
    P={w:Y for w in W};X={w:V for w in W}
    for w in W:audit(L,I,P,X,w,b.result(L,I,P,X,w))
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1]=='cal':controls()
    else:assert sys.argv[1]=='test'
