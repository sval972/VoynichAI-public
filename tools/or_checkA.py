"""Independent shortest path, weighting and permutation reconstruction."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_engine import *
import or_A as A
def ed(x,y):
    v={(0,0):0}
    for i in range(len(x)+1):
        for j in range(len(y)+1):
            t=v[i,j]
            for a,b in ((1,1),(0,1),(1,0)):
                if i+a<=len(x) and j+b<=len(y):
                    w=i+a,j+b;v[w]=min(v.get(w,10**5),t+int(a!=b or x[i]!=y[j]))
    return v[len(x),len(y)]
def audit(R,w,Z):
    O=sorted(x[:3] for x in verify_scope(R))
    H=[R[a]['h'] for a,i,j in O]
    verify('A',H,Z,199)
    V={k:{int(i):v for i,v in t.items()} for k,t in Z['used'].items()}
    G={}
    for a in sorted(set(x[0] for x in O)):
        for i in sorted(V[a]):
            assert len(V[a][i])==R[a]['L'][i]
            G.setdefault((a,len(V[a][i])),[]).append(i)
    g=sd('A',-1,w,'real','disrupt');p=Counter(H);scores=list(map(F,Z['scores']))
    edges=[]
    for k,(a,i,j) in enumerate(O):
        x=V[step(a)][i];m=len(V[a][i]);d=max(m,len(x))
        t={r:ed(x,V[a][r]) for r in G[a,m]}
        assert F(t[i]-t[j],d)==scores[k]
        assert [a,i,j,t[i],t[j],ed(V[a][j],V[a][i])]==Z['choices'][k]
        edges.append((a,i,j,t,d*p[H[k]]*len(p)))
    assert Z['movable']==sum(len(L) for (a,m),L in G.items() if len({V[a][j] for j in L})>1)
    for value,changed in zip(Z['draws'],Z['movement'],strict=True):
        B={};c=0
        for (a,m),L in G.items():
            u=L.copy();g.shuffle(u)
            for i,j in zip(L,u):
                c+=V[a][i]!=V[a][j];B[a,i]=j
        assert c==changed
        assert sum(F(t[B[a,i]]-t[B[a,j]],d) for a,i,j,t,d in edges)==F(value)
    assert abs(sum(Z['row'].values())-Z['value'])<1e-10
def verify_scope(R):
    import or_scope
    return or_scope.verify(R,'A')[0]
def test():
    X=[''.join(x) for n in range(5) for x in itertools.product('ab',repeat=n)]
    for a,b in itertools.product(X,repeat=2):assert ed(a,b)==A.edit(a,b)
    H=['q1-a','q1-b','q2-a','q2-a']
    z=assess('A',H,[0,1,0,1],2,[F(1,4)]*39,[],True);verify('A',H,z,39)
    assert z['ties']==39 and z['rank']==40
if __name__=='__main__':
    safe();test()
    if sys.argv[1]=='audit':
        guard('scope','intake','lockA','preA')
        for w,R in read('roster').items():audit(R,w,read('outA')[w])
        decision('A');save('auditA',{'ok':True})
    else:assert sys.argv[1]=='test'
